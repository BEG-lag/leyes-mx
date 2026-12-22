from pathlib import Path

import pytest

from leyes_mx.doc import DocFormatError, read_blocks, read_blocks_from_path
from leyes_mx.listas import ListTables, _Level, _Override, format_number
from leyes_mx.simbolos import field_symbol, symbol

FIXTURE = Path(__file__).parent / "fixtures" / "mini-ley.doc"


def texts(blocks):
    return [b.text for b in blocks if not b.is_table]


def test_reads_paragraphs_in_order():
    blocks = read_blocks_from_path(FIXTURE)
    paragraphs = texts(blocks)
    assert paragraphs[0] == "LEY DE PRUEBA"
    assert "Última reforma publicada DOF 15-03-2024" in paragraphs
    assert paragraphs.index("TRANSITORIOS") > paragraphs.index("Artículo 2o. Bis.- Se deroga.")


def test_manual_line_break_is_kept_inside_the_paragraph():
    assert "TÍTULO PRIMERO\nDisposiciones Generales" in texts(read_blocks_from_path(FIXTURE))


def test_field_codes_are_dropped_and_results_kept():
    article = next(t for t in texts(read_blocks_from_path(FIXTURE)) if t.startswith("Artículo 1o."))
    assert "HYPERLINK" not in article
    assert article.endswith("Véase el Diario Oficial.")


def test_tables_become_rows_of_cells():
    tables = [b for b in read_blocks_from_path(FIXTURE) if b.is_table]
    assert len(tables) == 1
    assert tables[0].rows == [["Año", "Horas"], ["2026", "48"], ["2030", "40"]]


def test_rejects_files_that_are_not_word_documents():
    with pytest.raises(DocFormatError):
        read_blocks(b"<html>404 Not Found</html>")


# listas-simbolos.doc: what a list, "Insert symbol", a SYMBOL field and a row of 60 cells look
# like inside a .doc. The expected text is what LibreOffice and Word show for the same file.
LISTS = FIXTURE.with_name("listas-simbolos.doc")


def test_numbers_that_word_computes_are_part_of_the_text():
    paragraphs = texts(read_blocks_from_path(LISTS))
    at = paragraphs.index("Artículo 1. Los permisos se otorgan:")
    assert paragraphs[at + 1 : at + 6] == [
        "I. Para ferias;",
        "II. Para hipódromos:",
        "a) De planta, y",
        "b) Temporales, y",
        "III. Para sorteos.",
    ]
    # Another list starts again.
    assert "I. Nombre, y" in paragraphs and "II. Domicilio." in paragraphs


def test_inserted_symbols_are_not_a_parenthesis():
    paragraphs = texts(read_blocks_from_path(LISTS))
    assert "Artículo 3. Son isómeros Δ9 (11) y 7α, si la suma ΣQi es ≤ 20 (veinte)." in paragraphs
    assert "• Parque Nacional, y “Ley”." in paragraphs


def test_a_row_with_many_cells_does_not_run_into_the_next():
    # Its properties do not fit in their page and Word keeps them in another stream.
    (table,) = [b for b in read_blocks_from_path(LISTS) if b.is_table]
    assert [len(row) for row in table.rows] == [60, 60, 60]
    assert [row[:3] for row in table.rows] == [["A.V.", "1", "2"], ["0.8", "1%", "2%"], ["0.7", "6%", "7%"]]


def test_symbol_fonts():
    assert [symbol("Symbol", 0xF000 + ord(c)) for c in "DSab"] == ["Δ", "Σ", "α", "β"]
    assert symbol("Symbol", 0x37) == "7" and symbol("Wingdings", 0xF0A7) == "•"
    assert field_symbol(' SYMBOL 163 \\f "Symbol" \\s 7 ') == "≤"
    assert field_symbol(" símbolo 183 \\f Symbol \\s 9 \\h ") == "•"
    assert field_symbol(' HYPERLINK "http://www.diputados.gob.mx" ') is None


def test_list_numbers():
    assert [format_number(n, 1) for n in (4, 9, 14, 40)] == ["IV", "IX", "XIV", "XL"]
    assert [format_number(n, 4) for n in (1, 26, 27)] == ["a", "z", "aa"]
    # Format 255 has no number: Word hides it, and so do we.
    hidden = ListTables({7: [_Level(1, 255, "\x00", legal=True)]}, [(7, {})])
    assert hidden.counters().next(0, 1, 0) == ""


def test_a_list_can_start_at_another_number():
    tables = ListTables({7: [_Level(1, 1, "\x00.")]}, [(7, {}), (7, {0: _Override(start=10)})])
    numbers = tables.counters()
    assert [numbers.next(0, ilfo, 0) for ilfo in (1, 1, 2, 2)] == ["I.", "II.", "X.", "XI."]
