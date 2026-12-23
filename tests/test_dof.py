"""Laws that are in the DOF and not yet in LeyesBiblio."""

from datetime import date
from pathlib import Path

import pytest
import yaml

from leyes_mx.catalog import CatalogEntry, compare_with_index, load_catalog, resolve
from leyes_mx.dof import DofLaw, amended_articles, paragraphs, parse_dof, render_dof
from leyes_mx.render import SourceInfo, read_front_matter

ROOT = Path(__file__).resolve().parents[1]
PARAGRAPHS = [
    "DECRETO",
    "SE REFORMA LA LEY DE SALUD Y SE EXPIDE LA LEY DE PRUEBA",
    "Artículo Primero.- Se reforman los artículos 3o., 10, 77 bis 35 y se adiciona el 77 bis 35 K, "
    "de la Ley de Salud, para quedar como sigue:",
    "Artículo 3o. En los términos de esta Ley:",
    "Artículo 10.- ...",
    "Artículo 77 bis 35.- Texto.",
    "Artículo 77 Bis 35 K.- Texto.",
    "Artículo Segundo.- Se expide la Ley de Prueba, para quedar como sigue:",
    "LEY DE PRUEBA",
    "CAPÍTULO I",
    "Disposiciones generales",
    "Artículo 1. Esta Ley es de orden público.",
    "Artículo 2. Son autoridades:",
    "I. La Secretaría.",
    "Transitorios",
    "Primero. El presente Decreto entrará en vigor a los 60 días.",
]
HTML = "<html><body><div>" + "".join(f"<div><span>{p}</span></div>" for p in PARAGRAPHS) + "</div></body></html>"
LAW = DofLaw(
    note=1, title="Ley de Prueba", published=date(2026, 12, 22), in_force=date(2027, 2, 20), in_force_note="60 días."
)


def test_only_the_new_law_and_the_transitorios():
    parsed = parse_dof(HTML, LAW)
    assert parsed.article_count == 2
    text = render_dof(
        parsed, LAW, slug="lp", abbreviation="LP", source=SourceInfo("https://x", "0", date(2026, 12, 23))
    )
    fm = read_front_matter(text)
    assert (fm["published_dof"], fm["last_reform_dof"]) == (date(2026, 12, 22), None)
    assert (fm["in_force"], fm["in_force_note"]) == (date(2027, 2, 20), "60 días.")
    assert fm["publisher"] == "Diario Oficial de la Federación"
    assert "Artículo Primero.- ……" in text
    assert "77 bis" not in text
    assert "El presente Decreto entrará en vigor" in text


def test_articles_that_the_decree_changes():
    assert amended_articles(paragraphs(HTML), "Ley de Salud") == ["3", "10", "77 bis 35", "77 bis 35 K"]
    with pytest.raises(ValueError, match="does not reform"):
        amended_articles(paragraphs(HTML), "Ley de Prueba")


def test_a_note_with_tables_is_not_read():
    with pytest.raises(ValueError, match="tables"):
        paragraphs("<div>a</div><table><tr><td>b</td></tr></table>")


def test_the_update_of_leyesbiblio_leaves_these_laws_alone():
    entry = CatalogEntry(key="lp", slug="lp", group="g", dof={"note": 1})
    assert resolve([entry], []) == []
    assert compare_with_index([entry], []) == ([], [])


def test_pending_decrees_name_laws_of_the_catalog():
    slugs = {e.slug for e in load_catalog(ROOT / "catalog.yml")[1]}
    for decree in yaml.safe_load((ROOT / "data" / "pendientes.yml").read_text(encoding="utf-8")) or []:
        assert decree["published"] <= decree["in_force"]
        assert set(decree["laws"]) <= slugs
        assert all(decree["laws"].values())
