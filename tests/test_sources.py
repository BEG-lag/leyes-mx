from datetime import date

from leyes_mx.sources import (
    decode_html,
    parse_date,
    parse_index,
    parse_reform_page,
    parse_regulations,
    titles_from_text,
)

INDEX_ROW = """
<table><tr>
 <td><p><font>124</font></td>
 <td><p><b><a href="ref/lse.htm"><font>LEY del Sector Eléctrico</font></a></b></p>
     <p><font>DOF 18/03/2025</font></p></td>
 <td><p><font>Sin reforma</font></td>
 <td><a href="pdf/LSE.pdf">pdf</a> <a href="doc/LSE.doc">doc</a> <a href="pdf_mov/x.pdf">m</a></td>
</tr><tr>
 <td><p><font>173</font></td>
 <td><p><b><a href="ref/lft.htm"><font>LEY Federal del Trabajo</font></a></b></p>
     <p><font>DOF 01/04/1970</font></p></td>
 <td><p><font>DOF 14/05/2026</font></td>
 <td><a href="pdf/LFT.pdf">pdf</a> <a href="doc/LFT.doc">doc</a></td>
</tr></table>
"""

REF_PAGE = """
<p>Publicación Original: | DOF 01-04-1970 | <a href="lft/LFT_orig_01abr70_ima.pdf">Imagen</a> |
Fe de erratas | DOF 30-04-1970 | Imagen |</p>
<p>Decretos de Reforma:</p>
<table>
<tr><td><span>54</span></td><td>
  <p><b>DECRETO</b> por el que se reforman diversas disposiciones de la Ley Federal del Trabajo.</p>
  <p>| <a href="lft/LFT_ref54_14may26.pdf">DOF 14-05-2026</a> | <a href="lft/LFT_ref54_14may26.doc">Word</a> |</p>
</td></tr>
<tr><td><span>22</span></td><td>
  <p><b>DECRETO </b>por el que se modifica la Ley Federal del Trabajo.</p>
  <p>| DOF 21-01-1988 | <a href="lft/LFT_ref22_21ene88_ima.pdf">Imagen</a> |</p>
</td></tr>
</table>
"""

CONSTITUTION_ROW = """
<table><tr>
 <td><p><font>285</font></td>
 <td><p><font><b>DECRETO</b> por el que se reforman los artículos 82, 116 y 122.</font></p></td>
 <td><p><font>07/10/2026</font></td>
 <td><a href="dof/CPEUM_ref_285_07oct26.pdf">PDF</a><a href="dof/CPEUM_ref_285_07oct26.doc">Word</a></td>
</tr></table>
"""


def test_parse_date_formats():
    assert parse_date("DOF 14/05/2026") == date(2026, 5, 14)
    assert parse_date("DOF 14-05-2026") == date(2026, 5, 14)
    assert parse_date("Sin reforma") is None


def test_index_rows():
    entries = parse_index(INDEX_ROW, "https://www.diputados.gob.mx/LeyesBiblio/index.htm")
    lse, lft = entries
    assert lse.abbr == "LSE" and lse.last_reform is None and lse.published == date(2025, 3, 18)
    assert lft.number == 173 and lft.name == "LEY Federal del Trabajo"
    assert lft.last_reform == date(2026, 5, 14)
    assert lft.doc_url == "https://www.diputados.gob.mx/LeyesBiblio/doc/LFT.doc"
    assert lft.ref_url == "https://www.diputados.gob.mx/LeyesBiblio/ref/lft.htm"


def test_index_keeps_the_budget_of_the_year():
    # From November to December the page has two: next year's, and this year's with "061A".
    row = """<tr><td>{n}</td><td><a href="ref/lif_{y}.htm">LEY de Ingresos {y}</a> DOF {p} {note}</td>
    <td>{last}</td><td><a href="doc/LIF_{y}.doc">doc</a></td></tr>"""
    page = "<table>" + row.format(n="061", y=2027, p="13/11/2026", note="", last="Sin reforma")
    page += row.format(n="061A", y=2026, p="07/11/2025", note="Ley abrogada el 01/01/2027", last="DOF 13/11/2026")
    page += row.format(n="A", y=1999, p="01/01/1999", note="Ley Abrogada", last="DOF 22/05/2026") + "</table>"
    now, old = parse_index(page)
    assert (now.abbr, old.abbr) == ("LIF_2027", "LIF_2026")
    # The date of the last column is the decree that abrogates it, not a reform.
    assert old.last_reform is None and old.abrogated == date(2027, 1, 1) and now.abrogated is None


def test_reform_page_with_both_layouts():
    history = parse_reform_page(REF_PAGE, "https://www.diputados.gob.mx/LeyesBiblio/ref/lft.htm")
    assert history.original_date == date(1970, 4, 1)
    assert [d.number for d in history.decrees] == [22, 54]
    new = history.decrees[1]
    assert new.dof_date == date(2026, 5, 14)
    assert new.title.startswith("DECRETO por el que se reforman")
    assert new.doc_url.endswith("/ref/lft/LFT_ref54_14may26.doc")
    old = history.decrees[0]
    assert old.dof_date == date(1988, 1, 21)
    assert old.pdf_url.endswith("LFT_ref22_21ene88_ima.pdf") and old.doc_url is None


def test_constitution_chronological_layout():
    history = parse_reform_page(CONSTITUTION_ROW, "https://www.diputados.gob.mx/LeyesBiblio/ref/cpeum_crono.htm")
    (d,) = history.decrees
    assert d.number == 285 and d.dof_date == date(2026, 10, 7)
    assert d.pdf_url.endswith("/ref/dof/CPEUM_ref_285_07oct26.pdf")


def test_decrees_between():
    history = parse_reform_page(REF_PAGE, "https://x/ref/lft.htm")
    assert [d.number for d in history.decrees_between(date(1990, 1, 1), date(2026, 5, 14))] == [54]
    assert [d.number for d in history.decrees_between(None, date(2000, 1, 1))] == [22]


def test_decode_html_falls_back_to_cp1252():
    assert decode_html("Reforma Eléctrica".encode("cp1252")) == "Reforma Eléctrica"


def test_reform_page_with_a_stray_span_between_cells():
    # LISF, LFGR, LANSI...: un <span> suelto entre celdas escondía las filas siguientes.
    page = """<table><tr><td><p>02</td> <span bgcolor="#FFFFFF"> <td><p>DECRETO dos.</p>
    <p>| <a href="l/L_ref02_12abr19.pdf">DOF 12-04-2019</a> |</p></td></tr>
    <tr><td><p>01</td><td><p>DECRETO uno.</p><p>| <a href="l/L_ref01_09jun09.pdf">DOF 09-06-2009</a> |</p></td></tr></table>"""
    history = parse_reform_page(page, "https://www.diputados.gob.mx/LeyesBiblio/ref/l.htm")
    assert [(d.number, d.dof_date) for d in history.decrees] == [(1, date(2009, 6, 9)), (2, date(2019, 4, 12))]


def test_reform_date_from_the_file_name_when_the_page_has_a_typo():
    # LFPC 26 y LCF 36 en LeyesBiblio.
    row = '<tr><td>{n}</td><td><p>DECRETO.</p><p>| <a href="l/L_ref{n}_{f}.pdf">{d}</a> |</p></td></tr>'
    page = "<table>" + row.format(n=26, f="04jun14", d="DOF 04-06-214") + row.format(n=36, f="27abr16", d="27-04-2016")
    page += row.format(n=2, f="21ene88_ima", d="Imagen") + "</table>"
    history = parse_reform_page(page, "https://www.diputados.gob.mx/LeyesBiblio/ref/l.htm")
    assert [d.dof_date for d in history.decrees] == [date(1988, 1, 21), date(2014, 6, 4), date(2016, 4, 27)]


REGULATIONS = """<table>
<tr><td>01</td><td>REGLAMENTO de la Ley Aduanera Original DOF <a href="regley/Reg_LAdua_orig_20abr15.doc">20/04/2015</a>
Cantidades DOF <a href="regley/Reg_LAdua_cant01_22dic17.doc">22/12/2017</a>
Reforma DOF <a href="regley/Reg_LAdua_ref01_23feb26.doc">23/02/2026</a></td><td>20/04/2015</td>
<td><a href="regley/Reg_LAdua.pdf">PDF</a> <a href="regley/Reg_LAdua.doc">WORD</a></td></tr>
<tr><td>nos</td><td>REGLAMENTO de la Ley del Impuesto sobre la Renta (Antes "Otro") Original DOF 08/10/2015
Reforma DOF 06/05/2016</td><td>08/10/2015</td><td><a href="regley/Reg_LISR_060516.doc">WORD</a></td></tr>
<tr><td>A</td><td>REGLAMENTO de la Ley de Hidrocarburos Reglamento Abrogado</td><td>03/10/2025</td>
<td><a href="regley/Reg_LHidro.doc">WORD</a></td></tr></table>"""


def test_regulations_come_with_their_reforms_and_without_the_abrogated():
    ladua, lisr = parse_regulations(REGULATIONS)
    assert (ladua.abbr, ladua.name) == ("REG_LADUA", "REGLAMENTO de la Ley Aduanera")
    assert ladua.doc_url.endswith("regley/Reg_LAdua.doc") and ladua.pdf_url.endswith("regley/Reg_LAdua.pdf")
    assert (str(ladua.published), str(ladua.last_reform)) == ("2015-04-20", "2026-02-23")
    assert [(str(d.dof_date), d.title) for d in ladua.reforms.decrees] == [
        ("2017-12-22", "Actualización de cantidades"),
        ("2026-02-23", "Decreto de reforma"),
    ]
    assert ladua.reforms.decrees[1].doc_url.endswith("Reg_LAdua_ref01_23feb26.doc")
    assert (lisr.key, lisr.name) == ("Reg_LISR", "REGLAMENTO de la Ley del Impuesto sobre la Renta")
    titles_from_text(
        ladua.reforms,
        "### DECRETO por el que se reforma.\n\n*Publicado en el Diario Oficial de la Federación el 23 de febrero de 2026*\n",
    )
    assert ladua.reforms.decrees[1].title == "DECRETO por el que se reforma."


def test_regulation_with_a_loose_s_and_two_decrees_of_one_day():
    # "Reforma s DOF" (RLFPRH, RLISSFAM, RLGCFD) hid all their reforms.
    page = REGULATIONS.replace("Reforma DOF 06/05/2016", "Reforma s DOF 17/04/2014 , 17/04/2014 , 08/08/2025")
    lisr = parse_regulations(page)[1]
    assert [str(d.dof_date) for d in lisr.reforms.decrees] == ["2014-04-17", "2014-04-17", "2025-08-08"]
    assert lisr.last_reform == date(2025, 8, 8)
    published = "\n\n*Publicado en el Diario Oficial de la Federación el 17 de abril de 2014*\n\n"
    titles_from_text(lisr.reforms, f"### DECRETO uno.{published}### DECRETO dos.{published}")
    assert [d.title for d in lisr.reforms.decrees[:2]] == ["DECRETO uno.", "DECRETO dos."]


def test_updates_of_amounts_are_not_reforms():
    ladua, _ = parse_regulations(REGULATIONS)
    assert [d.kind for d in ladua.reforms.decrees] == ["cantidades", None]
    assert ladua.reforms.reform_days() == [date(2026, 2, 23)]
    assert "kind" in ladua.reforms.to_json()["decrees"][0] and "kind" not in ladua.reforms.to_json()["decrees"][1]
