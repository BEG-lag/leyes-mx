"""Turn the paragraphs of a consolidated law into structured Markdown.

The input is the list of :class:`~leyes_mx.doc.Block` read from a LeyesBiblio
``.doc``. The output keeps every word of the source and only adds structure (the
exceptions are :func:`fix_roman_label` and :func:`fix_lowercase_fraction`, for
fraction labels typed with a lowercase "l"):

* the divisions (Libro, Título, Capítulo, Sección) become headings whose
  level depends on which divisions the law actually uses;
* every article of the body becomes a heading, so it gets a GitHub anchor;
* the editorial notes of the Cámara ("Párrafo reformado DOF ...") are kept,
  in italics, under the paragraph they annotate;
* a picture leaves its transcription, if there is one in ``transcripciones/``, or a
  visible mark in its place (:data:`IMAGE_NOTE`);
* transitorios (of the original law and of each reform decree) are preserved
  with their decree headings.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from .doc import IMAGE, IMAGE_KEY_END, Block
from .images import transcriptions
from .vigencia import long_date

# --------------------------------------------------------------------------
# Regular expressions
# --------------------------------------------------------------------------

_SUFFIX_WORD = (
    r"(?:bis|ter|qu[áa]ter|quintus|quinquies|sextus|sex[ií]es|sexties|s[eé]ptimus|septies|octavus|octies|"
    r"nonus|novenus|nonies|novies|d[eé]cimus|"
    r"quinquiesdecies|quindecies|sexiesdecies|sexdecies|septiesdecies|septdecies|octodecies|novodecies|vicies|"
    r"decies|undecies|duodecies|terdecies|quaterdecies)"
)
_SEP_AHEAD = r"(?=\s*(?:\.|[-–]|\s" + _SUFFIX_WORD + r"\b|$))"
# Letter suffixes: "15-A", "8o.-A", "410 A", "228 a" (never "5o. A los", where the
# dot is the separator and "A" starts the text), and the old letter "LL" ("26-LL").
# Also "81- B" (LGOAAC) and a number after the letter: "31-A-1" (Ley Federal de Derechos).
_LETTER_SUFFIX = (
    r"(?:\.?-\s?|\s+-\s*|\s+)(?:LL|[A-Za-zÑñ])(?![A-Za-záéíóúñÑ])(?:"
    + _SEP_AHEAD
    + r"(?!-\d)|-\d{1,2}(?=\s*\.|\s+"
    + _SUFFIX_WORD
    + r"\b))"
)

# Number after the article number: "58-1." ... "58-15.-" (LFPCA). The label must end there.
_NUMBER_SUFFIX = r"-\d{1,2}(?=\s*\.)"
# Number after a suffix word: "77 bis 16.", "270 Bis-1.-" and "77 bis 35 A.-".
_WORD_NUMBER = r"(?:\s+|\s*-\s*)\d{1,3}(?=\s*[.\-–]|\s+[A-Z]\s*[.\-–])"

ARTICLE_RE = re.compile(
    r"^(?P<kw>art[ií]culos?\.?|art\.)\s*"
    r"(?P<num>\d{1,3},\d{3}|\d+)(?P<ord>/?[oº°ª]|\s+[º°ª])?"  # "1,000" and "1/o" too
    r"(?P<suf>(?:" + _NUMBER_SUFFIX + r")?"
    r"(?:" + _LETTER_SUFFIX + r"|(?:\.?\s+|\s*-\s*)" + _SUFFIX_WORD + r"\b(?:" + _WORD_NUMBER + r")?)*)"
    r"\s*(?P<sep>\.\s*[-–]|[-–]|\.|:)"
    r"\s*(?P<rest>.*)$",
    re.IGNORECASE | re.DOTALL,
)

# A label alone in its paragraph, with the text in the next one ("Artículo 2414").
ARTICLE_ALONE_RE = re.compile(
    r"^(?P<kw>art[ií]culo)\s+(?P<num>\d+)(?P<ord>[oº°ª])?"
    r"(?P<suf>(?:" + _LETTER_SUFFIX + r"|(?:\.?\s+|\s*-\s*)" + _SUFFIX_WORD + r"\b)*)\s*\.?\s*$",
    re.IGNORECASE,
)


def article_number(m: re.Match) -> int:
    return int(m.group("num").replace(",", ""))


def match_article(text: str) -> re.Match | None:
    """A body article label. It must be capitalized: "artículo 27 de..." is prose."""
    if not text[:1].isupper():
        return None
    return ARTICLE_RE.match(text) or ARTICLE_ALONE_RE.match(text)


# The label of an article with nothing between the number and its text or title.
_BARE_ARTICLE_RE = re.compile(r"^(?P<suf>Art[ií]culo\s+(?P<num>\d+))\s+(?P<rest>[A-ZÁÉÍÓÚÑ][^\n]*)$")

ARTICLE_RANGE_RE = re.compile(
    r"^(?P<kw>art[ií]culos)\s+(?P<a>\d+)\s*[oº°]?\.?\s*(?:a|al|y)\s+(?P<b>\d+)\s*[oº°]?"
    r"\s*(?P<sep>\.\s*[-–]|[-–]|\.)\s*(?P<rest>.*)$",
    re.IGNORECASE | re.DOTALL,
)

_ORDINAL_WORD = (
    r"(?:[uú]nic[oa]|primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|sext[oa]|"
    r"s[eé]ptim[oa]|octav[oa]|noven[oa]|d[eé]cim[oa]|und[eé]cim[oa]|duod[eé]cim[oa]|"
    r"vig[eé]sim[oa]|trig[eé]sim[oa]|cuadr[aá]g[eé]sim[oa]|quincuag[eé]sim[oa]|"
    r"sexag[eé]sim[oa]|septuag[eé]sim[oa]|octog[eé]sim[oa]|nonag[eé]sim[oa]|"
    r"cent[eé]sim[oa]|bis|ter)"
)

ORDINAL_ARTICLE_RE = re.compile(
    r"^(?P<label>(?:(?:art[ií]culos?|transitorios?)\s+)?"
    + _ORDINAL_WORD
    + r"(?:[\s-]+"
    + _ORDINAL_WORD
    + r")*(?:\s+transitorios?)?\s*(?:\.\s*[-–]|[-–]|\.|:))\s*(?P<rest>.*)$",
    re.IGNORECASE | re.DOTALL,
)

# "ARTICULO PRIMERO.-": how a few short laws number their own articles. Elsewhere it is an
# article of the decree or a transitorio, so it is only read when nothing else is found.
_ORDINAL_VALUES = {
    "unic": 1, "primer": 1, "segund": 2, "tercer": 3, "cuart": 4, "quint": 5, "sext": 6, "septim": 7,
    "octav": 8, "noven": 9, "decim": 10, "undecim": 11, "duodecim": 12, "vigesim": 20, "trigesim": 30,
}  # fmt: skip
WORD_ARTICLE_RE = re.compile(
    r"^(?P<suf>art[ií]culo\s+(?P<words>" + _ORDINAL_WORD + r"(?:[\s-]+" + _ORDINAL_WORD + r")*))"
    r"\s*(?:\.\s*[-–]|[-–]|\.|:)\s*(?P<rest>.*)$",
    re.IGNORECASE | re.DOTALL,
)


def word_article_number(words: str) -> int | None:
    """``DECIMO PRIMERO`` -> 11. None for a word that is not a number of this kind."""
    values = [_ORDINAL_VALUES.get(_fold(w).rstrip("oa")) for w in re.split(r"[\s-]+", words.strip())]
    return None if None in values else sum(v for v in values if v)


_DIVISION_KINDS = {
    "libro": 0,
    "parte": 1,
    "título": 2,
    "titulo": 2,
    "capítulo": 3,
    "capitulo": 3,
    "sección": 4,
    "seccion": 4,
}

# The look-ahead asks for a whole word: "CUARTO" starts with a C and is not a numeral.
_ROMAN = r"(?=[IVXLCDM]+\b)M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})"
# "DECIMOSEGUNDO", "VIGESIMOPRIMERO", "DECIMOCTAVO": written as one word.
_COMPOUND_ORDINAL = (
    r"(?:d[eé]cim|vig[eé]sim|trig[eé]sim|cuadrag[eé]sim|quincuag[eé]sim)[oa]?"
    r"(?:primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|sext[oa]|s[eé]ptim[oa]|[oó]ctav[oa]|noven[oa])"
)
_DIVISION_ORDINAL = (
    r"(?:" + _ROMAN + r"|\d+[ao]?|" + _COMPOUND_ORDINAL + r"|" + _ORDINAL_WORD + r"|preliminar|[uú]nico|[uú]nica|"
    r"primera|segunda|tercera|cuarta|quinta|sexta|s[eé]ptima|octava|novena|d[eé]cima"
    r"|vig[eé]sima|trig[eé]sima"
    # "TITULO ONCE" to "TITULO QUINCE" (LFT), "TÍTULO ESPECIAL BIS" (CCom), "SECCION A" (LFEP).
    r"|once|doce|trece|catorce|quince|diecis[eé]is|diecisiete|dieciocho|diecinueve|veinte|especial"
    r"|[A-Z](?=\s*$))"
)

DIVISION_RE = re.compile(
    r"^(?P<kind>libro|parte|t[ií]tulo|cap[ií]tulo|secci[oó]n)\s+"
    r"(?P<ord>" + _DIVISION_ORDINAL + r"(?:[\s-]+(?:" + _DIVISION_ORDINAL + r"))*"
    r"(?:\s+(?:bis|ter|qu[áa]ter|quinquies|sexies|[A-Z]))*)\b"
    r"\s*(?P<sep>\.\s*[-–]|[-–]|\.|:)?\s*(?P<name>.*)$",
    re.IGNORECASE | re.DOTALL,
)
# "PRIMERA PARTE", "SEGUNDA PARTE" (ordinal first, as in the Código Civil Federal).
DIVISION_PREFIX_RE = re.compile(
    r"^(?P<ord>primera|segunda|tercera|cuarta|quinta|sexta|s[eé]ptima|octava)\s+"
    r"(?P<kind>parte)\b\s*(?P<sep>\.\s*[-–]|[-–]|\.|:)?\s*(?P<name>.*)$",
    re.IGNORECASE | re.DOTALL,
)


@dataclass
class Division:
    kind: str  # folded: libro, parte, titulo, capitulo, seccion
    label: str
    name: str

    @property
    def rank(self) -> int:
        return _DIVISION_KINDS[self.kind]


def match_division(text: str) -> Division | None:
    """Recognize a division heading such as ``TÍTULO PRIMERO`` or ``Capítulo III Bis``."""
    first, _, more = text.partition("\n")
    m = DIVISION_RE.match(first) or DIVISION_PREFIX_RE.match(first)
    if not m:
        return None
    name = m.group("name").strip()
    if name and (len(first) >= 220 or name.endswith((",", ";")) or name[0].islower()):
        return None  # a sentence that merely starts with "Capítulo ...", not a heading
    label = normalize_space(first[: m.start("name")].rstrip(" .:-–"))
    names = [name] if name else []
    names += [normalize_space(x) for x in more.split("\n") if x.strip()]
    return Division(kind=_fold(m.group("kind")), label=label, name=" ".join(names))


TRANSITORIOS_RE = re.compile(
    r"^(?:art[ií]culos?\s+)?(?:transitorios?|disposiciones\s+transitorias)\s*[.:]?$",
    re.IGNORECASE,
)
# Titles of the articles of the issuing decree that follow the law itself, such
# as "DISPOSICIONES DE VIGENCIA TEMPORAL DE LA LEY DEL IMPUESTO SOBRE LA RENTA"
# (Artículo Octavo of the decree of 11-12-2013) or "DISPOSICIONES TRANSITORIAS
# DEL CÓDIGO FISCAL DE LA FEDERACIÓN". The .doc gives them no "TRANSITORIOS"
# heading, so without this they would be read as part of the last article.
# Only all-caps lines count: in prose the same words start a sentence.
DECREE_TRANSITORIOS_RE = re.compile(
    r"^DISPOSICIONES\s+(?:TRANSITORIAS|DE\s+VIGENCIA\s+(?:TEMPORAL|TRANSITORIA))\s+DE(?:L|\s+LA|\s+LAS|\s+LOS)\s+\S[^.;:]*$"
)


# The same thing written as a sentence: "ARTÍCULO SEGUNDO. Se establecen las siguientes
# disposiciones transitorias de la Ley de Ingresos sobre Hidrocarburos:" (decree of
# 11-08-2014). An ordinal article of the decree, never a numbered article of the law.
DECREE_TRANSITORIOS_SENTENCE_RE = re.compile(
    r"^art[ií]culo\s+"
    + _ORDINAL_WORD
    + r"(?:\s+"
    + _ORDINAL_WORD
    + r")*\s*\.?\s*[-–]?\s*se\s+establecen\s+las\s+siguientes\s+disposiciones\s+transitorias\s+de(?:l|\s+la)\s+[^.;]*:$",
    re.IGNORECASE,
)


# "Artículo Segundo a Artículo Cuarto.- ……": the rest of the decree that issued the law,
# which the Cámara leaves as dots after the last article (LGTAIP, LAASSP, LAPP...).
DECREE_PLACEHOLDER_RE = re.compile(
    r"^art[ií]culos?\s+" + _ORDINAL_WORD + r"\b[^.…]{0,60}[.\s\-–]*[.…]{4,}\s*$|"
    r"^art[ií]culos?\s+" + _ORDINAL_WORD + r"\b[^.…]{0,60}[.\s\-–]*…+[.…\s]*$",
    re.IGNORECASE,
)


def is_decree_transitorios(text: str) -> bool:
    """True for a title such as ``DISPOSICIONES TRANSITORIAS DE LA LEY ...`` or for the
    decree article that introduces them ("ARTÍCULO SEGUNDO. Se establecen las...")."""
    if len(text) >= 200:
        return False
    if DECREE_PLACEHOLDER_RE.match(text):
        return True
    if DECREE_TRANSITORIOS_SENTENCE_RE.match(text):
        return True
    return text == text.upper() and bool(DECREE_TRANSITORIOS_RE.match(text))


REFORM_TRANSITORIOS_RE = re.compile(r"^art[ií]culos\s+transitorios\s+de\s+decretos\s+de\s+reforma", re.IGNORECASE)
PUBLISHED_RE = re.compile(r"^publicad[oa]s?\s+en\s+el\s+diario\s+oficial", re.IGNORECASE)
LAST_REFORM_RE = re.compile(
    r"[uú]ltimas?\s+reformas?\s+publicadas?(?:\s+en\s+el)?(?:\s+DOF)?[\s:]*(\d{1,2}-\d{1,2}-\d{4})",
    re.IGNORECASE,
)
_NOTE_DATE = re.compile(r"DOF\s+\d{2}-\d{2}-\d{4}")
_NOTE_SUBJECTS = {
    "artículo",
    "artículos",
    "fracción",
    "fracciones",
    "párrafo",
    "párrafos",
    "inciso",
    "incisos",
    "subinciso",
    "sub-inciso",
    "numeral",
    "numerales",
    "apartado",
    "apartados",
    "base",
    "bases",
    "capítulo",
    "título",
    "sección",
    "libro",
    "denominación",
    "epígrafe",
    "fe",
    "reforma",
    "derogado",
    "derogada",
    "suspensión",
    "último",
    "penúltimo",
    "encabezado",
    "rubro",
    "tabla",
    "anexo",
    "nota",
    "declaratoria",
    "segmento",
    "parte",
    "reubicado",
    "recorrido",
    "adicionado",
    "reformado",
    "transitorio",
    "porción",
    "oración",
    "la",
    "el",
    "los",
    "las",
    "se",
}
_NOTE_VERBS = re.compile(
    r"reformad|adicionad|derogad|recorrid|reubicad|original|vinculad|publicad|erratas|"
    r"reforma\s+DOF|suspensi|declarad|invalid|abrogad|modificad|aclaraci",
    re.IGNORECASE,
)


def _fold(text: str) -> str:
    """Lowercase and strip accents, for keyword comparisons."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def normalize_space(text: str) -> str:
    text = text.replace("\xa0", " ").replace("​", "")
    return re.sub(r"[ \t]+", " ", text).strip()


# Fraction labels captured with a lowercase "l" instead of "I" in the source .doc
# ("lV." for "IV." in art. 539 of the LFT). Only at the start of a paragraph, with at
# least one uppercase numeral, followed by ".", "-" or ")", and only when the result
# is a valid Roman numeral. This is the one place where the text departs from the
# source; the README lists it under Limitations.
_ROMAN_TYPO_RE = re.compile(r"^(?=[IVXLl]*l)(?=[IVXLl]*[IVX])(?P<label>[IVXLl]{1,7})(?=\s*(?:\.|[-–]|\)))")
_ROMAN_RE = re.compile(r"^(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$")


def fix_roman_label(text: str) -> str:
    """``lV. En materia...`` -> ``IV. En materia...``; anything else is returned as is."""
    m = _ROMAN_TYPO_RE.match(text)
    if not m:
        return text
    fixed = m.group("label").replace("l", "I")
    if not fixed or not _ROMAN_RE.match(fixed):
        return text
    return fixed + text[m.end("label") :]


# Ley Aduanera: "l.", "ll." and "lll." for "I.", "II." and "III.", with no uppercase
# letter to give the typo away.
_ROMAN_ALL_LOWER_RE = re.compile(r"^(?P<label>l{1,3})(?=\.\s+[A-ZÁÉÍÓÚÑ])")
_LIST_LETTER_RE = re.compile(r"^(?P<letter>[a-zñ])\s*[.)]")


def fix_lowercase_fraction(text: str, previous_letter: str) -> str:
    """``ll. Que el recinto...`` -> ``II. Que el recinto...``, except after item ``k.``"""
    m = _ROMAN_ALL_LOWER_RE.match(text)
    if not m or previous_letter == "k":
        return text
    return m.group("label").upper().replace("L", "I") + text[m.end("label") :]


IMAGE_NOTE = "[Imagen en el documento original: su contenido no se incluye en este texto]"
_SPACED_WORD_RE = re.compile(r"^(?:\S ){5,}\S$")


# A picture with a transcription travels through the parser as this token, which no rule
# reads as a heading, an article or a note, and becomes its text at the very end.
_TOKEN = "[[imagen:{}]]"
_TOKEN_RE = re.compile(r"\[\[imagen:([0-9a-f-]+)\]\]")
_IMAGE_RE = re.compile(rf"{IMAGE}(?:([0-9a-f-]+){IMAGE_KEY_END})?")


def mark_images(text: str) -> str:
    """Replace the picture placeholder with its token or with words the reader can see."""
    if IMAGE not in text:
        return text
    known = transcriptions()
    text = _IMAGE_RE.sub(lambda m: "" if m[1] in known and known[m[1]].blank else m[0], text)
    if IMAGE not in text:
        return normalize_space(text)
    alone = not _IMAGE_RE.sub("", text).strip()
    text = _IMAGE_RE.sub(lambda m: f" {_TOKEN.format(m[1])} " if m[1] in known else IMAGE, text)
    if alone and text.replace(IMAGE, "").strip():
        # Only pictures, some of them transcribed: each on its own.
        text = re.sub(rf"(?:{IMAGE}\s*)+", f" {IMAGE_NOTE} ", text)
    elif alone:
        return IMAGE_NOTE
    return normalize_space(re.sub(rf"\s*(?:{IMAGE}\s*)+", " [imagen] ", text))


def _mark_cell(cell: str) -> str:
    """Like :func:`mark_images`, keeping the paragraphs of the cell."""
    if IMAGE not in cell:
        return cell
    return "\n".join(x for x in (mark_images(line) for line in cell.split("\n")) if x)


def _split_table(rows: list[list[str]]) -> tuple[list[list[str]], list[str]]:
    """Take out of a table the cells that are only a transcribed table.

    The boxes of the PEF annexes hold a picture of a whole table, and a Markdown cell
    cannot hold another table: it goes right after the box.
    """
    known = transcriptions()
    taken: list[str] = []
    kept: list[list[str]] = []
    for row in rows:
        cells = []
        for cell in row:
            lines = []
            for line in cell.split("\n"):
                m = _TOKEN_RE.fullmatch(line.strip())
                if m and not known[m[1]].inline:
                    taken.append(line.strip())
                else:
                    lines.append(line)
            cells.append("\n".join(lines).strip() if len(lines) < cell.count("\n") + 1 else cell)
        if any(c.strip() for c in cells) or cells == row:
            kept.append(cells)
    return kept, taken


def insert_transcriptions(markdown: str) -> str:
    """Replace the tokens left by :func:`mark_images` with the transcriptions."""
    if not _TOKEN_RE.search(markdown):
        return markdown
    known = transcriptions()
    paragraphs = []
    for paragraph in markdown.split("\n\n"):
        if not _TOKEN_RE.sub("", paragraph).replace(IMAGE_NOTE, "").strip() and _TOKEN_RE.search(paragraph):
            for part in re.split(r"(\[\[imagen:[0-9a-f-]+\]\])", paragraph):
                if m := _TOKEN_RE.fullmatch(part):
                    paragraphs.append(known[m[1]].block(m[1]))
                elif part.strip():
                    paragraphs.append(part.strip())
            continue
        for key in _TOKEN_RE.findall(paragraph):
            if not known[key].inline:
                raise ValueError(f"{known[key].name}: the picture is inside a paragraph, its text must be one line")
        paragraphs.append(_TOKEN_RE.sub(lambda m: known[m[1]].within(m[1]), paragraph))
    return "\n\n".join(paragraphs)


def join_spaced_heading(text: str) -> str:
    """``T r a n s i t o r i o s`` -> ``Transitorios``; any other text is returned as is."""
    if _SPACED_WORD_RE.match(text) and TRANSITORIOS_RE.match(joined := text.replace(" ", "")):
        return joined
    return text


def is_note(text: str) -> bool:
    """True for the Cámara's editorial notes, e.g. ``Párrafo reformado DOF 15-01-2026``."""
    if len(text) > 600 or "(sic" in text or not _NOTE_DATE.search(text):
        return False
    first = text.split(" ", 1)[0].strip(".,:;").lower()
    if first not in _NOTE_SUBJECTS:
        return False
    if ARTICLE_RE.match(text) or ARTICLE_RANGE_RE.match(text):
        return False
    return bool(_NOTE_VERBS.search(text))


# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------

# "$" too: GitHub renders $...$ as math, and laws are full of amounts in pesos.
_MD_INLINE = re.compile(r"([\\`*_$])")
_MD_BLOCK_START = re.compile(r"^(#|>|[-+=]|\d+[.)](?=\s|$)|\|)")


def escape_md(text: str) -> str:
    """Escape the few characters that would change how a paragraph renders."""
    text = _MD_INLINE.sub(r"\\\1", text)
    text = re.sub(r"<(?=[A-Za-z/!])", "&lt;", text)
    m = _MD_BLOCK_START.match(text)
    if m:
        token = m.group(1)
        if token[0].isdigit():
            text = token[:-1] + "\\" + text[len(token) - 1 :]
        else:
            text = "\\" + text
    return text


def _escape_cell(text: str) -> str:
    parts = [escape_md(normalize_space(p)) for p in text.split("\n") if p.strip()]
    return "<br>".join(parts).replace("|", "\\|")


def render_table(rows: list[list[str]]) -> str:
    width = max((len(r) for r in rows), default=0)
    if width == 0:
        return ""
    if width == 1:
        # One-cell tables are editorial boxes ("Nota: ..."): render as a quote.
        lines = []
        for row in rows:
            for part in row[0].split("\n"):
                part = normalize_space(part)
                lines.append(f"> {escape_md(part)}" if part else ">")
        while lines and lines[-1] == ">":
            lines.pop()
        return "\n".join(lines)
    out = ["| " + " | ".join([" "] * width) + " |", "|" + "---|" * width]
    for row in rows:
        cells = [_escape_cell(c) for c in row] + [""] * (width - len(row))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------


@dataclass
class ArticleRef:
    label: str
    number: int
    suffix: str = ""
    last: int | None = None  # for ranges such as "Artículos 5o. a 10."


@dataclass
class ParsedLaw:
    title: str
    header: list[str]
    last_reform: date | None  # the latest thing the text has: a reform, a ruling, new amounts
    markdown_body: str
    last_decree: date | None = None  # "Última reforma publicada DOF ..."
    articles: list[ArticleRef] = field(default_factory=list)
    divisions: dict[str, int] = field(default_factory=dict)
    transitorio_blocks: int = 0
    reform_decrees: int = 0
    warnings: list[str] = field(default_factory=list)

    @property
    def article_count(self) -> int:
        return len(self.articles)


@dataclass
class _Item:
    text: str = ""
    rows: list[list[str]] | None = None


def _flatten(blocks: list[Block]) -> list[_Item]:
    items: list[_Item] = []
    letter = ""  # last "a)", "k." ... seen, to tell item "l." from fraction "I."
    for block in blocks:
        if block.is_table:
            rows = [[_mark_cell(c) for c in row] for row in block.rows or []]
            rows, taken = _split_table(rows)
            if any(any(c.strip() for c in row) for row in rows):
                items.append(_Item(rows=rows))
            items.extend(_Item(text=token) for token in taken)
            continue
        text = block.text.replace("\r", "\n")
        lines = [join_spaced_heading(mark_images(normalize_space(x))) for x in text.split("\n")]
        lines = [fix_lowercase_fraction(fix_roman_label(x), letter) for x in lines if x]
        for line in lines:
            if m := _LIST_LETTER_RE.match(line):
                letter = m.group("letter")
        if not lines:
            continue
        if len(lines) > 1 and match_division(lines[0]):
            # "TITULO PRIMERO<line break>Principios Generales": keep together.
            items.append(_Item(text="\n".join(lines)))
        else:
            items.extend(_Item(text=x) for x in lines)
    return items


def _plain_hyphens(text: str) -> str:
    return re.sub(r"(?<=\d)[–‐‑](?=\d)", "-", text)  # "DOF 06–06-1947" (Reg_LSM)


def _short_date(text: str) -> date | None:
    d, mth, y = (int(x) for x in text.split("-"))
    try:
        return date(y, mth, d)
    except ValueError:
        return None


def _header_dates(text: str) -> list[date]:
    text = _plain_hyphens(text)
    matches = [*LAST_REFORM_RE.finditer(text), *re.finditer(r"DOF\s+(\d{1,2}-\d{1,2}-\d{4})", text)]
    found = [d for m in matches if (d := _short_date(m[1]))]
    # A ruling with its date in words: "...Sentencia de la SCJN publicada en el Diario Oficial de
    # la Federación el 24 de noviembre de 2023" (LGPP).
    if re.search(r"invalidez|inconstitucionalidad", text, re.IGNORECASE):
        found += [d for m in _RULING_DATE_RE.findall(text) if (d := long_date(*m))]
    return found


_RULING_DATE_RE = re.compile(
    r"publicada\s+en\s+el\s+Diario\s+Oficial\s+de\s+la\s+Federación\s+el\s+(\d{1,2})[oº°]?\.?\s+de\s+([a-z]+)\s+del?\s+(\d{4})",
    re.IGNORECASE,
)


_SUFFIX_RANK = {
    "bis": 2,
    "ter": 3,
    "quater": 4,
    "quintus": 5,
    "quinquies": 5,
    "sextus": 6,
    "sexies": 6,
    "sexties": 6,  # LGDNNA 135
    "septimus": 7,
    "septies": 7,
    "octavus": 8,
    "octies": 8,
    "nonus": 9,
    "nonies": 9,
    "novies": 9,
    "decimus": 10,
    "decies": 10,
    "novenus": 9,
    "undecies": 11,
    "duodecies": 12,
    "terdecies": 13,
    "quaterdecies": 14,
    "quindecies": 15,
    "quinquiesdecies": 15,
    "sexdecies": 16,
    "sexiesdecies": 16,
    "septdecies": 17,
    "septiesdecies": 17,
    "octodecies": 18,
    "novodecies": 19,
    "vicies": 20,
}


_ALPHABET = "abcdefghijklmn~opqrstuvwxyz"  # "~" stands for ñ, which sorts after n


def suffix_key(suffix: str) -> tuple[tuple[int, int], ...]:
    """Sort key for article suffixes.

    '' < Bis < Ter < Quáter ... < A < A Bis < B ... < N < Ñ < O, which is the
    order the Código Fiscal uses (29, 29 Bis, 29-A, 29-A Bis, 29-B).
    """
    key: list[tuple[int, int]] = []
    for word in _fold(suffix.replace("Ñ", "ñ").replace("ñ", "~")).replace("-", " ").replace(".", " ").split():
        if word.isdigit():
            key.append((2, int(word)))
        elif word in _SUFFIX_RANK:
            key.append((0, _SUFFIX_RANK[word]))
        elif len(word) == 1:
            key.append((1, _ALPHABET.find(word) + 1))
        else:
            key.append((3, 0))
    return tuple(key)


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------


def _is_body_start(item: _Item) -> bool:
    if item.rows is not None:
        return False
    if match_division(item.text):
        return True
    m = match_article(item.text)
    return bool(m and article_number(m) == 1)


def _is_quoted_article_1(item: _Item) -> bool:
    return item.rows is None and item.text[:1] in _QUOTES and _is_body_start(_Item(item.text[1:].lstrip()))


def _is_word_article_1(item: _Item) -> bool:
    m = WORD_ARTICLE_RE.match(item.text) if item.rows is None else None
    return bool(m and item.text[:1].isupper() and word_article_number(m["words"]) == 1)


_QUOTES = ('"', "“")


def _titles_after_labels(items: list[_Item], start: int, end: int) -> None:
    """Reglamento de la LFPDPPP: the title of each article comes before its label, in its own
    paragraph ("Definiciones" / "Artículo 2. Además de..."), so it would end up in the article
    before. Only when practically every article of the text has one."""

    def title_at(i: int) -> bool:
        item = items[i]
        return (
            item.rows is None
            and len(item.text) < 160
            and item.text[:1].isupper()
            and not re.search(r"[.;:,]$", item.text)
            and not match_division(item.text)
            and not is_note(item.text)
            and not match_article(item.text)
        )

    labels = [i for i in range(max(start, 1), end) if items[i].rows is None and match_article(items[i].text)]
    titled = [i for i in labels if title_at(i - 1)]
    if len(labels) < 10 or len(titled) < 0.9 * len(labels):
        return
    for i in titled:
        m = match_article(items[i].text)
        rest = (m.groupdict().get("rest") or "").strip()
        cut = len(items[i].text) - len(rest)
        items[i - 1].text, items[i].text = items[i].text[:cut].strip(), f"{items[i - 1].text}\n\n{rest}"


_HEADER_RE = re.compile(
    r"texto vigente|[uú]ltima reforma|publicad[oa]s? en el diario oficial|^los d[ií]as|^en cuatro partes|"
    r"^\(antes\b|"
    # LGSMIME: "Ley Abrogada DOF ...", "Texto “Que Recupera Vigencia”" and only then the last
    # reform. LSInt: "Declaración de invalidez total de esta Ley por Sentencia de la SCJN,".
    r"^texto\s.?que\s+recupera\s+vigencia|^declara(?:toria|ci[oó]n)\s+de\s+invalidez",
    re.IGNORECASE,
)
_LOOKS_LIKE_ARTICLE = re.compile(r"^art[ií]culos?\s+\d", re.IGNORECASE)
_PRELIMINARY_HEADINGS = {"disposiciones preliminares", "disposiciones generales"}


def parse_law(blocks: list[Block]) -> ParsedLaw:
    items = _flatten(blocks)
    if not items:
        raise ValueError("empty document")
    # LSPCAPF: a drawn ornament before the title is not a table that cannot be read.
    items[0].text = items[0].text.removeprefix("[imagen] ")
    title = items[0].text.replace("\n", " ")
    pos = 1

    # Header: publication line, "TEXTO VIGENTE", "Última reforma publicada ...".
    # The header is the run of lines right after the title: publication, "TEXTO
    # VIGENTE", "Última reforma publicada DOF ...", declarations of invalidity...
    header_end = 0
    for i in range(1, min(len(items), 12)):
        t = items[i].text
        if items[i].rows is not None or not (_HEADER_RE.search(t) or _NOTE_DATE.search(t)):
            break
        header_end = i
    header = [items[i].text for i in range(1, header_end + 1) if items[i].rows is None]
    # The text is current as of the latest DOF date in the header: usually the
    # last reform, sometimes a later SCJN invalidity declaration or an update of
    # amounts, which the Cámara also reports as the last change of the law.
    header_dates = [d for line in header for d in _header_dates(line)]
    last_reform = max(header_dates) if header_dates else None
    decree_dates = [
        d for line in header for m in LAST_REFORM_RE.finditer(_plain_hyphens(line)) if (d := _short_date(m[1]))
    ]
    pos = header_end + 1

    # Where the articulated body starts and the transitorios begin.
    body_start = next((i for i in range(pos, len(items)) if _is_body_start(items[i])), None)
    warnings: list[str] = []
    # Two fallbacks for laws with no numbered article 1 in sight: articles in quotes inside
    # the decree ('"ARTICULO 1o.- ...') and articles numbered with words.
    style = "numbers"
    if body_start is None:
        for name, first in (("quoted", _is_quoted_article_1), ("words", _is_word_article_1)):
            body_start = next((i for i in range(pos, len(items)) if first(items[i])), None)
            if body_start is not None:
                style = name
                break
    if body_start is None:
        warnings.append("no article 1 or division heading found; whole text kept as preamble")
        body_start = len(items)
    trans_start = next(
        (
            i
            for i in range(body_start, len(items))
            if items[i].rows is None
            and (
                TRANSITORIOS_RE.match(items[i].text)
                or is_decree_transitorios(items[i].text)
                # A law with no transitorios of its own (Ley sobre el Contrato de Seguro).
                or REFORM_TRANSITORIOS_RE.match(items[i].text)
            )
        ),
        len(items),
    )

    _titles_after_labels(items, body_start, trans_start)

    # Division kinds actually used decide the heading levels.
    kinds_used: dict[int, str] = {}
    for item in items[body_start:trans_start]:
        if item.rows is None:
            div = match_division(item.text)
            if div:
                kinds_used.setdefault(div.rank, div.kind)
    level_of = {rank: 2 + n for n, rank in enumerate(sorted(kinds_used))}
    article_level = min(6, 2 + len(kinds_used))

    out: list[str] = []
    articles: list[ArticleRef] = []
    unparsed: list[str] = []
    divisions: dict[str, int] = {}

    def emit(chunk: str) -> None:
        if chunk:
            out.append(chunk)

    def emit_plain(item: _Item) -> None:
        if item.rows is not None:
            emit(render_table(item.rows))
        elif is_note(item.text):
            emit(f"*{escape_md(item.text)}*")
        else:
            emit(escape_md(item.text))

    # Header and preamble.
    out.append(f"# {escape_md(title)}")
    for line in header:
        emit(escape_md(line))
    pre = items[pos:body_start]
    if (
        pre
        and body_start < len(items)
        and ARTICLE_RE.match(items[body_start].text or "")
        and pre[-1].rows is None
        and _fold(pre[-1].text) in _PRELIMINARY_HEADINGS
    ):
        pre, prelim = pre[:-1], pre[-1]
    else:
        prelim = None
    for item in pre:
        emit_plain(item)
    if prelim is not None:
        emit(f"{'#' * level_of.get(min(level_of, default=0), 2)} {escape_md(prelim.text)}")

    # Body.
    i = body_start
    while i < trans_start:
        item = items[i]
        i += 1
        if item.rows is not None:
            emit(render_table(item.rows))
            continue
        text = item.text
        if is_note(text):
            emit(f"*{escape_md(text)}*")
            continue
        div = match_division(text)
        if div:
            name = div.name
            if not name and i < trans_start:
                nxt = items[i]
                if (
                    nxt.rows is None
                    and not is_note(nxt.text)
                    and not ARTICLE_RE.match(nxt.text)
                    and not ARTICLE_RANGE_RE.match(nxt.text)
                    and not match_division(nxt.text)
                    and not TRANSITORIOS_RE.match(nxt.text)
                    and len(nxt.text) < 250
                ):
                    name = nxt.text
                    i += 1
            heading = div.label + (" · " + name if name else "")
            emit(f"{'#' * level_of[div.rank]} {escape_md(heading)}")
            divisions[div.kind] = divisions.get(div.kind, 0) + 1
            continue
        m = ARTICLE_RANGE_RE.match(text) if text[:1].isupper() else None
        if m:
            label = text[: m.start("sep")].strip() + "."
            articles.append(ArticleRef(label=label, number=int(m.group("a")), last=int(m.group("b"))))
            emit(f"{'#' * article_level} {escape_md(label)}")
            if m.group("rest").strip():
                emit(escape_md(m.group("rest").strip()))
            continue
        if style == "words" and (m := WORD_ARTICLE_RE.match(text)) and (number := word_article_number(m["words"])):
            label = normalize_space(m["suf"]) + "."
            articles.append(ArticleRef(label=label, number=number))
            emit(f"{'#' * article_level} {escape_md(label)}")
            if m["rest"].strip():
                emit(escape_md(m["rest"].strip()))
            continue
        quote = text[0] if style == "quoted" and text.startswith(_QUOTES) else ""
        text = re.sub(r"^\.\s+(?=Art[ií]culo\s+\d)", "", text)  # ". Artículo 40." (Reg_LFCine)
        # "[Artículo 39. ...]" (LGT, 2013 to 2017) is an article. "[Artículo 3 Bis. Suprimido]"
        # (LGCS, LGIPE) is not any more: the SCJN invalidated the decree that added it.
        if text.startswith("[Art") and "suprimid" not in text.lower():
            quote = "["
        m = match_article(text[len(quote) :].lstrip())
        if not m and articles and (bare := _BARE_ARTICLE_RE.match(text)) and len(text) < 120:
            # "Artículo 260 Derogado": no punctuation, so only if it is the next number.
            m = bare if article_number(bare) == articles[-1].number + 1 else None
        if m:
            text = text[len(quote) :].lstrip()
            # Headings always end in "." ("Artículo 890-" in the source becomes
            # "Artículo 890."), so anchors and labels are uniform.
            label = text[: m.end("suf")].strip().rstrip(".") + "."
            label = re.sub(r"^(art[ií]culo)\.\s*", r"\1 ", label, flags=re.IGNORECASE)  # "Artículo. 12.-"
            articles.append(
                ArticleRef(
                    label=normalize_space(label),
                    number=article_number(m),
                    suffix=normalize_space(m.group("suf") or "").strip(" .-"),
                )
            )
            emit(f"{'#' * article_level} {escape_md(normalize_space(label))}")
            rest = (m.groupdict().get("rest") or "").strip()
            if rest:
                emit(escape_md(quote + rest))  # the closing quote is at the end of the article
            continue
        if _LOOKS_LIKE_ARTICLE.match(text):
            unparsed.append(text[:60])
        emit_plain(item)

    # Transitorios of the original text and of each reform decree.
    transitorio_blocks = 0
    reform_decrees = 0
    in_reforms = False
    i = trans_start
    while i < len(items):
        item = items[i]
        i += 1
        if item.rows is not None:
            emit(render_table(item.rows))
            continue
        text = item.text.replace("\n", " ")
        nxt = next((x for x in items[i : i + 2] if x.rows is None), None)
        if REFORM_TRANSITORIOS_RE.match(text):
            in_reforms = True
            emit(f"## {escape_md(text)}")
            continue
        if not in_reforms and is_decree_transitorios(text):
            # When it opens the section it is a heading, so the last article
            # ends there; later titles of the same decree are bold. Neither
            # counts as a block of transitorios: the decree's own
            # "TRANSITORIOS" that follows keeps its ## heading.
            emit(f"## {escape_md(text)}" if i - 1 == trans_start else f"**{escape_md(text)}**")
            continue
        if nxt is not None and PUBLISHED_RE.match(nxt.text) and len(text) > 15 and not PUBLISHED_RE.match(text):
            reform_decrees += 1
            emit(f"### {escape_md(text)}")
            continue
        if PUBLISHED_RE.match(text):
            emit(f"*{escape_md(text)}*")
            continue
        if TRANSITORIOS_RE.match(text):
            transitorio_blocks += 1
            if not in_reforms and transitorio_blocks == 1:
                emit(f"## {escape_md(text)}")
            else:
                emit(f"**{escape_md(text)}**")
            continue
        if is_note(text):
            emit(f"*{escape_md(text)}*")
            continue
        m = ORDINAL_ARTICLE_RE.match(text) or ARTICLE_RE.match(text)
        if m:
            split = m.start("rest")
            label = text[:split].strip()
            rest = text[split:].strip()
            emit(f"**{escape_md(label)}** {escape_md(rest)}".rstrip())
            continue
        emit(escape_md(text))

    if not articles:
        warnings.append("no articles parsed in the body")
    warnings += [f"article-like paragraph not parsed: {u}" for u in unparsed]
    body = insert_transcriptions("\n\n".join(out) + "\n")
    return ParsedLaw(
        title=title,
        header=header,
        last_reform=last_reform,
        last_decree=max(decree_dates, default=None),
        markdown_body=body,
        articles=articles,
        divisions=divisions,
        transitorio_blocks=transitorio_blocks,
        reform_decrees=reform_decrees,
        warnings=warnings,
    )


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------


@dataclass
class Validation:
    articles: int
    highest: int
    missing: list[int]
    duplicates: list[str]
    out_of_order: list[str]

    @property
    def ok(self) -> bool:
        return not self.missing and not self.duplicates and not self.out_of_order


def validate_articles(articles: list[ArticleRef]) -> Validation:
    """Check that body articles run 1..N without gaps, repeats or reordering.

    Repealed articles stay in the text ("Artículo 9o.- Se deroga."), so a gap
    in the numbering almost always means the parser missed an article label,
    and a repeated label means two articles were merged into one key.
    """
    seen: set[tuple] = set()
    numbers: set[int] = set()
    duplicates: list[str] = []
    out_of_order: list[str] = []
    prev: tuple | None = None
    for a in articles:
        if a.last is not None and a.number in numbers:
            # "Artículos 60 al 68.- Se derogan.", a note after the articles themselves
            # (Ley de Premios, Estímulos y Recompensas Civiles).
            continue
        key = (a.number, suffix_key(a.suffix))
        if key in seen:
            duplicates.append(a.label)
        seen.add(key)
        # Suffix order varies between laws (the CFF has 29 Bis before 29-A but
        # 70-A before 70 Bis), so only a smaller base number counts as disorder.
        if prev is not None and a.number < prev[0]:
            out_of_order.append(a.label)
        prev = key
        numbers.update(range(a.number, (a.last or a.number) + 1))
    highest = max(numbers, default=0)
    missing = [n for n in range(1, highest + 1) if n not in numbers]
    return Validation(len(articles), highest, missing, duplicates, out_of_order)
