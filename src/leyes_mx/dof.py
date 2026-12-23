"""New laws, and reforms, that are in the DOF and not yet in LeyesBiblio.

The Cámara takes days or weeks to add a new law to its index. The decree that issues it already
has the whole text, so meanwhile it is read from the DOF (SIDOF, the open service of the
Secretaría de Gobernación) with the same parser as every other law, and its front matter says so.
When the Cámara has it, remove ``dof`` from the entry of ``catalog.yml``, set its ``key`` and run
``leyes update``: the new text replaces this one, with the same DOF date.

The same decrees reform laws whose text is still the old one. Those are not patched: they are
listed in ``data/pendientes.yml``, article by article, for whoever reads the law to be warned.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from bs4 import BeautifulSoup

from .doc import Block
from .parse import ParsedLaw, parse_law
from .render import SourceInfo, front_matter
from .vigencia import MONTHS, InForce

DOC_URL = "https://sidof.segob.gob.mx/notas/docFuente/{note}"
NOTE_URL = "https://sidof.segob.gob.mx/notas/{note}"

_ISSUES = re.compile(r"^Artículo\s+(\w+)\.-?\s*Se expide la (.+?),\s*para quedar como sigue:$", re.IGNORECASE)
_DECREE_ARTICLE = re.compile(
    r"^Artículo\s+(Primero|Segundo|Tercero|Cuarto|Quinto|Sexto|Séptimo|Octavo|Noveno|Décimo\b.*?|Único)\.-",
)

_ARTICLE = re.compile(
    r"^art[íi]culo\s+(\d+)(?:(?:o\b|[°º])\.?)?(\s+bis(?:\s+\d+)?)?(\s+[A-Z])?\s*(?:[.\-]|(?<=\.))",
    re.IGNORECASE,
)


@dataclass
class DofLaw:
    """The ``dof`` field of an entry of ``catalog.yml``."""

    note: int
    title: str
    published: date
    in_force: date | None = None  # only if it is later than the day after its publication
    in_force_note: str | None = None


def paragraphs(html: bytes | str) -> list[str]:
    """The paragraphs of a note: one ``div`` each. The page has no tables for these decrees."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    if soup.find(["table", "img"]):
        raise ValueError("the note has tables or images: read it by hand")
    found = (re.sub(r"\s+", " ", d.get_text("")).strip() for d in soup.find_all("div") if not d.find("div"))
    return [p for p in found if p]


def law_paragraphs(paras: list[str], title: str) -> list[str]:
    """Only the law ``title`` and the transitorios. The other articles of the decree reform other
    laws, and are left as ``……``, the way the Cámara does it."""
    marks = [i for i, p in enumerate(paras) if _DECREE_ARTICLE.match(p)]
    own = [i for i in marks if (m := _ISSUES.match(paras[i])) and m[2].casefold() == title.casefold()]
    ends = [i for i, p in enumerate(paras) if p.casefold() == "transitorios"]
    if len(own) != 1 or not ends:
        raise ValueError(f"{title}: {len(own)} articles of the decree issue it")
    end = ends[-1]
    kept = paras[: marks[0]]
    for i, start in enumerate(marks):
        stop = marks[i + 1] if i + 1 < len(marks) else end
        if start == own[0]:
            kept += paras[start:stop]
        else:
            kept.append(f"Artículo {_DECREE_ARTICLE.match(paras[start])[1]}.- ……")
    return kept + paras[end:]


def parse_dof(html: bytes | str, law: DofLaw) -> ParsedLaw:
    day = law.published
    header = [
        law.title.upper(),
        "TEXTO PUBLICADO EN EL DOF, TODAVÍA NO INCORPORADO POR LA CÁMARA DE DIPUTADOS",
        "Nueva Ley publicada en el Diario Oficial de la Federación el "
        f"{day.day} de {MONTHS[day.month - 1]} de {day.year}",
    ]
    return parse_law([Block(text=p) for p in [*header, *law_paragraphs(paragraphs(html), law.title)]])


def render_dof(parsed: ParsedLaw, law: DofLaw, *, slug: str, abbreviation: str, source: SourceInfo) -> str:
    fm = front_matter(
        title=law.title,
        abbreviation=abbreviation,
        slug=slug,
        published=law.published,
        last_reform=None,
        articles=parsed.article_count,
        source=source,
        reforms_url=None,
        force=InForce(since=law.in_force),
        force_note=law.in_force_note,
        publisher="Diario Oficial de la Federación",
    )
    return fm + "\n" + parsed.markdown_body


def amended_articles(paras: list[str], statute: str) -> list[str]:
    """The articles of ``statute`` that the decree changes, adds or repeals: ``77 bis 35 K``."""
    marks = [i for i, p in enumerate(paras) if _DECREE_ARTICLE.match(p)]
    end = max(i for i, p in enumerate(paras) if p.casefold() == "transitorios")
    for start, stop in zip(marks, [*marks[1:], end], strict=True):
        if statute.casefold() in paras[start].casefold() and not _ISSUES.match(paras[start]):
            heads = (_ARTICLE.match(p) for p in paras[start + 1 : stop])
            return [f"{m[1]}{(m[2] or '').lower()}{(m[3] or '').upper()}" for m in heads if m]
    raise ValueError(f"the decree does not reform {statute}")
