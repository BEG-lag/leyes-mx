from datetime import date

import pytest

from leyes_mx.cli import markdown_articles
from leyes_mx.doc import IMAGE, Block
from leyes_mx.parse import (
    ARTICLE_RE,
    IMAGE_NOTE,
    ArticleRef,
    escape_md,
    fix_roman_label,
    is_note,
    match_division,
    parse_law,
    render_table,
    suffix_key,
    validate_articles,
)


def law(*paragraphs, tables=None):
    blocks = [Block(text=p) for p in paragraphs]
    for at, rows in tables or []:
        blocks.insert(at, Block(rows=rows))
    return parse_law(blocks)


HEADER = (
    "LEY DE PRUEBA",
    "Nueva Ley publicada en el Diario Oficial de la Federación el 2 de enero de 2020",
    "TEXTO VIGENTE",
    "Última reforma publicada DOF 15-03-2024",
)


@pytest.mark.parametrize(
    ("text", "label", "number", "suffix", "rest"),
    [
        ("Artículo 1o.- La presente Ley", "Artículo 1o", 1, "", "La presente Ley"),
        ("Artículo 1o. En los Estados Unidos", "Artículo 1o", 1, "", "En los Estados Unidos"),
        ("Artículo 123. Toda persona", "Artículo 123", 123, "", "Toda persona"),
        ("Artículo 3o. Bis.- Para efectos", "Artículo 3o. Bis", 3, "Bis", "Para efectos"),
        ("Artículo 15-A.- Se consideran", "Artículo 15-A", 15, "A", "Se consideran"),
        ("Artículo 103-Bis.- La celebración", "Artículo 103-Bis", 103, "Bis", "La celebración"),
        ("Artículo 353-Ñ.- Los sindicatos", "Artículo 353-Ñ", 353, "Ñ", "Los sindicatos"),
        ("ARTICULO 27.- Las tierras", "ARTICULO 27", 27, "", "Las tierras"),
        ("Artículo 1916 Bis.- No estará", "Artículo 1916 Bis", 1916, "Bis", "No estará"),
    ],
)
def test_article_labels(text, label, number, suffix, rest):
    m = ARTICLE_RE.match(text)
    assert m
    assert text[: m.end("suf")].strip() == label
    assert int(m.group("num")) == number
    assert (m.group("suf") or "").strip(" .-") == suffix
    assert m.group("rest") == rest


@pytest.mark.parametrize(
    "text",
    ["Artículo reformado DOF 30-11-2012", "Artículos transitorios", "Artículo 27 constitucional establece"],
)
def test_not_article_labels(text):
    assert ARTICLE_RE.match(text) is None


@pytest.mark.parametrize(
    "text",
    [
        "Párrafo reformado DOF 15-01-2026",
        "Artículo reformado DOF 28-04-1978, 30-11-2012",
        "Capítulo adicionado DOF 28-04-1978. Denominación reformada DOF 30-11-2012",
        "Fe de erratas al párrafo DOF 06-09-1993",
        "Fracción recorrida DOF 01-05-2019",
    ],
)
def test_reform_notes(text):
    assert is_note(text)


@pytest.mark.parametrize(
    "text",
    [
        "Artículo 9o.- Se deroga.",
        "XIX. Con base en esta Constitución, la tenencia de le (sic DOF 03-02-1983) tierra ejidal",
        "La Federación publicará en el DOF el decreto respectivo.",
    ],
)
def test_law_text_is_not_a_note(text):
    assert not is_note(text)


@pytest.mark.parametrize(
    ("text", "kind", "label", "name"),
    [
        ("TÍTULO PRIMERO", "titulo", "TÍTULO PRIMERO", ""),
        ("TITULO PRIMERO\nPrincipios Generales", "titulo", "TITULO PRIMERO", "Principios Generales"),
        ("Capítulo III BIS", "capitulo", "Capítulo III BIS", ""),
        ("Capítulo Único", "capitulo", "Capítulo Único", ""),
        ("Sección Primera", "seccion", "Sección Primera", ""),
        ("LIBRO SEGUNDO", "libro", "LIBRO SEGUNDO", ""),
        ("PRIMERA PARTE", "parte", "PRIMERA PARTE", ""),
    ],
)
def test_divisions(text, kind, label, name):
    div = match_division(text)
    assert div is not None
    assert (div.kind, div.label, div.name) == (kind, label, name)


def test_sentence_starting_with_capitulo_is_not_a_heading():
    assert match_division("Capítulo I de esta Ley, se aplicará supletoriamente") is None


def test_structure_headings_and_articles():
    parsed = law(
        *HEADER,
        "Al margen un sello con el Escudo Nacional.",
        "TÍTULO PRIMERO",
        "Disposiciones Generales",
        "Capítulo I",
        "Del Objeto",
        "Artículo 1o.- Esta Ley es de orden público.",
        "Párrafo reformado DOF 15-03-2024",
        "Artículo 2o.- Para efectos de esta Ley:",
        "TRANSITORIOS",
        "Primero.- Entra en vigor al día siguiente.",
    )
    md = parsed.markdown_body
    assert parsed.title == "LEY DE PRUEBA"
    assert parsed.last_reform == date(2024, 3, 15)
    assert "## TÍTULO PRIMERO · Disposiciones Generales" in md
    assert "### Capítulo I · Del Objeto" in md
    assert "#### Artículo 1o.\n\nEsta Ley es de orden público." in md
    assert "*Párrafo reformado DOF 15-03-2024*" in md
    assert "## TRANSITORIOS" in md
    assert "**Primero.-** Entra en vigor al día siguiente." in md
    assert [a.label for a in parsed.articles] == ["Artículo 1o.", "Artículo 2o."]


def test_heading_levels_follow_the_divisions_in_use():
    parsed = law(*HEADER, "Capítulo I", "Del Objeto", "Artículo 1.- Uno.", "Artículo 2.- Dos.")
    assert "## Capítulo I · Del Objeto" in parsed.markdown_body
    assert "### Artículo 1." in parsed.markdown_body


def test_transitorios_of_reform_decrees():
    parsed = law(
        *HEADER,
        "Artículo 1.- Uno.",
        "TRANSITORIOS",
        "Único.- Vigencia.",
        "ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA",
        "DECRETO por el que se reforma la Ley de Prueba.",
        "Publicado en el Diario Oficial de la Federación el 15 de marzo de 2024",
        "Artículo Único.- Se reforma el artículo 1.",
        "Transitorio",
        "Único.- El presente Decreto entrará en vigor al día siguiente.",
    )
    md = parsed.markdown_body
    assert "### DECRETO por el que se reforma la Ley de Prueba." in md
    assert "*Publicado en el Diario Oficial de la Federación el 15 de marzo de 2024*" in md
    assert "**Artículo Único.-** Se reforma el artículo 1." in md
    assert parsed.reform_decrees == 1
    # Transitorio articles are not body articles.
    assert parsed.article_count == 1


def test_decree_article_that_introduces_transitorios_ends_the_body():
    # LIH: "ARTÍCULO SEGUNDO" of the decree of 11-08-2014 comes right after the last
    # article (64) and opens the transitorios with a sentence, not with a title.
    parsed = law(
        *HEADER,
        "Artículo 1.- Pagará el impuesto que se cause.",
        "ARTÍCULO SEGUNDO. Se establecen las siguientes disposiciones transitorias de la Ley de Ingresos "
        "sobre Hidrocarburos:",
        "I. La presente Ley entrará en vigor al día siguiente de su publicación.",
        "Transitorios",
        "Primero. El presente Decreto entrará en vigor al día siguiente.",
    )
    md = parsed.markdown_body
    article = md.split("## Artículo 1.\n", 1)[1].split("\n## ", 1)[0]
    assert article.strip() == "Pagará el impuesto que se cause."
    assert "\n## ARTÍCULO SEGUNDO. Se establecen las siguientes disposiciones transitorias" in md
    assert parsed.article_count == 1
    # A numbered article of the law that talks about transitorios is still an article.
    same = law(
        *HEADER,
        "Artículo 1.- Uno.",
        "Artículo 2.- Se establecen las siguientes disposiciones transitorias de la Ley de Prueba:",
    )
    assert same.article_count == 2


def test_untitled_decree_articles_end_the_body():
    # LISR: articles Octavo to Décimo of the decree of 11-12-2013 come right
    # after the last article (215), with no "TRANSITORIOS" heading of their own.
    parsed = law(
        *HEADER,
        "Artículo 1.- Las personas morales aplicarán lo dispuesto en el artículo 12.",
        "Artículo adicionado DOF 12-11-2021",
        "DISPOSICIONES DE VIGENCIA TEMPORAL DE LA LEY DEL IMPUESTO SOBRE LA RENTA",
        "ARTÍCULO OCTAVO. Durante el ejercicio fiscal de 2014, los intereses.",
        "DISPOSICIONES TRANSITORIAS DE LA LEY DEL IMPUESTO SOBRE LA RENTA",
        "ARTÍCULO NOVENO. Se estará a lo siguiente:",
        "I. La Ley entrará en vigor el 1 de enero de 2014.",
        "TRANSITORIOS",
        "Primero. El presente Decreto entrará en vigor el 1 de enero de 2014.",
        "ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA",
        "DECRETO por el que se reforma la Ley del Impuesto sobre la Renta.",
        "Publicado en el Diario Oficial de la Federación el 18 de noviembre de 2015",
        "DISPOSICIONES TRANSITORIAS DE LA LEY DEL IMPUESTO SOBRE LA RENTA",
        "Artículo Segundo. Se estará a lo siguiente.",
    )
    md = parsed.markdown_body
    article = md.split("## Artículo 1.\n", 1)[1].split("\n## ", 1)[0]
    assert article.rstrip().endswith("*Artículo adicionado DOF 12-11-2021*")
    assert "OCTAVO" not in article
    assert "\n## DISPOSICIONES DE VIGENCIA TEMPORAL DE LA LEY DEL IMPUESTO SOBRE LA RENTA\n" in md
    assert "\n**DISPOSICIONES TRANSITORIAS DE LA LEY DEL IMPUESTO SOBRE LA RENTA**\n" in md
    assert "**ARTÍCULO OCTAVO.** Durante el ejercicio" in md
    # The decree's own transitorios keep their heading; the titles are not counted.
    assert "\n## TRANSITORIOS\n" in md
    assert parsed.transitorio_blocks == 1
    # Inside reform decrees the same title stays plain text.
    assert "\nDISPOSICIONES TRANSITORIAS DE LA LEY DEL IMPUESTO SOBRE LA RENTA\n\n**Artículo Segundo.**" in md
    assert parsed.article_count == 1


@pytest.mark.parametrize(
    "text",
    [
        "Disposiciones transitorias de la Ley del Impuesto sobre la Renta establecen el plazo.",
        "DISPOSICIONES TRANSITORIAS DE LA LEY DEL IMPUESTO SOBRE LA RENTA. Se estará a lo siguiente",
    ],
)
def test_prose_about_transitorias_stays_in_the_article(text):
    parsed = law(*HEADER, "Artículo 1.- Uno.", text, "Artículo 2.- Dos.")
    assert parsed.article_count == 2
    assert "## Disposiciones" not in parsed.markdown_body
    assert "## DISPOSICIONES" not in parsed.markdown_body


def test_one_cell_tables_are_quotes_and_others_are_tables():
    assert render_table([["Nota: texto\n\nsegundo párrafo"]]) == "> Nota: texto\n>\n> segundo párrafo"
    table = render_table([["1", "Pérdida | total", "85%"]])
    assert table.splitlines()[1] == "|---|---|---|"
    assert "Pérdida \\| total" in table


@pytest.mark.parametrize(
    ("raw", "escaped"),
    [
        ("3. Lo que", "3\\. Lo que"),
        ("- guion", "\\- guion"),
        ("# no es encabezado", "\\# no es encabezado"),
        ("los _Juntas_ y *notas*", "los \\_Juntas\\_ y \\*notas\\*"),
        ("I. Fracción", "I. Fracción"),
        ("a < b y <script>", "a < b y &lt;script>"),
        ("de $1,000.00 a $5,000.00", "de \\$1,000.00 a \\$5,000.00"),
    ],
)
def test_markdown_escaping(raw, escaped):
    assert escape_md(raw) == escaped


def test_validation_reports_gaps_duplicates_and_order():
    refs = [
        ArticleRef("A1", 1),
        ArticleRef("A3", 3),
        ArticleRef("A3", 3),
        ArticleRef("A2", 2),
        ArticleRef("A4", 4),
        ArticleRef("A4 Bis", 4, "Bis"),
        ArticleRef("A4-A", 4, "A"),
    ]
    v = validate_articles(refs)
    assert v.missing == []
    assert v.duplicates == ["A3"]
    assert v.out_of_order == ["A2"]
    v = validate_articles([ArticleRef("A1", 1), ArticleRef("A4", 4)])
    assert v.missing == [2, 3]
    assert not v.ok


def test_ranges_fill_the_numbering():
    v = validate_articles([ArticleRef("A1", 1), ArticleRef("Artículos 2 a 9", 2, last=9), ArticleRef("A10", 10)])
    assert v.ok and v.highest == 10


def test_suffix_order():
    assert suffix_key("") < suffix_key("Bis") < suffix_key("Ter") < suffix_key("Quáter")
    assert suffix_key("A") < suffix_key("B") < suffix_key("N") < suffix_key("Ñ") < suffix_key("O")
    # Código Fiscal: 29, 29 Bis, 29-A, 29-A Bis, 29-B; "Bis" and "B" never collide.
    keys = [suffix_key(s) for s in ("", "Bis", "A", "A Bis", "B")]
    assert keys == sorted(keys) and len(set(keys)) == 5


def test_letter_suffixes_and_ordinals():
    cases = {
        "Artículo 228 a.- Los términos": ("228", "a"),
        "Artículo 228 a bis.- Los": ("228", "a bis"),
        "Artículo 228 o.- Los": ("228", "o"),
        "Artículo 8o.-A.- El ejercicio": ("8", "A"),
        "Artículo 5o.-A. Los actos": ("5", "A"),
        "Artículo 410 A.- El adoptado": ("410", "A"),
        "Artículo 199 Sextus. Los delitos": ("199", "Sextus"),
    }
    for text, (num, suffix) in cases.items():
        m = ARTICLE_RE.match(text)
        assert m, text
        assert (m.group("num"), (m.group("suf") or "").strip(" .-")) == (num, suffix), text
    m = ARTICLE_RE.match("Artículo 5o.- A falta de disposición expresa")
    assert m.group("suf") == "" and m.group("rest").startswith("A falta")
    m = ARTICLE_RE.match("Artículo 5o. A los socios corresponde")
    assert m.group("suf") == "" and m.group("rest").startswith("A los")


def test_label_alone_and_lowercase_prose():
    parsed = law(
        *HEADER,
        "Artículo 1.- Uno.",
        "Artículo 2",
        "El texto del artículo dos va en el párrafo siguiente.",
        "artículo 3. no es una etiqueta, es texto en minúsculas.",
        "Artículo 3.- Tres.",
    )
    md = parsed.markdown_body
    assert "## Artículo 2.\n\nEl texto del artículo dos" in md
    assert [a.number for a in parsed.articles] == [1, 2, 3]
    assert "artículo 3. no es una etiqueta" in md


@pytest.mark.parametrize(
    ("raw", "fixed"),
    [
        ("lV. En materia de registro de constancias:", "IV. En materia de registro de constancias:"),
        ("Xl.- Cuando se trate de partes de vehículos;", "XI.- Cuando se trate de partes de vehículos;"),
        ("Vll) Lo demás", "VII) Lo demás"),
        ("IV. Sin errata", "IV. Sin errata"),
        ("la fracción lV. citada", "la fracción lV. citada"),  # only at the start
        ("ll. no lleva romano en mayúscula", "ll. no lleva romano en mayúscula"),
        ("lVl. no es romano válido", "lVl. no es romano válido"),
        ("VIl. alias", "VII. alias"),
        ("Lic. Pérez", "Lic. Pérez"),
    ],
)
def test_fraction_label_with_lowercase_l(raw, fixed):
    assert fix_roman_label(raw) == fixed


def test_fraction_label_fixed_inside_an_article():
    parsed = law(*HEADER, "Artículo 1.- Corresponden:", "I. Una;", "II. Dos;", "III. Tres;", "lV. Cuatro.")
    assert "\nIV. Cuatro." in parsed.markdown_body
    assert "lV." not in parsed.markdown_body


def test_lowercase_l_fractions_outside_a_lettered_list():
    # Ley Aduanera: "l.", "ll." y "lll." por "I.", "II." y "III."
    md = law(*HEADER, "Artículo 1.- Requisitos:", "l. Ser mexicano.", "ll. No haber sido condenado.").markdown_body
    assert "I. Ser mexicano." in md
    assert "II. No haber sido condenado." in md
    md = law(*HEADER, "Artículo 1.- Lista:", "k. Uno.", "l. Dos.").markdown_body
    assert "\nl. Dos." in md


@pytest.mark.parametrize(
    ("text", "label"),
    [
        ("Artículo 270 Bis-1.- La acción", "Artículo 270 Bis-1."),  # LCM
        ("Artículo 350 BIS-6.- Sólo podrá", "Artículo 350 BIS-6."),  # LGS
        ("Artículo 77 bis 35 A.- Se deroga.", "Artículo 77 bis 35 A."),
        ("Artículo 77 bis 16. Los recursos", "Artículo 77 bis 16."),
        ("ARTÍCULO 58-1. El juicio", "ARTÍCULO 58-1."),  # LFPCA
        ("ARTÍCULO 58-15.- Salvo que", "ARTÍCULO 58-15."),
        ("Artículo 26-LL.- (Se deroga).", "Artículo 26-LL."),  # LIEPS
        ("Artículo 31-A-1. Por la presentación", "Artículo 31-A-1."),  # LFD
        ("Artículo 195-Z-11 Bis. Por los servicios", "Artículo 195-Z-11 Bis."),
        ("Artículo 81- B.- Para operar", "Artículo 81- B."),  # LGOAAC
        ("ARTICULO 1/o BIS. La Guardia", "ARTICULO 1/o BIS."),  # LOEFAM
        ("Artículo 1,000.- Los Contramaestres", "Artículo 1,000."),  # OGA
    ],
)
def test_numbered_suffixes(text, label):
    parsed = law(*HEADER, "Artículo 1.- Uno.", text)
    assert parsed.articles[-1].label == label


def test_numbered_suffixes_are_different_articles():
    labels = ("58", "58-A", "58-1", "58-10", "58-11")
    parsed = law(*HEADER, *(f"Artículo {x}.- Texto." for x in labels))
    assert not validate_articles(parsed.articles).duplicates


def test_latin_suffixes_up_to_nineteen():
    # Ley de Aviación Civil, artículos 78 Bis a 78 Novodecies.
    words = "Bis Ter Quáter Quinquies Sexies Septies Octies Nonies Decies Undecies Duodecies Terdecies Quaterdecies"
    words += " Quinquiesdecies Sexiesdecies Septdecies Octodecies Novodecies"
    parsed = law(*HEADER, "Artículo 1.- Uno.", *(f"Artículo 1 {w}. Texto." for w in words.split()))
    assert parsed.article_count == 19
    assert not validate_articles(parsed.articles).duplicates
    keys = [suffix_key(a.suffix) for a in parsed.articles]
    assert keys == sorted(keys)


def test_section_with_ordinal_number_is_a_heading():
    md = law(*HEADER, "SECCIÓN 6a.", "De las denuncias", "Artículo 1.- Uno.").markdown_body
    assert "## SECCIÓN 6a · De las denuncias" in md


def test_spaced_transitorios_end_the_body():
    # Ley Aduanera: el título viene como "T r a n s i t o r i o s".
    md = law(*HEADER, "Artículo 1.- Uno.", "T r a n s i t o r i o s", "Primero. Vigencia.").markdown_body
    assert "## Transitorios\n\n**Primero.** Vigencia." in md


def test_reform_transitorios_end_the_body_without_a_previous_heading():
    # Ley sobre el Contrato de Seguro: no tiene transitorios propios.
    md = law(*HEADER, "Artículo 1.- Uno.", "ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA", "Nota.").markdown_body
    assert "## ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA" in md


def test_images_leave_a_visible_mark():
    # LSS 168, fr. IV: la tabla de la cuota social es una imagen en el .doc.
    md = law(*HEADER, "Artículo 1.- Conforme a la tabla siguiente:", IMAGE, f"MRU {IMAGE}{IMAGE} fin").markdown_body
    assert IMAGE_NOTE in md
    assert "MRU [imagen] fin" in md
    assert IMAGE not in md


def test_range_that_repeals_articles_already_listed_is_not_an_error():
    parsed = law(
        *HEADER, "Artículo 1.- Uno.", "Artículo 2.- Dos.", "Artículos 1 al 2.- Se derogan.", "Artículo 3.- Tres."
    )
    assert validate_articles(parsed.articles).ok


@pytest.mark.parametrize(
    "label",
    [
        "CAPÍTULO CUARTO",
        "Sección cuarta",
        "TITULO ONCE",
        "TITULO DECIMOSEGUNDO",
        "TÍTULO VIGESIMOPRIMERO",
        "TÍTULO ESPECIAL",
        "TÍTULO ESPECIAL BIS",
        "SECCION B",
    ],
)
def test_name_of_the_division_goes_to_its_heading(label):
    # "CUARTO" empieza con C y se leía como número romano: el nombre caía en el artículo anterior.
    md = law(*HEADER, "Artículo 1.- Uno.", label, "Del Juicio Oral", "Artículo 2.- Dos.").markdown_body
    assert f"## {label} · Del Juicio Oral" in md
    assert "Uno.\n\n## " in md


def test_prose_is_not_a_division():
    for text in ("Título oficial", "Capítulo a que se refiere", "Sección C del anexo", "Parte civil en el proceso"):
        assert match_division(text) is None, text


@pytest.mark.parametrize("word", ["Sexties", "Sexíes"])
def test_spellings_of_sexies(word):
    # LGDNNA 135 Sexties y LGV 84 Sexíes quedaban dentro del artículo anterior.
    parsed = law(*HEADER, "Artículo 1.- Uno.", f"Artículo 1 {word}. Otro.", "Artículo 1 Septies. Otro más.")
    assert parsed.article_count == 3 and validate_articles(parsed.articles).ok


@pytest.mark.parametrize(
    "dots",
    [
        "Artículo Segundo a Artículo Cuarto.- …….",
        "ARTÍCULO SEGUNDO.- ..........",
        "Artículo Tercero y Artículo Cuarto.- ………",
    ],
)
def test_dots_of_the_decree_end_the_body(dots):
    md = law(*HEADER, "Artículo 1.- Uno.", dots, "TRANSITORIOS", "Primero.- Vigencia.").markdown_body
    assert "Uno.\n\n## Art" in md or "Uno.\n\n## ART" in md
    assert "## TRANSITORIOS" in md


def test_articles_numbered_with_words_when_the_law_has_no_others():
    # Ley para Conservar la Neutralidad del País.
    p = law(
        *HEADER,
        '"El Congreso de los Estados Unidos Mexicanos, decreta:',
        "ARTICULO PRIMERO.- No serán admitidos los submarinos.",
        "ARTICULO SEGUNDO.- Se deroga.",
        "ARTICULO DECIMO PRIMERO.- No se permitirá.",
        "ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA",
        "Artículo Cuarto.- Se deroga el Artículo Segundo.",
    )
    assert [(a.label, a.number) for a in p.articles] == [
        ("ARTICULO PRIMERO.", 1),
        ("ARTICULO SEGUNDO.", 2),
        ("ARTICULO DECIMO PRIMERO.", 11),
    ]
    assert "## ARTICULO PRIMERO.\n\nNo serán admitidos los submarinos." in p.markdown_body
    assert [a.number for a in markdown_articles(p.markdown_body)] == [1, 2, 11]


def test_articles_numbered_with_words_are_of_the_decree_when_the_law_has_numbers():
    p = law(
        *HEADER, "ARTICULO PRIMERO.- Se expide la Ley de Prueba.", "Artículo 1.- Texto.", "ARTICULO SEGUNDO.- Otro."
    )
    assert [a.label for a in p.articles] == ["Artículo 1."]
    # The decree article that opens the transitorios is a heading too.
    assert [a.number for a in markdown_articles("## Artículo 1.\n\nTexto.\n\n## ARTÍCULO SEGUNDO.\n")] == [1]


def test_articles_in_quotes_inside_the_decree():
    # Impuesto sobre servicios expresamente declarados de interés público (1968).
    p = law(
        *HEADER,
        "ARTICULO NOVENO.- Se establece un impuesto.",
        '"ARTICULO 1o.- El impuesto grava:',
        'a).- Los pagos".',
        '"ARTICULO 2o.- Son sujetos del impuesto".',
        "ARTICULO DECIMO.- ..........",
        "TRANSITORIOS.",
        "ARTICULO PRIMERO.- Entrará en vigor.",
    )
    assert [a.label for a in p.articles] == ["ARTICULO 1o.", "ARTICULO 2o."]
    assert '## ARTICULO 2o.\n\n"Son sujetos del impuesto".' in p.markdown_body


def test_badly_typed_article_labels():
    p = law(
        *HEADER,
        "Artículo 1. Uno.",
        "Artículo. 2.- Dos.",  # LOPDC 12
        "[Artículo 3. Tres.]",  # LGT 39, invalidated by the SCJN
        "Artículo 4 Derogado",  # Reglamento del Senado 260
        "Artículo 5 Aseguramiento de flora y fauna",  # CMPP 234
        "[Artículo 5 Bis. Suprimido]",
        "Artículo 27 Constitucional y los demás aplicables",  # not the next number: prose
    )
    assert [(a.label, a.number) for a in p.articles] == [(f"Artículo {n}.", n) for n in range(1, 6)]
    assert "## Artículo 3.\n\n\\[Tres.]" in p.markdown_body or "## Artículo 3.\n\n[Tres.]" in p.markdown_body
    assert "Artículo 27 Constitucional" in p.markdown_body
    assert "#### Artículo 5 Bis" not in p.markdown_body


def test_header_date_with_a_dash_instead_of_a_hyphen():
    p = law("REGLAMENTO", "TEXTO VIGENTE", "Última reforma publicada DOF 06–06-1947", "Artículo 1.- Uno.")
    assert p.last_reform == date(1947, 6, 6)


def test_titles_before_the_label_belong_to_the_article_that_follows():
    # Reglamento de la LFPDPPP.
    body = [x for n in range(1, 13) for x in (f"Tema {n}", f"Artículo {n}. Texto del artículo {n}.")]
    p = law(*HEADER, "CAPÍTULO I", "Disposiciones generales", *body)
    assert p.article_count == 12
    assert "## Artículo 2.\n\nTema 2" in p.markdown_body
    second = p.markdown_body.split("Artículo 2.\n")[1].split("#")[0]
    assert "Texto del artículo 2." in second and "Tema 3" not in second
