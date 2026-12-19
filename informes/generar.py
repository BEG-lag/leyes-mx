"""Escribe informes/camara-y-dof.md a partir de camara-y-dof.json.

    uv run python informes/generar.py

Cada caso se busca en leyes/: si la Cámara ya corrigió su texto, el informe lo dice.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "informes" / "camara-y-dof.json"
SALIDA = RAIZ / "informes" / "camara-y-dof.md"

SECCIONES = {
    "sentido": ("Cambian lo que dice el artículo", "Una palabra o una frase distinta cambia el texto de la regla."),
    "errata": ("Erratas que no parecen cambiar la regla", "Concordancias, tiempos verbales y palabras parecidas."),
    "corrige": (
        "Un caso al revés",
        "La Cámara se aparta del Diario Oficial, pero la errata parece ser del Diario.",
    ),
}


def limpio(texto: str) -> str:
    return texto.replace("**", "")


def articulo(slug: str, numero: str) -> str:
    """El texto del artículo en leyes/, sin notas de reforma."""
    texto = (RAIZ / "leyes" / f"{slug}.md").read_text("utf-8")
    m = re.search(rf"^#+ Art[ií]culo {numero}\.\s*\n(.*?)(?=^#)", texto, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if not m:
        raise LookupError(f"{slug}: no hay artículo {numero}")
    return m[1]


def sigue_igual(caso: dict) -> bool:
    return limpio(caso["camara"]) in articulo(caso["ley"], caso["articulo"])


def generar() -> str:
    datos = json.loads(DATOS.read_text("utf-8"))
    fuentes, casos = datos["fuentes"], datos["casos"]
    n = {t: sum(c["tipo"] == t for c in casos) for t in SECCIONES}
    partes = [
        "# Donde la Cámara de Diputados no coincide con el Diario Oficial",
        f"leyes-mx copia el texto vigente que publica la Cámara de Diputados. En estos {len(casos)} artículos "
        "ese texto no es igual al que se publicó en el Diario Oficial de la Federación (DOF), y la Cámara no anota "
        "ninguna reforma que lo explique. **Las leyes de este repositorio no se corrigen:** siguen siendo copia "
        "fiel de la Cámara, y la diferencia se dice aquí.",
        f"- **{n['sentido']}** cambian lo que dice el artículo.\n"
        f"- **{n['errata']}** son erratas que no parecen cambiar la regla.\n"
        f"- **{n['corrige']}** va al revés: la errata parece ser del DOF, y la Cámara la salva.",
        "> **Aviso.** Documento no oficial. No constituye opinión legal ni asesoría fiscal, y no dice cuál texto "
        "rige: eso debe validarse con la autoridad competente. Que la Cámara no anote una reforma no prueba que "
        "no exista. Para citar un artículo, consulta el DOF.",
    ]
    for tipo, (titulo, intro) in SECCIONES.items():
        del_tipo = [c for c in casos if c["tipo"] == tipo]
        filas = ["| Artículo | DOF | Cámara de Diputados |", "|:--|:--|:--|"]
        for c in del_tipo:
            ancla = f"{c['ley']}-{c['articulo']}"
            filas.append(f"| [{c['ley'].upper()} {c['articulo']}](#{ancla}) | «{c['dof']}» | «{c['camara']}» |")
        partes += [f"## {titulo}", intro, "\n".join(filas)]
    partes.append("## Los facsímiles")
    for c in casos:
        f = fuentes[c["ley"]]
        ancla = f"{c['ley']}-{c['articulo']}"
        pagina = "páginas" if " y " in c["pagina_pdf"] else "página"
        partes += [
            f'<a id="{ancla}"></a>\n\n### {f["titulo"]}, artículo {c["articulo"]}',
            f"- **DOF:** «{c['dof']}»\n- **Cámara:** «{c['camara']}»" + (f"\n- {c['nota']}" if c["nota"] else ""),
        ]
        if not sigue_igual(c):
            partes.append("**La Cámara ya cambió este texto:** la cita de arriba es la de cuando se hizo el informe.")
        partes += [
            f"![Facsímil del DOF: {f['titulo']}, artículo {c['articulo']}]({c['facsimil']})",
            f"<sub>{f['dof']}, [facsímil que publica la propia Cámara]({f['url']}), {pagina} {c['pagina_pdf']} "
            "del PDF.</sub>",
        ]
    partes += [
        "## Cómo se hizo",
        "1. Se comparó, palabra por palabra, el texto de la Cámara con el que consolida la Suprema Corte, tal como "
        "lo publica [Radar Normativo](https://radar-normativo.com.mx) (CC0). Las diferencias señalan dónde mirar; "
        "no deciden nada.\n"
        "2. Cada caso se leyó en la imagen del DOF original, la que está abajo de cada artículo.\n"
        "3. Se descartaron los artículos con alguna reforma o fe de erratas anotada por la Cámara.\n"
        "4. Se buscaron las fes de erratas de cada publicación:\n"
        + "\n".join(f"   - **{f['titulo']}:** {f['erratas']}" for f in fuentes.values()),
        "## Qué no dice este informe",
        "- **No es la lista completa.** El cotejo automático encontró muchos más artículos con alguna palabra "
        "distinta. Aquí sólo están los que ya se vieron en la imagen.\n"
        "- **No se revisaron uno por uno todos los decretos posteriores.** Se parte de las notas de reforma de la "
        "Cámara.\n"
        "- La lectura la hizo Claude, un modelo de IA, sobre los facsímiles. ¿Ves un error? Abre un "
        "[issue](https://github.com/BEG-lag/leyes-mx/issues) con la página del DOF.",
        "Los datos están en [`camara-y-dof.json`](camara-y-dof.json).",
    ]
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    SALIDA.write_text(generar(), encoding="utf-8")
    print(f"{SALIDA.name}: actualizado")
