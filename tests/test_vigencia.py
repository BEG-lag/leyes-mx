"""What the text says about its own validity."""

from datetime import date

import pytest

from leyes_mx.doc import Block
from leyes_mx.parse import parse_law
from leyes_mx.vigencia import entries_into_force, in_force, law_status

DECREE = """### DECRETO por el que se reforma la Ley.

*Publicado en el Diario Oficial de la Federación el {published}*

**Primero.** El presente Decreto entrará en vigor {entry}.
"""


def test_a_law_the_court_invalidated():
    s = law_status(
        "# LEY DE SEGURIDAD INTERIOR\n\nDeclaración de invalidez total de esta Ley por Sentencia de la SCJN,\n\n"
        "notificada al Congreso de la Unión para efectos jurídicos 15-11-2018 y publicada DOF 30-05-2019\n\n## CAPÍTULO I"
    )
    assert (s.kind, s.since) == ("invalidada", date(2018, 11, 15))
    assert s.note.endswith("publicada DOF 30-05-2019")
    s = law_status(
        "Declaratoria de invalidez del Decreto DOF 02-03-2023 que expidió esta Ley, por Sentencia de la SCJN "
        "publicada en el Diario Oficial de la Federación el 24 de noviembre de 2023\n"
    )
    assert (s.kind, s.since) == ("invalidada", date(2023, 11, 24))


@pytest.mark.parametrize(
    "header",
    [
        "Declaratoria de invalidez de artículos por Sentencia de la SCJN DOF 26-12-2025",
        "Última reforma publicada DOF 20-10-2023",
        "Ley Abrogada DOF 02-03-2023\n\nTexto “Que Recupera Vigencia”",
        "> Nota de vigencia: La cuota del artículo 2o. de esta Ley entrará en vigor el 1 de enero de 2030.",
    ],
)
def test_nothing_is_said_of_the_whole_law(header):
    assert law_status(header) is None


@pytest.mark.parametrize(
    "header",
    [
        "Código Abrogado, en un plazo que no exceda del 1o. de abril de 2027, por Decreto DOF 07-06-2023",
        "> Nota con relación a la vigencia de este Estatuto:",
        "> Nota sobre la entrada en vigor y aplicación gradual de este Código: De conformidad con...",
    ],
)
def test_notes_about_the_whole_law(header):
    assert law_status(header).kind == "nota"


def test_only_a_fixed_date_defers_the_text():
    text = DECREE.format(published="13 de noviembre de 2026", entry="el 1 de enero de 2027")
    assert entries_into_force(text) == {date(2026, 11, 13): date(2027, 1, 1)}
    version = in_force(text, "Ley", date(2024, 4, 1), date(2026, 11, 13))
    assert version.since == date(2027, 1, 1) and not version.deferred
    for entry in (
        "al día siguiente de su publicación",
        "a los ciento ochenta días naturales siguientes a su publicación",
    ):
        text = DECREE.format(published="18 de diciembre de 2026", entry=entry)
        assert in_force(text, "Ley", date(2026, 5, 14), date(2026, 12, 18)) is None


def test_a_version_with_only_some_of_its_decrees_deferred():
    text = DECREE.format(published="31 de julio de 2021", entry="al día siguiente")
    text += DECREE.format(published="12 de noviembre de 2021", entry="el 1 de enero de 2022")
    version = in_force(text, "Ley", date(2020, 12, 8), date(2021, 11, 12))
    assert version.since is None and version.deferred == {date(2021, 11, 12): date(2022, 1, 1)}


def test_the_budget_of_a_year():
    law = in_force(
        "TEXTO VIGENTE a partir del 01/01/2027\n", "Ley de Ingresos para el Ejercicio Fiscal de 2027", None, None
    )
    assert (law.since, law.until) == (date(2027, 1, 1), date(2027, 12, 31))


def test_the_header_of_a_law_that_recovers_its_validity():
    # LGSMIME: the reading stopped at the first date and the text was dated 02-03-2023.
    lines = [
        "LEY GENERAL DE PRUEBA",
        "Nueva Ley publicada en el Diario Oficial de la Federación el 22 de noviembre de 1996",
        "Ley Abrogada DOF 02-03-2023",
        "Texto “Que Recupera Vigencia”",
        "Declaratoria de invalidez del Decreto DOF 02-03-2023 que abrogó esta Ley, por Sentencia de la SCJN "
        "publicada en el Diario Oficial de la Federación el 24 de noviembre de 2023",
        "TEXTO VIGENTE",
        "Última reforma publicada DOF 14-11-2025",
        "Artículo 1. Uno.",
    ]
    law = parse_law([Block(text=x) for x in lines])
    assert law.last_reform == law.last_decree == date(2025, 11, 14)
    # LGPP: the ruling is later than the reform it invalidates.
    ruling = parse_law(
        [Block(text=x) for x in (*lines[:2], "Última reforma publicada DOF 02-03-2023", lines[4], lines[7])]
    )
    assert (ruling.last_reform, ruling.last_decree) == (date(2023, 11, 24), date(2023, 3, 2))
