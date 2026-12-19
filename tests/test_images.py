"""Pictures of the .doc: their key, their transcription and the figures of the tariffs."""

import re
import struct
import zlib
from decimal import Decimal
from itertools import pairwise

import pytest

from leyes_mx import images
from leyes_mx.doc import IMAGE, IMAGE_KEY_END, Block
from leyes_mx.images import Transcription, parse_transcription, read_picture, transcriptions
from leyes_mx.parse import IMAGE_NOTE, parse_law

HEADER = (
    "LEY DE PRUEBA",
    "Nueva Ley publicada en el Diario Oficial de la Federación el 1 de enero de 2020",
    "TEXTO VIGENTE",
)


def record(kind, body, ver=0, inst=0):
    return struct.pack("<HHI", inst << 4 | ver, kind, len(body)) + body


def picf(*records, mapping=0x64):
    body = b"".join(records)
    head = struct.pack("<IHH", 0x44 + len(body), 0x44, mapping).ljust(0x44, b"\0")
    return head + body


def png(data, crop=None):
    props = b"".join(struct.pack("<Hi", 0x100 + i, int(v * 65536)) for i, v in (crop or {}).items())
    shape = record(0xF004, record(0xF00B, props, ver=3, inst=len(crop or {})), ver=15)
    blip = record(0xF01E, b"\0" * 17 + data, inst=0x6E0)
    return picf(shape, record(0xF007, b"\0" * 36 + blip, ver=2))


def law(*paragraphs):
    return parse_law([Block(text=p) for p in paragraphs]).markdown_body


@pytest.fixture
def known(monkeypatch):
    table = Transcription("tabla.md", ("aaaa",), "TARIFA\n\n| A | B |\n|---|---|\n| 1 | \\$2 |")
    formula = Transcription("formula.md", ("bbbb",), "= (D + MPI) - DN")
    found = {"aaaa": table, "bbbb": formula}
    monkeypatch.setattr("leyes_mx.parse.transcriptions", lambda: found)
    return found


def mark(key):
    return f"{IMAGE}{key}{IMAGE_KEY_END}"


def test_key_depends_on_the_bytes_and_the_crop():
    whole = read_picture(b"xx" + png(b"one"), 2)
    assert whole.data == b"one"
    assert whole.key == read_picture(png(b"one"), 0).key != read_picture(png(b"two"), 0).key
    # LISR, decreto DOF 18-11-2015: la misma imagen, recortada, es una tabla para cada año.
    left, right = (read_picture(png(b"one", crop), 0).key for crop in ({3: 0.46}, {2: 0.57}))
    assert len({whole.key, left, right}) == 3
    assert left == whole.key + "-0-0-0-46"


def test_metafile_is_inflated_and_damage_is_not_an_error():
    emf = b"\0" * 16 + b"\0" * 32 + b"\0\xfe" + zlib.compress(b"metafile")
    assert read_picture(picf(record(0xF01A, emf, inst=0x3D4)), 0).data == b"metafile"
    assert read_picture(b"\x01\x02", 0).key is None
    assert read_picture(picf(record(0xF01A, emf[:-4], inst=0x3D4)), 0).key is None


def test_transcribed_picture_is_a_block_between_comments(known):
    md = law(*HEADER, "Artículo 1.- Conforme a la siguiente:", mark("aaaa"), "Sigue.")
    assert "<!-- imagen:aaaa -->\n\n*Transcripción de la imagen" in md
    assert "\n\n| A | B |\n|---|---|\n| 1 | \\$2 |\n\n<!-- /imagen -->\n\nSigue." in md
    assert IMAGE_NOTE not in md


def test_transcription_inside_a_paragraph(known):
    md = law(*HEADER, "Artículo 1.- Uno.", f"MRU {mark('bbbb')}")
    assert "MRU <!-- imagen:bbbb -->= (D + MPI) - DN<!-- /imagen -->" in md


def test_table_inside_a_paragraph_is_an_error(known):
    with pytest.raises(ValueError, match=r"tabla\.md"):
        law(*HEADER, "Artículo 1.- Uno.", f"Ver {mark('aaaa')} aquí")


def test_replaced_picture_gets_the_mark_back(known):
    # Si la Cámara cambia la imagen, la transcripción anterior no puede quedarse.
    md = law(*HEADER, "Artículo 1.- Uno.", mark("cccc"), f"MRU {mark('cccc')}", f"{mark('bbbb')}{mark('cccc')}")
    assert md.count(IMAGE_NOTE) == 2
    assert "MRU [imagen]" in md
    assert md.count("<!-- imagen:bbbb -->") == 1
    assert IMAGE not in md and IMAGE_KEY_END not in md and "[[" not in md


def test_bad_transcription_files():
    with pytest.raises(ValueError, match="front matter"):
        parse_transcription("x.md", "sin encabezado")
    with pytest.raises(ValueError, match="imagen:"):
        parse_transcription("x.md", "---\nley: lisr\n---\ntexto")


# --------------------------------------------------------------------------
# The figures
# --------------------------------------------------------------------------


def rows(text):
    table = [[c.strip() for c in ln.strip("|").split("|")] for ln in text.splitlines() if ln.startswith("|")]
    return [r for r in table if re.match(r"\d", r[0])]


def number(text):
    return Decimal(re.sub(r"[,$%\\ ]", "", text))


def by_name(part):
    return {t.name: t.text for t in transcriptions().values() if part in t.name}


def test_every_file_has_its_fields():
    for t in transcriptions().values():
        source = (images.resources.files("leyes_mx") / "transcripciones" / t.name).read_text("utf-8")
        for field in ("ley:", "lugar:", "cotejo:"):
            assert f"\n{field} " in source, (t.name, field)
        assert all(re.fullmatch(r"[0-9a-f]{16}(-\d+){0,4}", k) for k in t.keys), t.name
        assert "\u2014" not in source, t.name


@pytest.mark.parametrize("name", ["lisr-096-tarifa-mensual.md", "lisr-152-tarifa-anual.md"])
def test_tariff_adds_up(name):
    tariff = rows(by_name("tarifa")[name])
    assert len(tariff) == 11 and tariff[-1][1] == "En adelante"
    for (low, high, fee, rate), (next_low, _, next_fee, _) in pairwise(tariff):
        assert number(next_low) == number(high) + Decimal("0.01")
        expected = number(fee) + (number(high) - number(low)) * number(rate) / 100
        assert abs(expected - number(next_fee)) < Decimal("0.01"), next_low


def test_deduction_tables_are_monotonic():
    tables = by_name("lisr-decreto")
    assert len(tables) == 6
    for name, text in tables.items():
        table = rows(text)
        for r in table:
            values = [number(x) for x in r[1:]]
            assert len(values) == 21 and values == sorted(values, reverse=True), (name, r[0])
        for above, below in pairwise(table):
            assert number(above[0]) > number(below[0]), name
            assert all(number(a) <= number(b) for a, b in zip(above[1:], below[1:], strict=True)), (name, below[0])


def test_deduction_tables_of_the_same_decree_agree():
    for pair in (("inciso-i-2016", "ii-iii-2016"), ("inciso-i-2017", "ii-iii-2017"), ("tipo-de-bien", "inversiones")):
        a, b = ({r[0]: r[1:] for r in rows(next(iter(by_name(p).values())))} for p in pair)
        shared = a.keys() & b.keys()
        assert len(shared) >= 7
        assert all(a[k] == b[k] for k in shared), pair


def test_guaranteed_pension_grows_evenly():
    # LSS 170 y Cuarto transitorio DOF 16-12-2020: dos imágenes, las mismas cantidades.
    both = [
        [
            [number(x) for x in r[2:]]
            for r in (ln.strip("| ").split(" | ") for ln in text.splitlines())
            if "UMA" in r[0] and len(r) == 13
        ]
        for text in by_name("pension-garantizada").values()
    ]
    assert both[0] == both[1] and len(both[0]) == 30
    for band in range(0, 30, 6):
        grid = both[0][band : band + 6]
        by_weeks, by_age = (grid[0][10] - grid[0][0]) / 10, (grid[5][0] - grid[0][0]) / 5
        for age, row in enumerate(grid):
            assert all(abs(v - (grid[0][0] + by_weeks * w + by_age * age)) <= 1 for w, v in enumerate(row))
        assert grid[5][:9] == grid[0][2:]


def test_employer_fee_rises_in_eight_equal_steps():
    table = [ln.strip("| ").split(" | ") for ln in by_name("cuota-patronal").popitem()[1].splitlines() if "%" in ln]
    assert len(table) == 8
    for name, *values in table:
        step = (number(values[-1]) - Decimal("3.150")) / 8
        assert all(
            abs(number(v) - (Decimal("3.150") + step * i)) <= Decimal("0.001") for i, v in enumerate(values, 1)
        ), name


def test_table_in_a_box_goes_after_the_box(known):
    blocks = [Block(text=p) for p in (*HEADER, "Artículo 1.- Uno.")]
    blocks.append(Block(rows=[["ANEXO 23.5.1.A"], [mark("aaaa")]]))
    blocks.append(Block(rows=[["x", mark("bbbb")], ["", mark("aaaa")]]))
    md = parse_law(blocks).markdown_body
    assert "> ANEXO 23.5.1.A\n\n<!-- imagen:aaaa -->" in md
    assert "| x | <!-- imagen:bbbb -->= (D + MPI) - DN<!-- /imagen --> |\n\n<!-- imagen:aaaa -->" in md
    assert md.count("| A | B |") == 2


def test_blank_objects_leave_nothing(known):
    known["dddd"] = Transcription("en-blanco.md", ("dddd",), "")
    md = law(*HEADER, "Artículo 1.- Uno.", mark("dddd"), f"Rúbrica. {mark('dddd')}", f"{mark('dddd')}{mark('bbbb')}")
    assert "imagen:dddd" not in md and "[imagen]" not in md and IMAGE_NOTE not in md
    assert "\n\nRúbrica.\n\n<!-- imagen:bbbb -->" in md


def test_pension_bonds_discount_the_first_table():
    # LISSSTE: a 3.5 % anual por los años que faltan para 55 de edad o 30 de servicio.
    noveno, emision = (
        [r[1:] for r in rows(next(iter(by_name(n).values())))[:]] for n in ("noveno-bonos", "primero-bonos")
    )
    assert len(noveno) == len(emision) == 51
    cells = 0
    for i, (a, b) in enumerate(zip(noveno, emision, strict=True)):
        for j, (x, y) in enumerate(zip(a, b, strict=True)):
            assert bool(x) == bool(y) == (j <= i)
            if x:
                years = max(0, min(55 - (15 + i), 30 - (j + 1)))
                assert abs(float(x) / 1.035**years - float(y)) < 0.0101, (15 + i, j + 1)
                cells += 1
    assert cells == 1095


@pytest.mark.parametrize("body", ["scjn", "tepjf", "tdj", "oaj"])
def test_total_yearly_pay_adds_up(body):
    table = [ln.strip("| ").split(" | ") for ln in by_name(f"pef-2027-{body}-rta").popitem()[1].splitlines()[-40:]]
    pay = [
        (r[0], int(r[1].replace(",", "")) if r[1] != "N/A" else 0)
        for r in table
        if len(r) == 2 and re.search(r"\d|N/A", r[1])
    ]
    by = dict(pay)
    assert (
        by["REMUNERACIÓN TOTAL ANUAL NETA"] + by["Impuesto sobre la renta retenido"]
        == by["REMUNERACIÓN TOTAL ANUAL BRUTA"]
    )
    totals = by["a) Sueldos y salarios:"], by["b) Prestaciones:"], by["c) Pago por riesgo"]
    assert sum(totals) == by["REMUNERACIÓN TOTAL ANUAL BRUTA"]
    parts = [v for k, v in pay if re.match(r"[ivx]+\)", k)]
    assert sum(parts[:3]) == totals[0] and abs(sum(parts[3:]) - totals[1]) <= 1 and len(parts) == 18


def test_same_monthly_pay_same_yearly_pay():
    def pay(name):
        out = {}
        for ln in by_name(name).popitem()[1].splitlines():
            r = [c.strip() for c in ln.strip("|").split("|")]
            if len(r) > 3 and re.fullmatch(r"\d+", r[1]):
                out[r[1], r[2]] = r[3:]
        return out

    discipline, judicial = pay("tdj-anual"), pay("oaj-anual-1") | pay("oaj-anual-2")
    shared = [
        (k, a, b) for k in discipline.keys() & judicial.keys() for a, b in zip(discipline[k], judicial[k], strict=True)
    ]
    # El 32-00 está en dos renglones en Disciplina: se compara lo que ambos traen.
    assert sum(bool(a and b) for _, a, b in shared) > 50
    assert all(a == b for _, a, b in shared if a and b)
