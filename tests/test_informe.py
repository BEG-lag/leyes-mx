"""El informe de diferencias entre la Cámara y el DOF dice lo mismo que sus datos y que leyes/."""

import importlib.util
import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("generar", RAIZ / "informes" / "generar.py")
generar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generar)
DATOS = json.loads(generar.DATOS.read_text("utf-8"))


def test_informe_al_dia():
    assert generar.SALIDA.read_text("utf-8") == generar.generar(), (
        "Cambió un dato o la Cámara corrigió un artículo: corre `uv run python informes/generar.py`"
    )


@pytest.mark.parametrize("caso", DATOS["casos"], ids=lambda c: f"{c['ley']}-{c['articulo']}")
def test_cada_caso_tiene_prueba(caso):
    assert (RAIZ / "informes" / caso["facsimil"]).is_file()
    assert caso["tipo"] in generar.SECCIONES and caso["ley"] in DATOS["fuentes"]
    assert generar.limpio(caso["dof"]) != generar.limpio(caso["camara"])
    # El texto del DOF no puede estar ya en leyes/: entonces no habría diferencia.
    texto = generar.articulo(caso["ley"], caso["articulo"])
    assert not generar.sigue_igual(caso) or generar.limpio(caso["dof"]) not in texto
    assert "DOF" not in texto, "la Cámara anota una reforma: el caso ya no cabe en este informe"


def test_no_sobran_facsimiles():
    usados = {Path(c["facsimil"]).name for c in DATOS["casos"]}
    assert {p.name for p in (RAIZ / "informes" / "facsimiles").iterdir()} == usados
