<p align="center">
  <a href="https://pivotek.mx"><img src="assets/pivotek-logo.svg" alt="PIVOTEK" width="200"></a>
</p>

<p align="center">
  <img src="assets/banner.svg" alt="leyes-mx: el derecho federal mexicano como código. Cada reforma, un commit." width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

<p align="center">
  <a href="https://github.com/BEG-lag/leyes-mx/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/BEG-lag/leyes-mx/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/BEG-lag/leyes-mx/actions/workflows/update.yml"><img alt="Actualización diaria" src="https://github.com/BEG-lag/leyes-mx/actions/workflows/update.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Código: MIT" src="https://img.shields.io/badge/c%C3%B3digo-MIT-cfff45?labelColor=0a0c10"></a>
  <a href="DATA-LICENSE.md"><img alt="Datos: dominio público" src="https://img.shields.io/badge/datos-dominio%20p%C3%BAblico-7fd8ff?labelColor=0a0c10"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-ffb648?labelColor=0a0c10">
</p>

<!-- demo:start -->
<p align="center">
  <img src="assets/demo.gif" alt="Animación hecha con este repo: git log --reverse de leyes/cpeum.md recorre las 44 versiones de la Constitución de 2006 a 2026 y luego git show 8f63595 muestra la reforma DOF 03-03-2026 al artículo 123, apartado A, fracción IV: la jornada de cuarenta horas." width="100%">
</p>
<p align="center"><sub>Historia real de este repo, sin maquetas. <a href="assets/demo.mp4">Versión MP4</a>.</sub></p>
<!-- demo:end -->

# leyes-mx

**El derecho federal mexicano, como código.** Cada ley federal es un archivo
Markdown limpio dentro de git, y cada reforma publicada en el *Diario Oficial de
la Federación* (DOF) es un commit fechado el día de su publicación. Así,
`git log` te dice cómo fue cambiando una ley, `git diff` te muestra exactamente
qué hizo una reforma y `git blame` te dice qué reforma redactó cada párrafo.

<!-- leyes:stats:start -->
**322 leyes** · **43,803 artículos** · **3,162 decretos de reforma** catalogados · **1,795 versiones** en git, de 245 leyes con historia · **138 reglamentos** con 17,633 artículos · datos al DOF 22-12-2026
<!-- leyes:stats:end -->

**¿Quieres usarla sin abrir git?** Con estos datos funcionan dos herramientas, también abiertas:

| Si quieres | Usa |
|---|---|
| Revisar las citas de un escrito y recibirlo con comentarios de Word | [verifica-citas](https://beg-lag.github.io/verifica-citas/), en tu navegador y sin subir el texto |
| Que Claude u otro agente conteste qué decía un artículo en cierta fecha | [mcp-leyes](https://github.com/BEG-lag/mcp-leyes) |

- **Para abogados:** ve exactamente qué cambió una reforma, liga a un artículo en
  particular y lee una ley como estaba en cualquier fecha desde su primera
  versión archivada.
- **Para desarrolladores:** un corpus limpio y versionado del derecho federal
  mexicano, con encabezados, metadatos y datos de reformas, listo para búsqueda,
  RAG o análisis.

> [!IMPORTANT]
> No oficial. Sólo el Diario Oficial de la Federación tiene validez oficial. No es asesoría legal.

## Míralo

<!-- see-it:start -->
La Constitución, reforma por reforma (44 versiones en git):

```console
$ git log --author='Diario Oficial' --date=short --format='%ad  %h  %s' -- leyes/cpeum.md
2026-10-07  6cd26a9  CPEUM: reforma DOF 07-10-2026
2026-06-02  3e9003b  CPEUM: reformas DOF 10-04-2026 a 02-06-2026
2026-03-03  8f63595  CPEUM: reforma DOF 03-03-2026
2025-10-15  edd95aa  CPEUM: reformas DOF 09-10-2025 a 15-10-2025
2025-04-15  93d32c6  CPEUM: reforma DOF 15-04-2025
2025-04-01  b18e57f  CPEUM: reformas DOF 17-03-2025 a 01-04-2025
2025-01-17  b237612  CPEUM: reformas DOF 20-12-2024 a 17-01-2025
2024-12-02  b5be146  CPEUM: 3 decretos de reforma, DOF 02-12-2024
...
```

Qué cambió la reforma del 3 de marzo de 2026 a la fracción IV del apartado A del artículo 123 (`git show 8f63595`):

```diff
-IV. Por cada seis días de trabajo deberá disfrutar el operario de un día de descanso, cuando menos.
+IV. La jornada laboral será de cuarenta horas semanales en los términos que establezca la Ley.
+
+Por cada seis días de trabajo las personas trabajadoras deberán disfrutar por lo menos de un día de descanso con goce de salario íntegro.
+
+*Fracción reformada DOF 03-03-2026*
```

Y qué reforma redactó esa línea:

```console
$ git blame --date=short -L '/^IV. La jornada laboral/,+1' leyes/cpeum.md
8f635957 (Diario Oficial (leyes-mx) 2026-03-03) IV. La jornada laboral será de cuarenta horas semanales en los términos que establezca la Ley.
```
<!-- see-it:end -->

## Inicio rápido

```bash
git clone https://github.com/BEG-lag/leyes-mx && cd leyes-mx
```

**Consulta.** Cada ley es un archivo en [`leyes/`](leyes/). Cada artículo es
un encabezado, así que tiene liga propia, por ejemplo
[`leyes/cpeum.md#artículo-27`](leyes/cpeum.md#artículo-27). Junto a cada ley,
`leyes/<slug>.reformas.md` enlista todos sus decretos de reforma con fecha del
DOF y liga al decreto.

**Lee la historia de una ley.** Un commit por versión, fechado con la
publicación en el DOF de la reforma que refleja:

```bash
git log --author='Diario Oficial' --date=short --format='%ad  %s' -- leyes/lft.md
```

**Compara dos versiones.** Por fecha, palabra por palabra, con la CLI incluida
o con git a secas:

```bash
uv run leyes diff lft 2019-01-01 2026-06-30 --word      # qué cambió entre ambas fechas
uv run leyes diff cpeum 2024-01-01 --stat               # resumen hasta hoy
git diff "$(git rev-list -1 --before=2019-01-01 HEAD -- leyes/lft.md)" HEAD -- leyes/lft.md
```

**Lee la ley como estaba en una fecha.**

```bash
git show "$(git rev-list -1 --before=2012-01-01 HEAD -- leyes/cpeum.md)":leyes/cpeum.md | less
```

**Averigua qué reforma redactó un párrafo.**

```bash
git blame --date=short leyes/cpeum.md | grep -m1 'jornada'
```

**Corre el pipeline.** Python 3.12+ y [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run leyes build lft lse          # descarga de LeyesBiblio y conversión (3 s entre peticiones)
uv run leyes validate --strict      # metadatos y numeración de artículos de cada ley
uv run leyes update --full --commit # lo que corre el flujo programado
uv run leyes history import cpeum   # reconstruye la historia de una ley con versiones archivadas
uv run leyes dof                    # leyes nuevas que sólo están en el DOF, mientras la Cámara las publica
uv run leyes site                   # regenera CHANGES.md, docs/ y las tablas de abajo
uv run pytest
```

## Cómo funciona

```mermaid
flowchart LR
    I["LeyesBiblio index.htm<br/>(Cámara de Diputados)"] -->|"fechas de última reforma"| U{"¿cambió?"}
    U -->|sí| D[".doc consolidado<br/>(Word 97 binario)"]
    W["Internet Archive<br/>copias de los mismos .doc"] -->|"versiones anteriores"| D
    D --> P["doc.py<br/>tabla de piezas, campos, tablas"]
    P --> S["parse.py<br/>Libro, Título, Capítulo, Sección,<br/>Artículo, transitorios, notas"]
    S --> M["leyes/slug.md<br/>Markdown + metadatos YAML"]
    R["ref/slug.htm<br/>decretos de reforma"] --> T["leyes/slug.reformas.md<br/>data/reformas/slug.json"]
    M --> G[("git<br/>un commit por reforma<br/>autor bot, fecha del DOF")]
    T --> G
    G --> O["git log · git diff · git blame<br/>CHANGES.md · docs/"]
```

1. **Fuentes.** La Cámara de Diputados publica el texto consolidado de cada ley
   federal vigente en [LeyesBiblio](https://www.diputados.gob.mx/LeyesBiblio/index.htm),
   en PDF y en Word `.doc`, más una página por ley con todos sus decretos de
   reforma. El pipeline usa el `.doc`: los párrafos y las tablas salen tal como
   se capturaron, sin los cortes de línea ni los encabezados de página que deja
   la extracción de un PDF.
2. **Word 97 leído directamente.** [`doc.py`](src/leyes_mx/doc.py) lee el
   formato binario por sí mismo (contenedor OLE, File Information Block, tabla
   de piezas, propiedades de párrafo), descarta los códigos de campo y conserva
   las tablas como filas y celdas. Sin LibreOffice ni servicios externos: el
   `.doc` de 1.9 MB de la Constitución se lee y estructura en menos de 0.2 s en
   una laptop.
3. **Estructura.** [`parse.py`](src/leyes_mx/parse.py) reconoce las divisiones
   que usa cada ley y asigna los niveles de encabezado en consecuencia;
   convierte cada artículo (`1o.`, `3o. Bis`, `15-A`, `353-Ñ`, `228 a`,
   `199 Sextus`...) en encabezado; conserva en cursivas las notas editoriales de
   la Cámara (`Párrafo reformado DOF ...`); y conserva los transitorios del texto
   original y de cada decreto de reforma.
4. **Validación.** Los artículos derogados permanecen en el texto
   (`Se deroga.`), así que el articulado debe ir de 1 a N sin huecos ni
   repeticiones. `leyes validate --strict` lo revisa para cada ley, en CI.
5. **Commits.** Cada versión de una ley la registra el bot (ver abajo), con la fecha de
   publicación en el DOF. Un flujo programado revisa las fuentes todos los días y registra
   las reformas nuevas de la misma forma. Una ley nueva se avisa en ese flujo, pero se
   agrega a mano en `catalog.yml`. Cuando se corrige la conversión, el commit es de una
   persona y no cuenta como versión.

## Leyes incluidas

<!-- leyes:table:start -->
**Constitución**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Constitución Política de los Estados Unidos Mexicanos](leyes/cpeum.md) | CPEUM | 05-02-1917 | 07-10-2026 | 136 | [285](leyes/cpeum.reformas.md) | 44 |

**Energía (reforma de 2025)**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley del Sector Eléctrico](leyes/lse.md) | LSE | 18-03-2025 | sin reforma | 188 | [0](leyes/lse.reformas.md) | 1 |
| [Ley del Sector Hidrocarburos](leyes/lsh.md) | LSH | 18-03-2025 | sin reforma | 166 | [0](leyes/lsh.reformas.md) | 1 |
| [Ley de la Empresa Pública del Estado, Comisión Federal de Electricidad](leyes/lepecfe.md) | LEPECFE | 18-03-2025 | sin reforma | 131 | [0](leyes/lepecfe.reformas.md) | 1 |
| [Ley de la Empresa Pública del Estado, Petróleos Mexicanos](leyes/lepepm.md) | LEPEPM | 18-03-2025 | sin reforma | 126 | [0](leyes/lepepm.reformas.md) | 1 |
| [Ley de la Comisión Nacional de Energía](leyes/lcne.md) | LCNE | 18-03-2025 | sin reforma (act. 26-12-2025) | 28 | [0](leyes/lcne.reformas.md) | 1 |
| [Ley de Planeación y Transición Energética](leyes/lpte.md) | LPTE | 18-03-2025 | sin reforma | 100 | [0](leyes/lpte.reformas.md) | 1 |
| [Ley de Biocombustibles](leyes/lbio.md) | LBio | 18-03-2025 | sin reforma | 46 | [0](leyes/lbio.reformas.md) | 1 |
| [Ley de Geotermia](leyes/lgeo.md) | LGeo | 18-03-2025 | sin reforma | 66 | [0](leyes/lgeo.reformas.md) | 1 |
| [Ley de Ingresos sobre Hidrocarburos](leyes/lih.md) | LIH | 11-08-2014 | 18-03-2025 (act. 28-12-2025) | 64 | [3](leyes/lih.reformas.md) | 10 |
| [Ley de la Agencia Nacional de Seguridad Industrial y de Protección al Medio Ambiente del Sector Hidrocarburos](leyes/lansi.md) | LANSI | 11-08-2014 | 11-05-2022 | 38 | [2](leyes/lansi.reformas.md) | 3 |
| [Ley del Fondo Mexicano del Petróleo para la Estabilización y el Desarrollo](leyes/lfmped.md) | LFMPED | 11-08-2014 | 18-03-2025 | 25 | [3](leyes/lfmped.reformas.md) | 4 |
| [Ley Federal para Prevenir y Sancionar los Delitos Cometidos en Materia de Hidrocarburos](leyes/lfpsdmh.md) | LFPSDMH | 12-01-2016 | 12-11-2021 | 24 | [4](leyes/lfpsdmh.reformas.md) | 4 |

**Minería, agua, tierra y ambiente**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Minería](leyes/lmin.md) | LMin | 26-06-1992 | 08-05-2023 | 79 | [6](leyes/lmin.reformas.md) | 4 |
| [Ley de Aguas Nacionales](leyes/lan.md) | LAN | 01-12-1992 | 11-12-2025 | 215 | [11](leyes/lan.reformas.md) | 11 |
| [Ley General de Aguas](leyes/lgag.md) | LGAg | 11-12-2025 | sin reforma | 45 | [0](leyes/lgag.reformas.md) | 1 |
| [Ley General del Equilibrio Ecológico y la Protección al Ambiente](leyes/lgeepa.md) | LGEEPA | 28-01-1988 | 19-01-2026 | 270 | [52](leyes/lgeepa.reformas.md) | 21 |
| [Ley Agraria](leyes/lagra.md) | LAgra | 26-02-1992 | 14-11-2025 | 201 | [19](leyes/lagra.reformas.md) | 10 |
| [Ley de Responsabilidad Civil por Daños Nucleares](leyes/lrcdn.md) | LRCDN | 31-12-1974 | 14-11-2025 | 31 | [1](leyes/lrcdn.reformas.md) | 2 |
| [Ley de Vertimientos en las Zonas Marinas Mexicanas](leyes/lvzmm.md) | LVZMM | 17-01-2014 | 14-11-2025 | 68 | [2](leyes/lvzmm.reformas.md) | 3 |
| [Ley Federal de Responsabilidad Ambiental](leyes/lfra.md) | LFRA | 07-06-2013 | 14-11-2025 | 56 | [2](leyes/lfra.reformas.md) | 3 |
| [Ley Federal del Mar](leyes/lfm.md) | LFM | 08-01-1986 | sin reforma (act. 09-01-1986) | 65 | [0](leyes/lfm.reformas.md) | 1 |
| [Ley General de Cambio Climático](leyes/lgcc.md) | LGCC | 06-06-2012 | 01-04-2024 | 116 | [13](leyes/lgcc.reformas.md) | 11 |
| [Ley General de Desarrollo Forestal Sustentable](leyes/lgdfs.md) | LGDFS | 05-06-2018 | 01-04-2024 | 173 | [6](leyes/lgdfs.reformas.md) | 5 |
| [Ley General de Economía Circular](leyes/lgec.md) | LGEC | 19-01-2026 | sin reforma | 49 | [0](leyes/lgec.reformas.md) | 1 |
| [Ley General de Vida Silvestre](leyes/lgvs.md) | LGVS | 03-07-2000 | 16-07-2025 | 143 | [25](leyes/lgvs.reformas.md) | 15 |
| [Ley General para la Prevención y Gestión Integral de los Residuos](leyes/lgpgir.md) | LGPGIR | 08-10-2003 | 19-01-2026 | 126 | [15](leyes/lgpgir.reformas.md) | 13 |
| [Ley que Declara Reservas Mineras Nacionales los Yacimientos de Uranio, Torio y las demás Substancias de las cuales se Obtengan Isótopos Hendibles que puedan Producir Energía Nuclear](leyes/lrmnyut.md) | LRMNYUT | 26-01-1950 | 12-01-1972 | 16 | [1](leyes/lrmnyut.reformas.md) | 1 |
| [Ley Reglamentaria del Artículo 27 Constitucional en Materia Nuclear](leyes/lrart27_mn.md) | LRART27 MN | 04-02-1985 | 09-04-2012 | 52 | [2](leyes/lrart27_mn.reformas.md) | 2 |
| [Ley General en materia de Bienestar, Cuidado y Protección de los Animales](leyes/lgbcpa.md) | LGBCPA | 22-12-2026 | sin reforma | 125 | 0 | 1 |

**Empresa, comercio y competencia**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Código de Comercio](leyes/ccom.md) | CCom | 07-10-1889 | 14-11-2025 (act. 18-02-2026) | 1,641 | [57](leyes/ccom.reformas.md) | 20 |
| [Ley General de Sociedades Mercantiles](leyes/lgsm.md) | LGSM | 04-08-1934 | 20-10-2023 (act. 26-12-2025) | 277 | [18](leyes/lgsm.reformas.md) | 10 |
| [Ley General de Títulos y Operaciones de Crédito](leyes/lgtoc.md) | LGTOC | 27-08-1932 | 26-03-2024 | 463 | [24](leyes/lgtoc.reformas.md) | 8 |
| [Ley de Inversión Extranjera](leyes/lie.md) | LIE | 27-12-1993 | 19-11-2026 | 47 | [19](leyes/lie.reformas.md) | 11 |
| [Ley Federal de Competencia Económica](leyes/lfce.md) | LFCE | 23-05-2014 | 14-11-2025 | 153 | [4](leyes/lfce.reformas.md) | 4 |
| [Ley Federal de Protección al Consumidor](leyes/lfpc.md) | LFPC | 24-12-1992 | 12-12-2025 (act. 23-12-2025) | 190 | [33](leyes/lfpc.reformas.md) | 27 |
| [Ley de Concursos Mercantiles](leyes/lcm.md) | LCM | 12-05-2000 | 14-11-2025 (act. 16-01-2026) | 355 | [6](leyes/lcm.reformas.md) | 7 |
| [Ley de Cámaras Empresariales y sus Confederaciones](leyes/lcec.md) | LCEC | 20-01-2005 | 12-04-2019 | 45 | [2](leyes/lcec.reformas.md) | 3 |
| [Ley de Comercio Exterior](leyes/lce.md) | LCE | 27-07-1993 | 01-05-2026 | 109 | [6](leyes/lce.reformas.md) | 3 |
| [Ley de Economía Digital para Pagos Digitales y Electrónicos](leyes/ledpde.md) | LEDPDE | 04-11-2026 | sin reforma | 22 | [0](leyes/ledpde.reformas.md) | 1 |
| [Ley de Firma Electrónica Avanzada](leyes/lfea.md) | LFEA | 11-01-2012 | 14-11-2025 | 31 | [2](leyes/lfea.reformas.md) | 3 |
| [Ley de Infraestructura de la Calidad](leyes/lical.md) | LICAL | 01-07-2020 | sin reforma | 165 | [0](leyes/lical.reformas.md) | 1 |
| [Ley de la Economía Social y Solidaria](leyes/less.md) | LESS | 23-05-2012 | 16-04-2025 | 58 | [7](leyes/less.reformas.md) | 8 |
| [Ley de Protección al Comercio y la Inversión de Normas Extranjeras que Contravengan el Derecho Internacional](leyes/lpcinecdi.md) | LPCINECDI | 23-10-1996 | 09-04-2012 | 9 | [1](leyes/lpcinecdi.reformas.md) | 2 |
| [Ley de Sociedades de Responsabilidad Limitada de Interés Público](leyes/lsrlip.md) | LSRLIP | 31-08-1934 | 09-04-2012 | 13 | [1](leyes/lsrlip.reformas.md) | 2 |
| [Ley de Sociedades de Solidaridad Social](leyes/lsss.md) | LSSS | 27-05-1976 | 24-04-2018 | 43 | [1](leyes/lsss.reformas.md) | 2 |
| [Ley del Registro Público Vehicular](leyes/lrpv.md) | LRPV | 01-09-2004 | 20-05-2021 | 27 | [3](leyes/lrpv.reformas.md) | 4 |
| [Ley Federal de Correduría Pública](leyes/lfcp.md) | LFCP | 29-12-1992 | 09-04-2012 | 23 | [4](leyes/lfcp.reformas.md) | 3 |
| [Ley Federal de Juegos y Sorteos](leyes/lfjs.md) | LFJS | 31-12-1947 | sin reforma | 17 | [0](leyes/lfjs.reformas.md) | 1 |
| [Ley Federal de Zonas Económicas Especiales](leyes/lfzee.md) | LFZEE | 01-06-2016 | 01-04-2024 | 50 | [1](leyes/lfzee.reformas.md) | 2 |
| [Ley Federal para el Fomento de la Microindustria y la Actividad Artesanal](leyes/lffmaa.md) | LFFMAA | 26-01-1988 | 27-03-2023 | 45 | [6](leyes/lffmaa.reformas.md) | 3 |
| [Ley General de Sociedades Cooperativas](leyes/lgsc.md) | LGSC | 03-08-1994 | 16-04-2025 | 123 | [5](leyes/lgsc.reformas.md) | 5 |
| [Ley General de Turismo](leyes/lgt.md) | LGT | 17-06-2009 | 13-11-2026 | 73 | [14](leyes/lgt.reformas.md) | 13 |
| [Ley para Conservar la Neutralidad del País](leyes/lcnp.md) | LCNP | 10-11-1939 | 21-06-2018 | 4 | [1](leyes/lcnp.reformas.md) | 2 |
| [Ley para el Desarrollo de la Competitividad de la Micro, Pequeña y Mediana Empresa](leyes/ldcmpme.md) | LDCMPME | 30-12-2002 | 20-10-2023 | 26 | [8](leyes/ldcmpme.reformas.md) | 8 |
| [Ley para Impulsar el Incremento Sostenido de la Productividad y la Competitividad de la Economía Nacional](leyes/liispcen.md) | LIISPCEN | 06-05-2015 | 17-04-2024 | 21 | [2](leyes/liispcen.reformas.md) | 3 |
| [Ley para la Transparencia, Prevención y Combate de Prácticas Indebidas en Materia de Contratación de Publicidad](leyes/ltpcpimcp.md) (**invalidada por la SCJN**) | LTPCPIMCP | 03-06-2021 | sin reforma (act. 22-12-2023) | 13 | [0](leyes/ltpcpimcp.reformas.md) | 2 |

**Propiedad intelectual y datos personales**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley Federal del Derecho de Autor](leyes/lfda.md) | LFDA | 24-12-1996 | 18-12-2026 | 261 | [17](leyes/lfda.reformas.md) | 11 |
| [Ley Federal de Protección a la Propiedad Industrial](leyes/lfppi.md) | LFPPI | 01-07-2020 | 13-11-2026 | 427 | [4](leyes/lfppi.reformas.md) | 3 |
| [Ley Federal de Protección de Datos Personales en Posesión de los Particulares](leyes/lfpdppp.md) | LFPDPPP | 20-03-2025 | 14-11-2025 | 64 | [1](leyes/lfpdppp.reformas.md) | 2 |
| [Ley General de Protección de Datos Personales en Posesión de Sujetos Obligados](leyes/lgpdppso.md) | LGPDPPSO | 20-03-2025 | 14-11-2025 | 137 | [1](leyes/lgpdppso.reformas.md) | 1 |
| [Ley de Fomento para la Lectura y el Libro](leyes/lfll.md) | LFLL | 24-07-2008 | 29-11-2023 | 28 | [4](leyes/lfll.reformas.md) | 4 |
| [Ley Federal de Protección del Patrimonio Cultural de los Pueblos y Comunidades Indígenas y Afromexicanas](leyes/lfppcpcia.md) | LFPPCPCIA | 17-01-2022 | 14-11-2025 | 75 | [2](leyes/lfppcpcia.reformas.md) | 3 |
| [Ley General de Archivos](leyes/lga.md) | LGA | 15-06-2018 | 14-11-2025 | 123 | [3](leyes/lga.reformas.md) | 4 |
| [Ley General de Bibliotecas](leyes/lgb.md) | LGB | 01-06-2021 | 29-11-2023 | 45 | [1](leyes/lgb.reformas.md) | 2 |

**Trabajo, civil, amparo y procedimiento**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley Federal del Trabajo](leyes/lft.md) | LFT | 01-04-1970 | 14-05-2026 | 1,266 | [54](leyes/lft.reformas.md) | 14 |
| [Código Civil Federal](leyes/ccf.md) | CCF | 26-05-1928 | 14-11-2025 | 3,103 | [60](leyes/ccf.reformas.md) | 14 |
| [Ley de Amparo, Reglamentaria de los artículos 103 y 107 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lamp.md) | LAmp | 02-04-2013 | 16-10-2025 | 272 | [10](leyes/lamp.reformas.md) | 11 |
| [Código Nacional de Procedimientos Civiles y Familiares](leyes/cnpcf.md) | CNPCF | 07-06-2023 | 15-01-2026 | 1,191 | [3](leyes/cnpcf.reformas.md) | 4 |
| [Código Federal de Procedimientos Civiles](leyes/cfpc.md) | CFPC | 24-02-1943 | 07-06-2021 (act. 05-06-2025) | 630 | [13](leyes/cfpc.reformas.md) | 9 |
| [Ley de Ayuda Alimentaria para los Trabajadores](leyes/laat.md) | LAAT | 17-01-2011 | sin reforma | 22 | [0](leyes/laat.reformas.md) | 1 |
| [Ley de Carrera Judicial del Poder Judicial de la Federación](leyes/lcjpjf.md) | LCJPJF | 02-01-2025 | sin reforma | 74 | [0](leyes/lcjpjf.reformas.md) | 1 |
| [Ley Federal de Defensoría Pública](leyes/lfdefp.md) | LFDefP | 28-05-1998 | 01-04-2024 | 42 | [9](leyes/lfdefp.reformas.md) | 9 |
| [Ley Federal de los Derechos del Contribuyente](leyes/lfdc.md) | LFDC | 23-06-2005 | sin reforma | 24 | [0](leyes/lfdc.reformas.md) | 1 |
| [Ley Federal de los Trabajadores al Servicio del Estado, Reglamentaria del Apartado B) del Artículo 123 Constitucional](leyes/lftse.md) | LFTSE | 28-12-1963 | 15-01-2026 | 177 | [30](leyes/lftse.reformas.md) | 7 |
| [Ley General de Mecanismos Alternativos de Solución de Controversias](leyes/lgmasc.md) | LGMASC | 26-01-2024 | sin reforma | 144 | [0](leyes/lgmasc.reformas.md) | 1 |
| [Ley Reglamentaria de la Fracción XIII Bis del Apartado B, del Artículo 123 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lrfxiiib_art123.md) | LRFXIIIB ART123 | 30-12-1983 | 14-11-2025 | 25 | [5](leyes/lrfxiiib_art123.reformas.md) | 6 |
| [Ley Reglamentaria de las Fracciones I y II del Artículo 105 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lrfiyii_art105.md) | LRFIYII ART105 | 11-05-1995 | 14-11-2025 | 74 | [7](leyes/lrfiyii_art105.reformas.md) | 6 |
| [Ley Reglamentaria del Artículo 5o. Constitucional, relativo al ejercicio de las profesiones en la Ciudad de México](leyes/lrart5_prof.md) | LRART5 PROF | 26-05-1945 | 19-01-2018 | 73 | [5](leyes/lrart5_prof.reformas.md) | 3 |

**Administración pública, fiscal y penal**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley Orgánica de la Administración Pública Federal](leyes/loapf.md) | LOAPF | 29-12-1976 | 07-05-2026 | 72 | [81](leyes/loapf.reformas.md) | 30 |
| [Ley Federal de Procedimiento Administrativo](leyes/lfpa.md) | LFPA | 04-08-1994 | 14-11-2025 | 119 | [8](leyes/lfpa.reformas.md) | 5 |
| [Ley General de Responsabilidades Administrativas](leyes/lgra.md) | LGRA | 18-07-2016 | 15-12-2025 | 235 | [8](leyes/lgra.reformas.md) | 9 |
| [Código Fiscal de la Federación](leyes/cff.md) | CFF | 31-12-1981 | 09-04-2026 | 421 | [64](leyes/cff.reformas.md) | 27 |
| [Ley del Impuesto sobre la Renta](leyes/lisr.md) | LISR | 11-12-2013 | 13-11-2026 | 242 | [9](leyes/lisr.reformas.md) | 8 |
| [Código Penal Federal](leyes/cpf.md) | CPF | 14-08-1931 | 13-11-2026 | 563 | [167](leyes/cpf.reformas.md) | 37 |
| [Código Nacional de Procedimientos Penales](leyes/cnpp.md) | CNPP | 05-03-2014 | 28-11-2025 | 490 | [13](leyes/cnpp.reformas.md) | 13 |
| [Ley del Impuesto al Valor Agregado](leyes/liva.md) | LIVA | 29-12-1978 | 12-11-2021 | 80 | [47](leyes/liva.reformas.md) | 9 |
| [Ley del Impuesto Especial sobre Producción y Servicios](leyes/lieps.md) | LIEPS | 30-12-1980 | 07-11-2025 (act. 22-12-2025) | 70 | [46](leyes/lieps.reformas.md) | 19 |
| [Ley Aduanera](leyes/ladua.md) | LAdua | 15-12-1995 | 23-10-2026 | 277 | [21](leyes/ladua.reformas.md) | 16 |
| [Ley Federal de Procedimiento Contencioso Administrativo](leyes/lfpca.md) | LFPCA | 01-12-2005 | 09-06-2026 | 135 | [13](leyes/lfpca.reformas.md) | 9 |
| [Ley de Adquisiciones, Arrendamientos y Servicios del Sector Público](leyes/laassp.md) | LAASSP | 16-04-2025 | sin reforma | 120 | [0](leyes/laassp.reformas.md) | 1 |
| [Ley de Obras Públicas y Servicios Relacionados con las Mismas](leyes/lopsrm.md) | LOPSRM | 04-01-2000 | 14-11-2025 | 133 | [12](leyes/lopsrm.reformas.md) | 9 |
| [Ley General de Transparencia y Acceso a la Información Pública](leyes/lgtaip.md) | LGTAIP | 20-03-2025 | sin reforma | 216 | [0](leyes/lgtaip.reformas.md) | 1 |
| [Ley Orgánica del Poder Judicial de la Federación](leyes/lopjf.md) | LOPJF | 20-12-2024 | 28-11-2025 | 307 | [1](leyes/lopjf.reformas.md) | 2 |
| [Estatuto de Gobierno del Distrito Federal](leyes/egdf.md) | EGDF | 26-07-1994 | 27-06-2014 | 145 | [9](leyes/egdf.reformas.md) | 7 |
| [Impuesto sobre Servicios Expresamente Declarados de Interés Público por Ley, en los que Intervengan Empresas Concesionarias de Bienes del Dominio Directo de la Nación (LEY que establece, reforma y adiciona las disposiciones relativas a diversos impuestos)](leyes/lisipl.md) | LISIPL | 31-12-1968 | sin reforma | 7 | [0](leyes/lisipl.reformas.md) | 1 |
| [Ley de Asociaciones Público Privadas](leyes/lapp.md) | LAPP | 16-01-2012 | 14-11-2025 | 143 | [6](leyes/lapp.reformas.md) | 6 |
| [Ley de Coordinación Fiscal](leyes/lcf.md) | LCF | 27-12-1978 | 03-01-2024 | 67 | [39](leyes/lcf.reformas.md) | 13 |
| [Ley de Disciplina Financiera de las Entidades Federativas y los Municipios](leyes/ldfefm.md) | LDFEFM | 27-04-2016 | 10-05-2022 | 65 | [2](leyes/ldfefm.reformas.md) | 3 |
| [Ley de Expropiación](leyes/lexp.md) | LEXP | 25-11-1936 | 27-01-2012 | 25 | [6](leyes/lexp.reformas.md) | 3 |
| [Ley de Fiscalización y Rendición de Cuentas de la Federación](leyes/lfrcf.md) | LFRCF | 18-07-2016 | 14-05-2026 (act. 15-05-2026) | 115 | [3](leyes/lfrcf.reformas.md) | 4 |
| [Ley de Fomento a la Confianza Ciudadana](leyes/lfcc.md) | LFCC | 20-01-2020 | sin reforma | 17 | [0](leyes/lfcc.reformas.md) | 1 |
| [Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027](leyes/lif_2027.md) | LIF 2027 | 13-11-2026 | sin reforma | 34 | [0](leyes/lif_2027.reformas.md) | 1 |
| [Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2026](leyes/lif_2026.md) | LIF 2026 | 07-11-2025 | sin reforma | 34 | [0](leyes/lif_2026.reformas.md) | 1 |
| [Ley de los Husos Horarios en los Estados Unidos Mexicanos](leyes/lhheum.md) | LHHEUM | 28-10-2022 | 29-11-2022 | 7 | [1](leyes/lhheum.reformas.md) | 3 |
| [Ley de los Impuestos Generales de Importación y de Exportación](leyes/ligie_2022.md) | LIGIE 2022 | 07-06-2022 | 13-10-2026 | 2 | [16](leyes/ligie_2022.reformas.md) | 2 |
| [Ley de Planeación](leyes/lplan.md) | LPlan | 05-01-1983 | 15-01-2026 | 48 | [11](leyes/lplan.reformas.md) | 8 |
| [Ley de Tesorería de la Federación](leyes/ltf.md) | LTF | 30-12-2015 | sin reforma | 60 | [0](leyes/ltf.reformas.md) | 1 |
| [Ley del Diario Oficial de la Federación y Gacetas Gubernamentales](leyes/ldofgg.md) | LDOFGG | 24-12-1986 | 31-05-2019 (act. 10-06-2019) | 20 | [2](leyes/ldofgg.reformas.md) | 3 |
| [Ley del Servicio de Administración Tributaria](leyes/lsat.md) | LSAT | 15-12-1995 | 04-12-2018 | 41 | [6](leyes/lsat.reformas.md) | 5 |
| [Ley del Servicio Profesional de Carrera en la Administración Pública Federal](leyes/lspcapf.md) | LSPCAPF | 10-04-2003 | 09-01-2006 | 80 | [2](leyes/lspcapf.reformas.md) | 1 |
| [Ley del Sistema Nacional de Información Estadística y Geográfica](leyes/lsnieg.md) | LSNIEG | 16-04-2008 | 14-11-2025 | 134 | [9](leyes/lsnieg.reformas.md) | 9 |
| [Ley Federal de Austeridad Republicana](leyes/lfar.md) | LFAR | 19-11-2019 | 16-04-2025 | 30 | [1](leyes/lfar.reformas.md) | 3 |
| [Ley Federal de Derechos](leyes/lfd.md) | LFD | 31-12-1981 | 13-11-2026 | 789 | [63](leyes/lfd.reformas.md) | 28 |
| [Ley Federal de Deuda Pública](leyes/lgdp.md) | LGDP | 31-12-1976 | 30-01-2018 | 32 | [7](leyes/lgdp.reformas.md) | 5 |
| [Ley Federal de las Entidades Paraestatales](leyes/lfep.md) | LFEP | 14-05-1986 | 16-07-2025 | 69 | [19](leyes/lfep.reformas.md) | 11 |
| [Ley Federal de Presupuesto y Responsabilidad Hacendaria](leyes/lfprh.md) | LFPRH | 30-03-2006 | 09-04-2026 | 124 | [20](leyes/lfprh.reformas.md) | 16 |
| [Ley Federal de Remuneraciones de los Servidores Públicos](leyes/lfremsp.md) | LFREMSP | 19-05-2021 | sin reforma | 34 | [0](leyes/lfremsp.reformas.md) | 1 |
| [Ley Federal de Responsabilidad Patrimonial del Estado](leyes/lfrpe.md) | LFRPE | 31-12-2004 | 29-12-2023 | 35 | [4](leyes/lfrpe.reformas.md) | 4 |
| [Ley Federal de Responsabilidades de los Servidores Públicos](leyes/lfrsp.md) | LFRSP | 31-12-1982 | 01-04-2024 | 94 | [16](leyes/lfrsp.reformas.md) | 7 |
| [Ley Federal del Impuesto sobre Automóviles Nuevos](leyes/lfisan.md) | LFISAN | 30-12-1996 | 12-11-2021 (act. 28-12-2025) | 14 | [7](leyes/lfisan.reformas.md) | 22 |
| [Ley Federal para la Administración y Enajenación de Bienes del Sector Público](leyes/lfaebsp.md) | LFAEBSP | 19-12-2002 | 30-04-2024 | 100 | [7](leyes/lfaebsp.reformas.md) | 7 |
| [Ley General de Bienes Nacionales](leyes/lgbn.md) | LGBN | 20-05-2004 | 14-11-2025 | 158 | [13](leyes/lgbn.reformas.md) | 11 |
| [Ley General de Comunicación Social](leyes/lgcs.md) | LGCS | 11-05-2018 | 01-04-2024 | 45 | [4](leyes/lgcs.reformas.md) | 4 |
| [Ley General de Contabilidad Gubernamental](leyes/lgcg.md) | LGCG | 31-12-2008 | 14-05-2026 | 87 | [10](leyes/lgcg.reformas.md) | 9 |
| [Ley General del Sistema Nacional Anticorrupción](leyes/lgsna.md) | LGSNA | 18-07-2016 | 20-05-2021 | 60 | [1](leyes/lgsna.reformas.md) | 2 |
| [Ley General para el Fortalecimiento y Armonización Catastral y Registral](leyes/lgfacr.md) | LGFACR | 23-10-2026 | sin reforma | 45 | [0](leyes/lgfacr.reformas.md) | 1 |
| [Ley Nacional para Eliminar Trámites Burocráticos](leyes/lnetb.md) | LNETB | 16-07-2025 | sin reforma | 114 | [0](leyes/lnetb.reformas.md) | 1 |
| [Ley Orgánica de la Procuraduría de la Defensa del Contribuyente](leyes/lopdc.md) | LOPDC | 04-09-2006 | 11-05-2022 | 28 | [2](leyes/lopdc.reformas.md) | 5 |
| [Ley Orgánica de la Procuraduría General de Justicia del Distrito Federal](leyes/lopgjdf.md) | LOPGJDF | 20-06-2011 | sin reforma (act. 24-02-2012) | 84 | [0](leyes/lopgjdf.reformas.md) | 1 |
| [Ley Orgánica del Tribunal Federal de Justicia Administrativa](leyes/lotfja.md) | LOTFJA | 18-07-2016 | 16-10-2025 | 70 | [2](leyes/lotfja.reformas.md) | 3 |
| [Ley para Determinar el Valor de la Unidad de Medida y Actualización](leyes/ldvuma.md) | LDVUMA | 30-12-2016 | sin reforma | 5 | [0](leyes/ldvuma.reformas.md) | 1 |
| [Ley para el Fomento de la Inversión en Infraestructura Estratégica para el Desarrollo con Bienestar](leyes/lfiiedb.md) | LFIIEDB | 09-04-2026 | sin reforma | 141 | [0](leyes/lfiiedb.reformas.md) | 1 |
| [Presupuesto de Egresos de la Federación para el Ejercicio Fiscal 2027](leyes/pef_2027.md) | PEF 2027 | 27-11-2026 | sin reforma | 41 | [0](leyes/pef_2027.reformas.md) | 1 |
| [Presupuesto de Egresos de la Federación para el Ejercicio Fiscal 2026](leyes/pef_2026.md) | PEF 2026 | 21-11-2025 | sin reforma | 39 | [0](leyes/pef_2026.reformas.md) | 1 |

**Sistema financiero, seguros y prevención de lavado**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Instituciones de Crédito](leyes/lic.md) | LIC | 18-07-1990 | 14-11-2025 | 492 | [50](leyes/lic.reformas.md) | 14 |
| [Ley del Mercado de Valores](leyes/lmv.md) | LMV | 30-12-2005 | 14-11-2025 | 463 | [8](leyes/lmv.reformas.md) | 8 |
| [Ley para Regular las Instituciones de Tecnología Financiera](leyes/lritf.md) | LRITF | 09-03-2018 | 14-11-2025 | 145 | [3](leyes/lritf.reformas.md) | 4 |
| [Ley Sobre el Contrato de Seguro](leyes/lcs.md) | LCS | 31-08-1935 | 04-04-2013 | 210 | [7](leyes/lcs.reformas.md) | 4 |
| [Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita](leyes/lfpiorpi.md) | LFPIORPI | 17-10-2012 | 16-07-2025 | 73 | [3](leyes/lfpiorpi.reformas.md) | 4 |
| [Ley de Ahorro y Crédito Popular](leyes/lacp.md) | LACP | 04-06-2001 | 14-11-2025 | 232 | [13](leyes/lacp.reformas.md) | 7 |
| [Ley de Fondos de Inversión](leyes/lfi.md) | LFI | 04-06-2001 | 14-11-2025 | 195 | [8](leyes/lfi.reformas.md) | 2 |
| [Ley de Instituciones de Seguros y de Fianzas](leyes/lisf.md) | LISF | 04-04-2013 | 14-11-2025 | 510 | [5](leyes/lisf.reformas.md) | 6 |
| [Ley de la Casa de Moneda de México](leyes/lcmm.md) | LCMM | 20-01-1986 | 11-05-2022 | 17 | [2](leyes/lcmm.reformas.md) | 3 |
| [Ley de la Comisión Nacional Bancaria y de Valores](leyes/lcnbv.md) | LCNBV | 28-04-1995 | 11-05-2022 | 31 | [12](leyes/lcnbv.reformas.md) | 7 |
| [Ley de los Sistemas de Ahorro para el Retiro](leyes/lsar.md) | LSAR | 23-05-1996 | 14-11-2025 | 148 | [17](leyes/lsar.reformas.md) | 9 |
| [Ley de Protección al Ahorro Bancario](leyes/lpab.md) | LPAB | 19-01-1999 | 11-05-2022 | 95 | [6](leyes/lpab.reformas.md) | 4 |
| [Ley de Protección y Defensa al Usuario de Servicios Financieros](leyes/lpdusf.md) | LPDUSF | 18-01-1999 | 14-11-2025 | 129 | [13](leyes/lpdusf.reformas.md) | 9 |
| [Ley de Sistemas de Pagos](leyes/lsp.md) | LSP | 12-12-2002 | 14-11-2025 | 44 | [1](leyes/lsp.reformas.md) | 2 |
| [Ley de Transparencia y de Fomento a la Competencia en el Crédito Garantizado](leyes/ltfccg.md) | LTFCCG | 30-12-2002 | 10-01-2014 | 23 | [5](leyes/ltfccg.reformas.md) | 4 |
| [Ley de Uniones de Crédito](leyes/luc.md) | LUC | 20-08-2008 | 14-11-2025 | 151 | [3](leyes/luc.reformas.md) | 4 |
| [Ley del Banco de México](leyes/lbm.md) | LBM | 23-12-1993 | 10-01-2014 | 73 | [7](leyes/lbm.reformas.md) | 4 |
| [Ley General de Organizaciones y Actividades Auxiliares del Crédito](leyes/lgoaac.md) | LGOAAC | 14-01-1985 | 14-11-2025 | 265 | [27](leyes/lgoaac.reformas.md) | 9 |
| [Ley Monetaria de los Estados Unidos Mexicanos](leyes/lmeum.md) | LMEUM | 27-07-1931 | 19-01-2026 | 24 | [43](leyes/lmeum.reformas.md) | 3 |
| [Ley Orgánica de Nacional Financiera](leyes/lonf.md) | LONF | 26-12-1986 | 10-01-2014 | 38 | [6](leyes/lonf.reformas.md) | 4 |
| [Ley Orgánica de Sociedad Hipotecaria Federal](leyes/loshf.md) | LOSHF | 11-10-2001 | 01-04-2024 | 38 | [6](leyes/loshf.reformas.md) | 4 |
| [Ley Orgánica del Banco del Bienestar](leyes/lobb.md) | LOBB | 01-06-2001 | 19-07-2019 | 41 | [5](leyes/lobb.reformas.md) | 1 |
| [Ley Orgánica del Banco Nacional de Comercio Exterior](leyes/lobnce.md) | LOBNCE | 20-01-1986 | 01-04-2024 | 37 | [5](leyes/lobnce.reformas.md) | 4 |
| [Ley Orgánica del Banco Nacional de Obras y Servicios Públicos](leyes/lobnosp.md) | LOBNOSP | 20-01-1986 | 01-04-2024 | 36 | [6](leyes/lobnosp.reformas.md) | 5 |
| [Ley Orgánica del Banco Nacional del Ejército, Fuerza Aérea y Armada](leyes/lobnefaa.md) | LOBNEFAA | 13-01-1986 | 10-01-2014 | 59 | [3](leyes/lobnefaa.reformas.md) | 3 |
| [Ley para la Transparencia y Ordenamiento de los Servicios Financieros](leyes/ltosf.md) | LTOSF | 15-06-2007 | 14-11-2025 | 88 | [6](leyes/ltosf.reformas.md) | 7 |
| [Ley para Regular las Actividades de las Sociedades Cooperativas de Ahorro y Préstamo](leyes/lrascap.md) | LRASCAP | 13-08-2009 | 14-11-2025 | 144 | [6](leyes/lrascap.reformas.md) | 7 |
| [Ley para Regular las Agrupaciones Financieras](leyes/lraf.md) | LRAF | 10-01-2014 | 14-11-2025 | 193 | [3](leyes/lraf.reformas.md) | 4 |
| [Ley para Regular las Sociedades de Información Crediticia](leyes/lrsic.md) | LRSIC | 15-01-2002 | 24-01-2024 | 85 | [7](leyes/lrsic.reformas.md) | 7 |
| [Ley que Aprueba la Adhesión de México al Convenio Constitutivo del Banco de Desarrollo del Caribe y su Ejecución](leyes/lmccbdc.md) | LMCCBDC | 05-01-1982 | 29-12-2014 | 10 | [6](leyes/lmccbdc.reformas.md) | 3 |
| [Ley que Establece Bases para la Ejecución en México, por el Poder Ejecutivo Federal, del Convenio Constitutivo de la Asociación Internacional de Fomento](leyes/lccaif.md) | LCCAIF | 31-12-1960 | 06-06-2025 | 11 | [13](leyes/lccaif.reformas.md) | 4 |
| [Ley que Establece Bases para la Ejecución en México, por el Poder Ejecutivo Federal, del Convenio Constitutivo del Banco Interamericano de Desarrollo](leyes/lccbid.md) | LCCBID | 19-12-1959 | 29-12-2014 | 12 | [13](leyes/lccbid.reformas.md) | 3 |

**Seguridad social, vivienda y salud**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley del Seguro Social](leyes/lss.md) | LSS | 21-12-1995 | 15-01-2026 | 385 | [43](leyes/lss.reformas.md) | 18 |
| [Ley del Instituto de Seguridad y Servicios Sociales de los Trabajadores del Estado](leyes/lissste.md) | LISSSTE | 31-03-2007 | 15-01-2026 | 259 | [25](leyes/lissste.reformas.md) | 14 |
| [Ley del Instituto del Fondo Nacional de la Vivienda para los Trabajadores](leyes/lifnvt.md) | LIFNVT | 24-04-1972 | 21-02-2025 | 95 | [31](leyes/lifnvt.reformas.md) | 12 |
| [Ley General de Salud](leyes/lgs.md) | LGS | 07-02-1984 | 15-01-2026 | 733 | [141](leyes/lgs.reformas.md) | 37 |
| [Ley de Asistencia Social](leyes/lasoc.md) | LASoc | 02-09-2004 | 01-04-2024 | 68 | [9](leyes/lasoc.reformas.md) | 9 |
| [Ley de los Institutos Nacionales de Salud](leyes/lins.md) | LINS | 26-05-2000 | 11-05-2022 | 60 | [11](leyes/lins.reformas.md) | 8 |
| [Ley de Vivienda](leyes/lviv.md) | LViv | 27-06-2006 | 29-04-2026 | 97 | [11](leyes/lviv.reformas.md) | 7 |
| [Ley del Instituto de Seguridad Social para las Fuerzas Armadas Mexicanas](leyes/lissfam.md) | LISSFAM | 09-07-2003 | 14-11-2025 (act. 16-12-2025) | 231 | [11](leyes/lissfam.reformas.md) | 10 |
| [Ley del Instituto del Fondo Nacional para el Consumo de los Trabajadores](leyes/lifnct.md) | LIFNCT | 24-04-2006 | 03-01-2024 | 33 | [2](leyes/lifnct.reformas.md) | 3 |
| [Ley Federal para el Control de Precursores Químicos, Productos Químicos Esenciales y Máquinas para Elaborar Cápsulas, Tabletas y/o Comprimidos](leyes/lfcpq.md) | LFCPQ | 26-12-1997 | 03-05-2023 | 31 | [3](leyes/lfcpq.reformas.md) | 6 |
| [Ley Federal para el Control de Sustancias Químicas Susceptibles de Desvío para la Fabricación de Armas Químicas](leyes/lfcsq.md) | LFCSQ | 09-06-2009 | 14-11-2025 | 75 | [3](leyes/lfcsq.reformas.md) | 3 |
| [Ley General para el Control del Tabaco](leyes/lgct.md) | LGCT | 30-05-2008 | 17-02-2022 | 57 | [4](leyes/lgct.reformas.md) | 5 |
| [Ley General para la Detección Oportuna del Cáncer en la Infancia y la Adolescencia](leyes/lgdocia.md) | LGDOCIA | 07-01-2021 | sin reforma | 32 | [0](leyes/lgdocia.reformas.md) | 1 |
| [Ley para el uso y protección de la denominación y del emblema de la Cruz Roja](leyes/lupdecr.md) | LUPDECR | 23-03-2007 | sin reforma | 20 | [0](leyes/lupdecr.reformas.md) | 1 |
| [Ley de Servicios de Salud del Instituto Mexicano del Seguro Social para el Bienestar](leyes/lssimssb.md) | LSSIMSSB | 22-12-2026 | sin reforma | 79 | 0 | 1 |

**Campo, agua y alimentación**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Bioseguridad de Organismos Genéticamente Modificados](leyes/lbogm.md) | LBOGM | 18-03-2005 | 11-05-2022 | 124 | [2](leyes/lbogm.reformas.md) | 3 |
| [Ley de Capitalización del Procampo](leyes/lcpro.md) | LCPRO | 31-12-2001 | sin reforma | 22 | [0](leyes/lcpro.reformas.md) | 1 |
| [Ley de Contribución de Mejoras por Obras Públicas Federales de Infraestructura Hidráulica](leyes/lcmopfih.md) | LCMOPFIH | 26-12-1990 | sin reforma | 15 | [0](leyes/lcmopfih.reformas.md) | 1 |
| [Ley de Desarrollo Rural Sustentable](leyes/ldrs.md) | LDRS | 07-12-2001 | 07-06-2024 | 193 | [17](leyes/ldrs.reformas.md) | 10 |
| [Ley de Desarrollo Sustentable de la Cafeticultura](leyes/ldsc.md) | LDSC | 19-12-2025 | sin reforma | 85 | [0](leyes/ldsc.reformas.md) | 1 |
| [Ley de Desarrollo Sustentable de la Caña de Azúcar](leyes/ldsca.md) | LDSCA | 22-08-2005 | 14-11-2025 | 150 | [1](leyes/ldsca.reformas.md) | 5 |
| [Ley de Energía para el Campo](leyes/lec.md) | LEC | 30-12-2002 | 28-12-2012 | 14 | [1](leyes/lec.reformas.md) | 2 |
| [Ley de Fomento a la Industria Vitivinícola](leyes/lfiv.md) | LFIV | 23-05-2018 | sin reforma | 35 | [0](leyes/lfiv.reformas.md) | 1 |
| [Ley de Fondos de Aseguramiento Agropecuario y Rural](leyes/lfaar.md) | LFAAR | 13-05-2005 | 14-11-2025 | 96 | [1](leyes/lfaar.reformas.md) | 2 |
| [Ley de Organizaciones Ganaderas](leyes/log.md) | LOG | 06-01-1999 | 09-04-2012 | 26 | [1](leyes/log.reformas.md) | 2 |
| [Ley de Productos Orgánicos](leyes/lpo.md) | LPO | 07-02-2006 | sin reforma | 50 | [0](leyes/lpo.reformas.md) | 1 |
| [Ley Federal de Producción, Certificación y Comercio de Semillas](leyes/lfpccs.md) | LFPCCS | 15-06-2007 | 11-05-2018 | 42 | [1](leyes/lfpccs.reformas.md) | 2 |
| [Ley Federal de Sanidad Animal](leyes/lfsa.md) | LFSA | 25-07-2007 | 21-05-2024 | 177 | [4](leyes/lfsa.reformas.md) | 5 |
| [Ley Federal de Sanidad Vegetal](leyes/lfsv.md) | LFSV | 05-01-1994 | 11-05-2022 | 97 | [4](leyes/lfsv.reformas.md) | 6 |
| [Ley Federal de Variedades Vegetales](leyes/lfvv.md) | LFVV | 25-10-1996 | 11-05-2022 | 48 | [2](leyes/lfvv.reformas.md) | 3 |
| [Ley Federal para el Fomento y Protección del Maíz Nativo](leyes/lffpmn.md) | LFFPMN | 13-04-2020 | sin reforma | 13 | [0](leyes/lffpmn.reformas.md) | 1 |
| [Ley General de la Alimentación Adecuada y Sostenible](leyes/lgaas.md) | LGAAS | 17-04-2024 | sin reforma | 111 | [0](leyes/lgaas.reformas.md) | 1 |
| [Ley General de Pesca y Acuacultura Sustentables](leyes/lgpas.md) | LGPAS | 24-07-2007 | 01-04-2024 | 167 | [17](leyes/lgpas.reformas.md) | 11 |
| [Ley Orgánica de los Tribunales Agrarios](leyes/lota.md) | LOTA | 26-02-1992 | 23-01-1998 | 30 | [2](leyes/lota.reformas.md) | 1 |
| [Ley que Crea el Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura](leyes/lfgfaga.md) | LFGFAGA | 31-12-1954 | 09-04-2012 | 14 | [3](leyes/lfgfaga.reformas.md) | 2 |
| [Ley sobre Cámaras Agrícolas, que en lo sucesivo se denominarán Asociaciones Agrícolas](leyes/lcaaa.md) | LCAAA | 27-08-1932 | 09-04-2012 | 19 | [3](leyes/lcaaa.reformas.md) | 3 |

**Derechos humanos y grupos de atención**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Amnistía](leyes/lamn.md) | LAmn | 22-04-2020 | 14-06-2024 | 9 | [1](leyes/lamn.reformas.md) | 2 |
| [Ley de Amnistía](leyes/lamni.md) | LAMNI | 22-01-1994 | sin reforma | 4 | [0](leyes/lamni.reformas.md) | 1 |
| [Ley de Asociaciones Religiosas y Culto Público](leyes/larcp.md) | LARCP | 15-07-1992 | 14-11-2025 | 37 | [5](leyes/larcp.reformas.md) | 5 |
| [Ley de la Comisión Nacional de los Derechos Humanos](leyes/lcndh.md) | LCNDH | 29-06-1992 | 01-04-2024 | 86 | [22](leyes/lcndh.reformas.md) | 11 |
| [Ley de los Derechos de las Personas Adultas Mayores](leyes/ldpam.md) | LDPAM | 25-06-2002 | 14-06-2024 | 52 | [17](leyes/ldpam.reformas.md) | 10 |
| [Ley de Migración](leyes/lmigra.md) | LMigra | 25-05-2011 | 15-01-2026 | 162 | [18](leyes/lmigra.reformas.md) | 13 |
| [Ley de Nacionalidad](leyes/lnac.md) | LNAC | 23-01-1998 | 23-04-2012 | 37 | [3](leyes/lnac.reformas.md) | 2 |
| [Ley del Instituto Mexicano de la Juventud](leyes/limj.md) | LIMJ | 06-01-1999 | 01-04-2024 | 20 | [9](leyes/limj.reformas.md) | 7 |
| [Ley del Instituto Nacional de los Pueblos Indígenas](leyes/linpi.md) | LINPI | 04-12-2018 | 29-12-2023 | 29 | [3](leyes/linpi.reformas.md) | 3 |
| [Ley Federal de Declaración Especial de Ausencia para Personas Desaparecidas](leyes/lfdeapd.md) | LFDEAPD | 22-06-2018 | 01-04-2024 | 33 | [2](leyes/lfdeapd.reformas.md) | 3 |
| [Ley Federal de Fomento a las Actividades Realizadas por Organizaciones de la Sociedad Civil](leyes/lffaosc.md) | LFFAOSC | 09-02-2004 | 01-04-2024 | 32 | [7](leyes/lffaosc.reformas.md) | 7 |
| [Ley Federal para la Protección a Personas que Intervienen en el Procedimiento Penal](leyes/lfppipp.md) | LFPPIPP | 08-06-2012 | 20-05-2021 | 52 | [3](leyes/lfppipp.reformas.md) | 4 |
| [Ley Federal para Prevenir y Eliminar la Discriminación](leyes/lfped.md) | LFPED | 11-06-2003 | 14-11-2025 | 112 | [19](leyes/lfped.reformas.md) | 12 |
| [Ley General de Acceso de las Mujeres a una Vida Libre de Violencias](leyes/lgamvlv.md) | LGAMVLV | 01-02-2007 | 15-01-2026 | 107 | [26](leyes/lgamvlv.reformas.md) | 15 |
| [Ley General de Derechos Lingüísticos de los Pueblos Indígenas](leyes/lgdlpi.md) | LGDLPI | 13-03-2003 | 18-10-2023 | 25 | [11](leyes/lgdlpi.reformas.md) | 8 |
| [Ley General de Desarrollo Social](leyes/lgds.md) | LGDS | 20-01-2004 | 15-01-2026 | 87 | [15](leyes/lgds.reformas.md) | 10 |
| [Ley General de los Derechos de Niñas, Niños y Adolescentes](leyes/lgdnna.md) | LGDNNA | 04-12-2014 | 15-01-2026 | 182 | [23](leyes/lgdnna.reformas.md) | 12 |
| [Ley General de Población](leyes/lgp.md) | LGP | 07-01-1974 | 16-07-2025 | 165 | [20](leyes/lgp.reformas.md) | 8 |
| [Ley General de Prestación de Servicios para la Atención, Cuidado y Desarrollo Integral Infantil](leyes/lgpsacdii.md) | LGPSACDII | 24-10-2011 | 01-04-2024 | 76 | [6](leyes/lgpsacdii.reformas.md) | 7 |
| [Ley General de Víctimas](leyes/lgv.md) | LGV | 09-01-2013 | 01-04-2024 | 203 | [8](leyes/lgv.reformas.md) | 8 |
| [Ley General en Materia de Desaparición Forzada de Personas, Desaparición Cometida por Particulares y del Sistema Nacional de Búsqueda de Personas](leyes/lgmdfp.md) | LGMDFP | 17-11-2017 | 16-07-2025 | 191 | [6](leyes/lgmdfp.reformas.md) | 5 |
| [Ley General para la Atención y Protección a Personas con la Condición del Espectro Autista](leyes/lgappcea.md) | LGAPPCEA | 30-04-2015 | sin reforma (act. 27-05-2016) | 18 | [0](leyes/lgappcea.reformas.md) | 1 |
| [Ley General para la Igualdad Sustantiva entre Mujeres y Hombres](leyes/lgimh.md) | LGIMH | 02-08-2006 | 15-01-2026 | 52 | [18](leyes/lgimh.reformas.md) | 14 |
| [Ley General para la Inclusión de las Personas con Discapacidad](leyes/lgipd.md) | LGIPD | 30-05-2011 | 14-06-2024 | 60 | [10](leyes/lgipd.reformas.md) | 6 |
| [Ley General para Prevenir, Investigar y Sancionar la Tortura y Otros Tratos o Penas Crueles, Inhumanos o Degradantes](leyes/lgpist.md) | LGPIST | 26-06-2017 | 28-04-2022 | 96 | [2](leyes/lgpist.reformas.md) | 3 |
| [Ley para el Diálogo, la Conciliación y la Paz Digna en Chiapas](leyes/ldcpdch.md) | LDCPDCH | 11-03-1995 | sin reforma | 13 | [0](leyes/ldcpdch.reformas.md) | 1 |
| [Ley para la Protección de Personas Defensoras de Derechos Humanos y Periodistas](leyes/lppddhp.md) | LPPDDHP | 25-06-2012 | 28-04-2022 | 67 | [3](leyes/lppddhp.reformas.md) | 4 |
| [Ley sobre Refugiados, Protección Complementaria y Asilo Político](leyes/lrpcap.md) | LRPCAP | 27-01-2011 | 18-02-2022 | 79 | [3](leyes/lrpcap.reformas.md) | 3 |

**Educación, ciencia y cultura**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Educación Militar del Ejército, Fuerza Aérea y Guardia Nacional](leyes/lemefam.md) | LEMEFAM | 23-12-2005 | 16-07-2025 | 52 | [4](leyes/lemefam.reformas.md) | 4 |
| [Ley de Educación Naval](leyes/len.md) | LEN | 12-03-2019 | 24-03-2023 | 24 | [1](leyes/len.reformas.md) | 2 |
| [Ley de Premios, Estímulos y Recompensas Civiles](leyes/lperc.md) | LPERC | 31-12-1975 | 01-04-2024 | 146 | [24](leyes/lperc.reformas.md) | 10 |
| [Ley Federal de Cine y el Audiovisual](leyes/lfca.md) | LFCA | 22-05-2026 | sin reforma | 68 | [0](leyes/lfca.reformas.md) | 1 |
| [Ley Federal sobre Monumentos y Zonas Arqueológicos, Artísticos e Históricos](leyes/lfmzaah.md) | LFMZAAH | 06-05-1972 | 14-11-2025 | 62 | [12](leyes/lfmzaah.reformas.md) | 5 |
| [Ley General de Cultura Física y Deporte](leyes/lgcfd.md) | LGCFD | 07-06-2013 | 14-11-2025 | 157 | [15](leyes/lgcfd.reformas.md) | 12 |
| [Ley General de Cultura y Derechos Culturales](leyes/lgcdc.md) | LGCDC | 19-06-2017 | 15-01-2026 | 42 | [7](leyes/lgcdc.reformas.md) | 5 |
| [Ley General de Educación](leyes/lge.md) | LGE | 30-09-2019 | 15-01-2026 | 183 | [5](leyes/lge.reformas.md) | 4 |
| [Ley General de Educación Superior](leyes/lges.md) | LGES | 20-04-2021 | sin reforma | 77 | [0](leyes/lges.reformas.md) | 1 |
| [Ley General del Sistema para la Carrera de las Maestras y los Maestros](leyes/lgscmm.md) | LGSCMM | 30-09-2019 | sin reforma | 107 | [0](leyes/lgscmm.reformas.md) | 1 |
| [Ley General en materia de Humanidades, Ciencias, Tecnologías e Innovación](leyes/lgmhcti.md) | LGMHCTI | 08-05-2023 | sin reforma | 100 | [0](leyes/lgmhcti.reformas.md) | 1 |
| [Ley Orgánica de la Universidad Autónoma Agraria Antonio Narro](leyes/louaaan.md) | LOUAAAN | 26-04-2006 | sin reforma | 26 | [0](leyes/louaaan.reformas.md) | 1 |
| [Ley Orgánica de la Universidad Autónoma Metropolitana](leyes/louam.md) | LOUAM | 17-12-1973 | sin reforma | 37 | [0](leyes/louam.reformas.md) | 1 |
| [Ley Orgánica de la Universidad Nacional Autónoma de México](leyes/lounam.md) | LOUNAM | 06-01-1945 | sin reforma | 18 | [0](leyes/lounam.reformas.md) | 1 |
| [Ley Orgánica del Instituto Nacional de Antropología e Historia](leyes/loinah.md) | LOINAH | 03-02-1939 | 17-12-2015 | 20 | [3](leyes/loinah.reformas.md) | 2 |
| [Ley Orgánica del Instituto Politécnico Nacional](leyes/loipn.md) | LOIPN | 29-12-1981 | sin reforma (act. 28-05-1982) | 34 | [0](leyes/loipn.reformas.md) | 1 |
| [Ley Orgánica del Seminario de Cultura Mexicana](leyes/loscm.md) | LOSCM | 31-12-1949 | 11-05-2022 | 16 | [1](leyes/loscm.reformas.md) | 2 |
| [Ley que crea el Instituto Nacional de Bellas Artes y Literatura](leyes/linbal.md) | LINBAL | 31-12-1946 | 17-12-2015 | 16 | [2](leyes/linbal.reformas.md) | 2 |
| [Ley que crea la Agencia Espacial Mexicana](leyes/laem.md) | LAEM | 30-07-2010 | sin reforma | 17 | [0](leyes/laem.reformas.md) | 1 |
| [Ley que crea la Universidad Autónoma Chapingo](leyes/luach.md) | LUACH | 30-12-1974 | 30-12-1977 | 16 | [1](leyes/luach.reformas.md) | 1 |
| [Ley que Crea la Universidad del Ejército y Fuerza Aérea](leyes/luefa.md) | LUEFA | 29-12-1975 | sin reforma | 7 | [0](leyes/luefa.reformas.md) | 1 |
| [Ley Reglamentaria del Artículo 3o. de la Constitución Política de los Estados Unidos Mexicanos, en materia de Mejora Continua de la Educación](leyes/lrart3_mmce.md) | LRART3 MMCE | 30-09-2019 | sin reforma | 68 | [0](leyes/lrart3_mmce.reformas.md) | 1 |
| [Ley sobre el Escudo, la Bandera y el Himno Nacionales](leyes/lebhn.md) | LEBHN | 08-02-1984 | 21-07-2025 | 70 | [25](leyes/lebhn.reformas.md) | 14 |

**Transporte, telecomunicaciones y territorio**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Aeropuertos](leyes/laero.md) | LAero | 22-12-1995 | 14-11-2025 | 109 | [10](leyes/laero.reformas.md) | 8 |
| [Ley de Aviación Civil](leyes/lac.md) | LAC | 12-05-1995 | 14-11-2025 | 154 | [14](leyes/lac.reformas.md) | 9 |
| [Ley de Caminos, Puentes y Autotransporte Federal](leyes/lcpaf.md) | LCPAF | 22-12-1993 | 14-11-2025 | 93 | [17](leyes/lcpaf.reformas.md) | 13 |
| [Ley de Navegación y Comercio Marítimos](leyes/lncm.md) | LNCM | 01-06-2006 | 14-11-2025 | 334 | [7](leyes/lncm.reformas.md) | 7 |
| [Ley de Protección del Espacio Aéreo Mexicano](leyes/lpeam.md) | LPEAM | 01-03-2023 | sin reforma | 26 | [0](leyes/lpeam.reformas.md) | 1 |
| [Ley de Puertos](leyes/lpue.md) | LPUE | 19-07-1993 | 07-12-2020 | 73 | [6](leyes/lpue.reformas.md) | 6 |
| [Ley de Vías Generales de Comunicación](leyes/lvgc.md) | LVGC | 19-02-1940 | 14-11-2025 | 593 | [51](leyes/lvgc.reformas.md) | 9 |
| [Ley del Servicio Postal Mexicano](leyes/lspm.md) | LSPM | 24-12-1986 | 19-01-2023 | 72 | [4](leyes/lspm.reformas.md) | 5 |
| [Ley del Sistema Público de Radiodifusión del Estado Mexicano](leyes/lsprem.md) | LSPREM | 14-07-2014 | 14-11-2025 | 32 | [5](leyes/lsprem.reformas.md) | 6 |
| [Ley en Materia de Telecomunicaciones y Radiodifusión](leyes/lmtr.md) | LMTR | 16-07-2025 | sin reforma | 299 | [0](leyes/lmtr.reformas.md) | 1 |
| [Ley General de Asentamientos Humanos, Ordenamiento Territorial y Desarrollo Urbano](leyes/lgahotdu.md) | LGAHOTDU | 28-11-2016 | 01-04-2024 | 119 | [5](leyes/lgahotdu.reformas.md) | 6 |
| [Ley General de Movilidad y Seguridad Vial](leyes/lgmsv.md) | LGMSV | 17-05-2022 | 29-12-2023 | 82 | [2](leyes/lgmsv.reformas.md) | 2 |
| [Ley Reglamentaria del artículo 6o., párrafo primero, de la Constitución Política de los Estados Unidos Mexicanos, en materia del Derecho de Réplica](leyes/lrart6_mdr.md) | LRART6 MDR | 04-11-2015 | 14-11-2025 | 42 | [3](leyes/lrart6_mdr.reformas.md) | 4 |
| [Ley Reglamentaria del Servicio Ferroviario](leyes/lrsf.md) | LRSF | 12-05-1995 | 14-11-2025 | 69 | [8](leyes/lrsf.reformas.md) | 8 |

**Seguridad, justicia penal y fuerzas armadas**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Código de Justicia Militar](leyes/cjm.md) | CJM | 31-08-1933 | 16-07-2025 | 954 | [14](leyes/cjm.reformas.md) | 7 |
| [Código Militar de Procedimientos Penales](leyes/cmpp.md) | CMPP | 16-05-2016 | 14-11-2025 | 452 | [4](leyes/cmpp.reformas.md) | 5 |
| [Ley de Ascensos de la Armada de México](leyes/laam.md) | LAAM | 25-06-2004 | 17-12-2025 | 57 | [6](leyes/laam.reformas.md) | 3 |
| [Ley de Ascensos y Recompensas del Ejército, Fuerza Aérea y Guardia Nacional](leyes/larefam.md) | LAREFAM | 30-10-2003 | 16-07-2025 | 78 | [10](leyes/larefam.reformas.md) | 9 |
| [Ley de Disciplina del Ejército, Fuerza Aérea y Guardia Nacional](leyes/ldefam.md) | LDEFAM | 15-03-1926 | 16-07-2025 | 57 | [5](leyes/ldefam.reformas.md) | 3 |
| [Ley de Disciplina para el Personal de la Armada de México](leyes/ldparm.md) | LDPARM | 13-12-2002 | sin reforma | 80 | [0](leyes/ldparm.reformas.md) | 1 |
| [Ley de la Fiscalía General de la República](leyes/lfgr.md) | LFGR | 20-05-2021 | 14-11-2025 | 101 | [2](leyes/lfgr.reformas.md) | 4 |
| [Ley de la Guardia Nacional](leyes/lgn.md) | LGN | 16-07-2025 | sin reforma | 96 | [0](leyes/lgn.reformas.md) | 1 |
| [Ley de la Policía Federal](leyes/lpf.md) | LPF | 01-06-2009 | 14-11-2025 | 55 | [3](leyes/lpf.reformas.md) | 5 |
| [Ley de Recompensas de la Armada de México](leyes/lram.md) | LRAM | 14-01-1985 | 22-11-2021 | 71 | [1](leyes/lram.reformas.md) | 2 |
| [Ley de Seguridad Interior](leyes/lsint.md) (**invalidada por la SCJN**) | LSINT | 21-12-2017 | sin reforma (act. 30-05-2019) | 34 | [0](leyes/lsint.reformas.md) | 2 |
| [Ley de Seguridad Nacional](leyes/lsn.md) | LSN | 31-01-2005 | 14-11-2025 | 76 | [5](leyes/lsn.reformas.md) | 5 |
| [Ley del Servicio Militar](leyes/lsm.md) | LSM | 11-09-1940 | 18-05-2022 | 65 | [9](leyes/lsm.reformas.md) | 5 |
| [Ley del Sistema Nacional de Investigación e Inteligencia en Materia de Seguridad Pública](leyes/lsniimsp.md) | LSNIIMSP | 16-07-2025 | sin reforma | 51 | [0](leyes/lsniimsp.reformas.md) | 1 |
| [Ley Federal contra la Delincuencia Organizada](leyes/lfcdo.md) | LFCDO | 07-11-1996 | 28-11-2025 | 57 | [19](leyes/lfcdo.reformas.md) | 17 |
| [Ley Federal de Armas de Fuego y Explosivos](leyes/lfafe.md) | LFAFE | 11-01-1972 | 29-05-2025 | 125 | [16](leyes/lfafe.reformas.md) | 5 |
| [Ley Federal de Seguridad Privada](leyes/lfsp.md) | LFSP | 06-07-2006 | 17-10-2011 | 50 | [3](leyes/lfsp.reformas.md) | 3 |
| [Ley General de Protección Civil](leyes/lgpc.md) | LGPC | 06-06-2012 | 21-12-2023 | 94 | [9](leyes/lgpc.reformas.md) | 9 |
| [Ley General del Sistema Nacional de Seguridad Pública](leyes/lgsnsp.md) | LGSNSP | 16-07-2025 | sin reforma | 147 | [0](leyes/lgsnsp.reformas.md) | 1 |
| [Ley General para la Prevención Social de la Violencia y la Delincuencia](leyes/lgpsvd.md) | LGPSVD | 24-01-2012 | 04-05-2021 | 30 | [1](leyes/lgpsvd.reformas.md) | 2 |
| [Ley General para Prevenir, Investigar y Sancionar los Delitos en Materia de Extorsión, Reglamentaria de la fracción XXI del artículo 73 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lgpisdme.md) | LGPISDME | 28-11-2025 | sin reforma | 43 | [0](leyes/lgpisdme.reformas.md) | 1 |
| [Ley General para Prevenir, Sancionar y Erradicar los Delitos en Materia de Trata de Personas y para la Protección y Asistencia a las Víctimas de estos Delitos](leyes/lgpsedmtp.md) | LGPSEDMTP | 14-06-2012 | 14-11-2025 | 126 | [6](leyes/lgpsedmtp.reformas.md) | 6 |
| [Ley General para Prevenir y Sancionar los Delitos en Materia de Secuestro, Reglamentaria de la fracción XXI del artículo 73 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lgpsdms.md) | LGPSDMS | 30-11-2010 | 20-05-2021 | 48 | [5](leyes/lgpsdms.reformas.md) | 5 |
| [Ley Nacional de Ejecución Penal](leyes/lnep.md) | LNEP | 16-06-2016 | 01-04-2024 | 207 | [1](leyes/lnep.reformas.md) | 3 |
| [Ley Nacional de Extinción de Dominio](leyes/lned.md) | LNED | 09-08-2019 | 28-11-2025 | 251 | [3](leyes/lned.reformas.md) | 4 |
| [Ley Nacional de Mecanismos Alternativos de Solución de Controversias en Materia Penal](leyes/lnmascmp.md) | LNMASCMP | 29-12-2014 | 01-04-2024 | 52 | [2](leyes/lnmascmp.reformas.md) | 3 |
| [Ley Nacional del Registro de Detenciones](leyes/lnrd.md) | LNRD | 27-05-2019 | sin reforma | 36 | [0](leyes/lnrd.reformas.md) | 1 |
| [Ley Nacional del Sistema Integral de Justicia Penal para Adolescentes](leyes/lnsijpa.md) | LNSIJPA | 16-06-2016 | 20-12-2022 | 266 | [2](leyes/lnsijpa.reformas.md) | 3 |
| [Ley Nacional sobre el Uso de la Fuerza](leyes/lnuf.md) | LNUF | 27-05-2019 | 24-01-2024 | 44 | [1](leyes/lnuf.reformas.md) | 3 |
| [Ley Orgánica de la Armada de México](leyes/loam.md) | LOAM | 07-11-2025 | sin reforma | 101 | [0](leyes/loam.reformas.md) | 1 |
| [Ley Orgánica del Ejército y Fuerza Aérea Mexicanos](leyes/loefam.md) | LOEFAM | 26-12-1986 | 16-07-2025 | 233 | [14](leyes/loefam.reformas.md) | 13 |
| [Ley para la Comprobación, Ajuste y Cómputo de Servicios de la Armada de México](leyes/lcacsam.md) | LCACSAM | 14-06-2004 | 12-06-2009 | 25 | [1](leyes/lcacsam.reformas.md) | 2 |
| [Ley para la Comprobación, Ajuste y Cómputo de Servicios en el Ejército y Fuerza Aérea Mexicanos](leyes/lcacsefam.md) | LCACSEFAM | 09-02-2006 | 03-05-2024 | 37 | [2](leyes/lcacsefam.reformas.md) | 3 |
| [Ordenanza General de la Armada](leyes/oga.md) | OGA | 08-01-1912 | 19-10-2000 | 1,868 | [2](leyes/oga.reformas.md) | 2 |

**Congreso, elecciones y relaciones exteriores**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Ley de Cooperación Internacional para el Desarrollo](leyes/lcid.md) | LCID | 06-04-2011 | 06-11-2020 | 42 | [2](leyes/lcid.reformas.md) | 3 |
| [Ley de Extradición Internacional](leyes/lei.md) | LEI | 29-12-1975 | 20-05-2021 | 38 | [5](leyes/lei.reformas.md) | 3 |
| [Ley del Servicio Exterior Mexicano](leyes/lsem.md) | LSEM | 04-01-1994 | 19-04-2018 | 86 | [6](leyes/lsem.reformas.md) | 4 |
| [Ley Federal de Consulta Popular](leyes/lfcpo.md) | LFCPO | 14-03-2014 | 19-05-2021 | 65 | [1](leyes/lfcpo.reformas.md) | 2 |
| [Ley Federal de Revocación de Mandato](leyes/lfrm.md) | LFRM | 14-09-2021 | sin reforma (act. 26-09-2022) | 61 | [0](leyes/lfrm.reformas.md) | 2 |
| [Ley General de Instituciones y Procedimientos Electorales](leyes/lgipe.md) | LGIPE | 23-05-2014 | 02-06-2026 | 542 | [7](leyes/lgipe.reformas.md) | 10 |
| [Ley General de los Medios de Impugnación en Materia Electoral](leyes/lgmime.md) (**invalidada por la SCJN**) | LGMIME | 02-03-2023 | sin reforma (act. 24-11-2023) | 70 | [0](leyes/lgmime.reformas.md) | 2 |
| [Ley General de Partidos Políticos](leyes/lgpp.md) | LGPP | 23-05-2014 | 02-03-2023 (act. 24-11-2023) | 97 | [3](leyes/lgpp.reformas.md) | 6 |
| [Ley General del Sistema de Medios de Impugnación en Materia Electoral](leyes/lgsmime.md) | LGSMIME | 22-11-1996 | 14-11-2025 | 118 | [9](leyes/lgsmime.reformas.md) | 9 |
| [Ley General en Materia de Delitos Electorales](leyes/lgmde.md) | LGMDE | 23-05-2014 | 20-05-2021 | 29 | [5](leyes/lgmde.reformas.md) | 5 |
| [Ley Orgánica del Centro Federal de Conciliación y Registro Laboral](leyes/locfcrl.md) | LOCFCRL | 06-01-2020 | sin reforma | 25 | [0](leyes/locfcrl.reformas.md) | 1 |
| [Ley Orgánica del Congreso General de los Estados Unidos Mexicanos](leyes/locg.md) | LOCG | 03-09-1999 | 07-07-2025 | 151 | [46](leyes/locg.reformas.md) | 3 |
| [Ley Reglamentaria de la Fracción V del Artículo 76 de la Constitución General de la República](leyes/lrfv_art76.md) | LRFV ART76 | 29-12-1978 | sin reforma | 15 | [0](leyes/lrfv_art76.reformas.md) | 1 |
| [Ley Reglamentaria de la fracción VI del artículo 76 de la Constitución Política de los Estados Unidos Mexicanos](leyes/lrart76_fracvi.md) | LRART76 FRACVI | 31-08-2007 | 14-11-2025 | 25 | [1](leyes/lrart76_fracvi.reformas.md) | 2 |
| [Ley Reglamentaria de la Fracción XVIII del Artículo 73 Constitucional, en lo que se Refiere a la Facultad del Congreso para Dictar Reglas para Determinar el Valor Relativo de la Moneda Extranjera](leyes/lrfxviii_art73.md) | LRFXVIII ART73 | 27-12-1982 | sin reforma | 2 | [0](leyes/lrfxviii_art73.reformas.md) | 1 |
| [Ley Sobre la Aprobación de Tratados Internacionales en Materia Económica](leyes/latime.md) | LATIME | 02-09-2004 | sin reforma | 14 | [0](leyes/latime.reformas.md) | 1 |
| [Ley sobre la Celebración de Tratados](leyes/lsct.md) | LSCT | 02-01-1992 | 14-11-2025 | 11 | [2](leyes/lsct.reformas.md) | 3 |
| [Reglamento de la Cámara de Diputados](leyes/reg_diputados.md) | REG DIPUTADOS | 24-12-2010 | 07-05-2025 | 323 | [39](leyes/reg_diputados.reformas.md) | 15 |
| [Reglamento del Senado de la República](leyes/reg_senado.md) | REG SENADO | 04-06-2010 | 06-12-2024 | 317 | [30](leyes/reg_senado.reformas.md) | 9 |
| [Reglamento para el Gobierno Interior del Congreso General de los Estados Unidos Mexicanos](leyes/rgic.md) | RGIC | 20-03-1934 | 24-12-2010 | 214 | [13](leyes/rgic.reformas.md) | 2 |

**Reglamentos de leyes federales**

| Ley | Abrev. | Publicación (DOF) | Última reforma (DOF) | Artículos | Decretos de reforma | Versiones en git |
|---|---|---|---|---:|---:|---:|
| [Reglamento de la Ley Aduanera](leyes/reg_ladua.md) | RLAdua | 20-04-2015 | 23-02-2026 | 282 | [1](leyes/reg_ladua.reformas.md) | 1 |
| [Reglamento de la Ley Agraria en Materia de Certificación de Derechos Ejidales y Titulación de Solares](leyes/reg_lagra_mcdets.md) | RLAgra MCDETS | 06-01-1993 | sin reforma | 68 | [0](leyes/reg_lagra_mcdets.reformas.md) | 1 |
| [Reglamento de la Ley Agraria en Materia de Ordenamiento de la Propiedad Rural](leyes/reg_lagra_mopr.md) | RLAgra MOPR | 28-11-2012 | sin reforma | 164 | [0](leyes/reg_lagra_mopr.reformas.md) | 1 |
| [Reglamento de la Ley Agraria para Fomentar la Organización y Desarrollo de la Mujer Campesina](leyes/reg_lagra_fodmc.md) | RLAgra FODMC | 08-05-1998 | sin reforma | 15 | [0](leyes/reg_lagra_fodmc.reformas.md) | 1 |
| [Reglamento de la Ley de Adquisiciones, Arrendamientos y Servicios del Sector Público](leyes/reg_laassp.md) | RLAASSP | 18-12-2025 | 27-03-2026 | 197 | [1](leyes/reg_laassp.reformas.md) | 1 |
| [Reglamento de la Ley de Aeropuertos](leyes/reg_laero.md) | RLAero | 17-02-2000 | 09-06-2026 | 191 | [6](leyes/reg_laero.reformas.md) | 1 |
| [Reglamento de la Ley de Aguas Nacionales](leyes/reg_lan.md) | RLAN | 12-01-1994 | 25-08-2014 | 202 | [4](leyes/reg_lan.reformas.md) | 1 |
| [Reglamento de la Ley de Ascensos de la Armada de México](leyes/reg_laam.md) | RLAAM | 09-11-2006 | 02-04-2026 | 144 | [4](leyes/reg_laam.reformas.md) | 1 |
| [Reglamento de la Ley de Ascensos y Recompensas del Ejército, Fuerza Aérea y Guardia Nacional](leyes/reg_larefagn.md) | RLAREFAGN | 19-07-2004 | 20-03-2026 | 153 | [6](leyes/reg_larefagn.reformas.md) | 1 |
| [Reglamento de la Ley de Asociaciones Público Privadas](leyes/reg_lapp.md) | RLAPP | 05-11-2012 | 20-02-2017 | 162 | [2](leyes/reg_lapp.reformas.md) | 1 |
| [Reglamento de la Ley de Asociaciones Religiosas y Culto Público](leyes/reg_larcp.md) | RLARCP | 06-11-2003 | 28-09-2012 | 50 | [1](leyes/reg_larcp.reformas.md) | 1 |
| [Reglamento de la Ley de Aviación Civil](leyes/reg_lac.md) | RLAC | 07-12-1998 | 31-05-2023 | 290 | [7](leyes/reg_lac.reformas.md) | 1 |
| [Reglamento de la Ley de Ayuda Alimentaria para los Trabajadores](leyes/reg_laat.md) | RLAAT | 04-06-2015 | sin reforma | 11 | [0](leyes/reg_laat.reformas.md) | 1 |
| [Reglamento de la Ley de Biocombustibles](leyes/reg_lbio.md) | RLBio | 03-10-2025 | sin reforma | 116 | [0](leyes/reg_lbio.reformas.md) | 1 |
| [Reglamento de la Ley de Bioseguridad de Organismos Genéticamente Modificados](leyes/reg_lbogm.md) | RLBOGM | 19-03-2008 | 06-03-2009 | 73 | [1](leyes/reg_lbogm.reformas.md) | 1 |
| [Reglamento de la Ley de Cámaras Empresariales y sus Confederaciones](leyes/reg_lcec.md) | RLCEC | 09-02-2012 | 13-02-2013 | 50 | [1](leyes/reg_lcec.reformas.md) | 1 |
| [Reglamento de la Ley de Comercio Exterior](leyes/reg_lce.md) | RLCE | 30-12-1993 | 22-05-2014 | 223 | [2](leyes/reg_lce.reformas.md) | 1 |
| [Reglamento de la Ley de Desarrollo Rural Sustentable en Materia de Organismos, Instancias de Representación, Sistemas y Servicios Especializados](leyes/reg_ldrs_moirsse.md) | RLDRS MOIRSSE | 05-10-2004 | sin reforma | 46 | [0](leyes/reg_ldrs_moirsse.reformas.md) | 1 |
| [Reglamento de la Ley de Educación Militar del Ejército, Fuerza Aérea y Guardia Nacional](leyes/reg_lemefagn.md) | RLEMEFAGN | 14-08-2006 | 20-03-2026 | 180 | [4](leyes/reg_lemefagn.reformas.md) | 1 |
| [Reglamento de la Ley de Educación Naval](leyes/reg_len.md) | RLEN | 27-01-2020 | sin reforma | 50 | [0](leyes/reg_len.reformas.md) | 1 |
| [Reglamento de la Ley de Energía para el Campo](leyes/reg_lecampo.md) | RLECampo | 04-12-2003 | sin reforma | 21 | [0](leyes/reg_lecampo.reformas.md) | 1 |
| [Reglamento de la Ley de Firma Electrónica Avanzada](leyes/reg_lfea.md) | RLFEA | 21-03-2014 | sin reforma | 27 | [0](leyes/reg_lfea.reformas.md) | 1 |
| [Reglamento de la Ley de Fomento para la Lectura y el Libro](leyes/reg_lfll.md) | RLFLL | 23-04-2010 | sin reforma | 32 | [0](leyes/reg_lfll.reformas.md) | 1 |
| [Reglamento de la Ley de Geotermia](leyes/reg_lgeo.md) | RLGeo | 03-10-2025 | sin reforma | 100 | [0](leyes/reg_lgeo.reformas.md) | 1 |
| [Reglamento de la Ley de Información Estadística y Geográfica](leyes/reg_lieg.md) | RLIEG | 03-11-1982 | 24-03-2004 | 92 | [1](leyes/reg_lieg.reformas.md) | 1 |
| [Reglamento de la Ley de Infraestructura de la Calidad](leyes/reg_lical.md) | RLICal | 04-09-2026 | sin reforma | 253 | [0](leyes/reg_lical.reformas.md) | 1 |
| [Reglamento de la Ley de Ingresos sobre Hidrocarburos](leyes/reg_lih.md) | RLIH | 31-10-2014 | 03-10-2025 | 36 | [2](leyes/reg_lih.reformas.md) | 1 |
| [Reglamento de la Ley de Inversión Extranjera y del Registro Nacional de Inversiones Extranjeras](leyes/reg_liernie.md) | RLIERNIE | 08-09-1998 | 17-08-2016 | 52 | [3](leyes/reg_liernie.reformas.md) | 1 |
| [Reglamento de la Ley de la Empresa Pública del Estado, Comisión Federal de Electricidad](leyes/reg_lepecfe.md) | RLEPECFE | 02-12-2025 | sin reforma (act. 29-12-2025) | 82 | [0](leyes/reg_lepecfe.reformas.md) | 1 |
| [Reglamento de la Ley de la Empresa Pública del Estado, Petróleos Mexicanos](leyes/reg_lepepm.md) | RLEPEPM | 03-12-2025 | sin reforma | 81 | [0](leyes/reg_lepepm.reformas.md) | 1 |
| [Reglamento de la Ley de la Guardia Nacional](leyes/reg_lgn.md) | RLGN | 29-06-2019 | 11-12-2020 | 260 | [1](leyes/reg_lgn.reformas.md) | 1 |
| [Reglamento de la Ley de la Policía Federal](leyes/reg_lpf.md) | RLPF | 17-05-2010 | 22-08-2014 | 226 | [1](leyes/reg_lpf.reformas.md) | 1 |
| [Reglamento de la Ley de los Sistemas de Ahorro para el Retiro](leyes/reg_lsar.md) | RLSAR | 24-08-2009 | 27-09-2024 | 162 | [2](leyes/reg_lsar.reformas.md) | 1 |
| [Reglamento de la Ley de Migración](leyes/reg_lmigra.md) | RLMigra | 28-09-2012 | 23-05-2014 | 262 | [2](leyes/reg_lmigra.reformas.md) | 1 |
| [Reglamento de la Ley de Nacionalidad](leyes/reg_lnac.md) | RLNac | 17-06-2009 | 25-11-2013 | 46 | [2](leyes/reg_lnac.reformas.md) | 1 |
| [Reglamento de la Ley de Navegación y Comercio Marítimos](leyes/reg_lncm.md) | RLNCM | 04-03-2015 | sin reforma | 696 | [0](leyes/reg_lncm.reformas.md) | 1 |
| [Reglamento de la Ley de Obras Públicas y Servicios Relacionados con las Mismas](leyes/reg_lopsrm.md) | RLOPSRM | 28-07-2010 | 24-02-2023 | 298 | [3](leyes/reg_lopsrm.reformas.md) | 1 |
| [Reglamento de la Ley de Organizaciones Ganaderas](leyes/reg_logan.md) | RLOGan | 24-12-1999 | sin reforma (act. 10-01-2000) | 114 | [0](leyes/reg_logan.reformas.md) | 1 |
| [Reglamento de la Ley de Pesca](leyes/reg_lpesca.md) | RLPesca | 29-09-1999 | 28-01-2004 | 165 | [1](leyes/reg_lpesca.reformas.md) | 1 |
| [Reglamento de la Ley de Planeación y Transición Energética](leyes/reg_lpte.md) | RLPTE | 03-10-2025 | sin reforma | 136 | [0](leyes/reg_lpte.reformas.md) | 1 |
| [Reglamento de la Ley de Productos Orgánicos](leyes/reg_lpo.md) | RLPO | 01-04-2010 | sin reforma (act. 08-04-2010) | 70 | [0](leyes/reg_lpo.reformas.md) | 1 |
| [Reglamento de la Ley de Protección del Espacio Aéreo Mexicano](leyes/reg_lpeam.md) | RLPEAM | 10-02-2026 | sin reforma | 70 | [0](leyes/reg_lpeam.reformas.md) | 1 |
| [Reglamento de la Ley de Puertos](leyes/reg_lpue.md) | RLPue | 16-12-2021 | sin reforma | 147 | [0](leyes/reg_lpue.reformas.md) | 1 |
| [Reglamento de la Ley de Tesorería de la Federación](leyes/reg_ltf.md) | RLTF | 30-06-2017 | sin reforma | 110 | [0](leyes/reg_ltf.reformas.md) | 1 |
| [Reglamento de la Ley del Impuesto al Valor Agregado](leyes/reg_liva.md) | RLIVA | 04-12-2006 | 25-09-2014 | 84 | [1](leyes/reg_liva.reformas.md) | 1 |
| [Reglamento de la Ley del Impuesto Especial sobre Producción y Servicios](leyes/reg_lieps.md) | RLIEPS | 04-12-2006 | sin reforma | 19 | [0](leyes/reg_lieps.reformas.md) | 1 |
| [Reglamento de la Ley del Impuesto sobre la Renta](leyes/reg_lisr.md) | RLISR | 08-10-2015 | 06-05-2016 | 313 | [1](leyes/reg_lisr.reformas.md) | 1 |
| [Reglamento de la Ley del Instituto de Seguridad Social para las Fuerzas Armadas Mexicanas](leyes/reg_lissfam.md) | RLISSFAM | 10-05-2013 | 20-03-2026 | 95 | [3](leyes/reg_lissfam.reformas.md) | 1 |
| [Reglamento de la Ley del Instituto del Fondo Nacional de la Vivienda para los Trabajadores en Materia de Transparencia y Acceso a la Información](leyes/reg_linfonavit_mtai.md) | RLInfonavit MTAI | 12-12-2005 | 24-02-2006 | 14 | [1](leyes/reg_linfonavit_mtai.reformas.md) | 1 |
| [Reglamento de la Ley del Instituto del Fondo Nacional para el Consumo de los Trabajadores](leyes/reg_lifnct.md) | RLIFNCT | 30-11-2006 | sin reforma | 37 | [0](leyes/reg_lifnct.reformas.md) | 1 |
| [Reglamento de la Ley del Registro Público Vehicular](leyes/reg_lrpv.md) | RLRPV | 05-12-2007 | sin reforma | 44 | [0](leyes/reg_lrpv.reformas.md) | 1 |
| [Reglamento de la Ley del Sector Eléctrico](leyes/reg_lse.md) | RLSE | 03-10-2025 | sin reforma | 306 | [0](leyes/reg_lse.reformas.md) | 1 |
| [Reglamento de la Ley del Sector Hidrocarburos](leyes/reg_lsh.md) | RLSH | 03-10-2025 | sin reforma | 336 | [0](leyes/reg_lsh.reformas.md) | 1 |
| [Reglamento de la Ley del Seguro Social, en materia de administración y enajenación de bienes adjudicados con motivo de la aplicación del procedimiento administrativo de ejecución](leyes/reg_lss_maeba.md) | RLSS MAEBA | 20-11-2012 | sin reforma | 58 | [0](leyes/reg_lss_maeba.reformas.md) | 1 |
| [Reglamento de la Ley del Seguro Social en Materia de Afiliación, Clasificación de Empresas, Recaudación y Fiscalización](leyes/reg_lss_macerf.md) | RLSS MACERF | 01-11-2002 | 15-07-2005 | 196 | [1](leyes/reg_lss_macerf.reformas.md) | 1 |
| [Reglamento de la Ley del Seguro Social para la constitución, inversión y uso para la operación de las Reservas Financieras y Actuariales y la Reserva General Financiera y Actuarial, así como para la determinación de los costos financieros que deberán reintegrarse a la Reserva de Operación para Contingencias y Financiamiento](leyes/reg_lss_rfargfa.md) | RLSS RFARGFA | 20-08-2013 | sin reforma | 18 | [0](leyes/reg_lss_rfargfa.reformas.md) | 1 |
| [Reglamento de la Ley del Servicio Exterior Mexicano](leyes/reg_lsem.md) | RLSEM | 28-04-2017 | 27-05-2025 | 186 | [3](leyes/reg_lsem.reformas.md) | 1 |
| [Reglamento de la Ley del Servicio Militar](leyes/reg_lsm.md) | RLSM | 10-11-1942 | 06-06-1947 | 255 | [3](leyes/reg_lsm.reformas.md) | 1 |
| [Reglamento de la Ley del Servicio Profesional de Carrera en la Administración Pública Federal](leyes/reg_lspcapf.md) | RLSPCAPF | 06-09-2007 | 04-01-2024 | 100 | [1](leyes/reg_lspcapf.reformas.md) | 1 |
| [Reglamento de la Ley del Servicio Público de Energía Eléctrica, en Materia de Aportaciones](leyes/reg_lspee_ma.md) | RLSPEE MA | 10-11-1998 | 16-12-2011 (act. 03-10-2025) | 63 | [1](leyes/reg_lspee_ma.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Archivos](leyes/reg_lfa.md) | RLFA | 13-05-2014 | sin reforma | 71 | [0](leyes/reg_lfa.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Armas de Fuego y Explosivos](leyes/reg_lfafe.md) | RLFAFE | 20-11-2026 | sin reforma | 129 | [0](leyes/reg_lfafe.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Cinematografía](leyes/reg_lfcine.md) | RLFCine | 29-03-2001 | sin reforma | 72 | [0](leyes/reg_lfcine.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Competencia Económica](leyes/reg_lfce.md) | RLFCE | 12-10-2007 | sin reforma | 72 | [0](leyes/reg_lfce.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Correduría Pública](leyes/reg_lfcp.md) | RLFCP | 04-06-1993 | 26-11-2012 | 86 | [1](leyes/reg_lfcp.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Fomento a las Actividades Realizadas por Organizaciones de la Sociedad Civil](leyes/reg_lffarosc.md) | RLFFAROSC | 07-06-2005 | sin reforma | 58 | [0](leyes/reg_lffarosc.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Juegos y Sorteos](leyes/reg_lfjs.md) | RLFJS | 17-09-2004 | 16-11-2023 | 158 | [3](leyes/reg_lfjs.reformas.md) | 1 |
| [Reglamento de la Ley Federal de las Entidades Paraestatales](leyes/reg_lfep.md) | RLFEP | 26-01-1990 | 23-11-2010 | 46 | [2](leyes/reg_lfep.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Presupuesto y Responsabilidad Hacendaria](leyes/reg_lfprh.md) | RLFPRH | 28-06-2006 | 08-08-2025 | 355 | [14](leyes/reg_lfprh.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Producción, Certificación y Comercio de Semillas](leyes/reg_lfpccs.md) | RLFPCCS | 02-09-2011 | sin reforma | 122 | [0](leyes/reg_lfpccs.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Protección a la Propiedad Industrial](leyes/reg_lfppi.md) | RLFPPI | 28-04-2026 | sin reforma | 202 | [0](leyes/reg_lfppi.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Protección al Consumidor](leyes/reg_lfpc.md) | RLFPC | 19-12-2019 | sin reforma | 100 | [0](leyes/reg_lfpc.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Protección de Datos Personales en Posesión de los Particulares](leyes/reg_lfpdppp.md) | RLFPDPPP | 21-12-2011 | sin reforma | 144 | [0](leyes/reg_lfpdppp.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Radio y Televisión, en Materia de Concesiones, Permisos y Contenido de las Transmisiones de Radio y Televisión](leyes/reg_lfrt_mcpctrt.md) | RLFRT MCPCTRT | 10-10-2002 | sin reforma | 54 | [0](leyes/reg_lfrt_mcpctrt.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Sanidad Animal](leyes/reg_lfsa.md) | RLFSA | 21-05-2012 | sin reforma | 373 | [0](leyes/reg_lfsa.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Sanidad Vegetal](leyes/reg_lfsv.md) | RLFSV | 15-07-2016 | sin reforma | 193 | [0](leyes/reg_lfsv.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Seguridad Privada](leyes/reg_lfsp.md) | RLFSP | 18-10-2011 | sin reforma | 77 | [0](leyes/reg_lfsp.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Telecomunicaciones y Radiodifusión en Materia de Capacidad Satelital como Reserva del Estado](leyes/reg_lftr_mcsre.md) | RLFTR MCSRE | 25-04-2024 | sin reforma | 28 | [0](leyes/reg_lftr_mcsre.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Transparencia y Acceso a la Información Pública Gubernamental](leyes/reg_lftaipg.md) | RLFTAIPG | 11-06-2003 | sin reforma | 95 | [0](leyes/reg_lftaipg.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Variedades Vegetales](leyes/reg_lfvv.md) | RLFVV | 24-09-1998 | sin reforma | 89 | [0](leyes/reg_lfvv.reformas.md) | 1 |
| [Reglamento de la Ley Federal de Zonas Económicas Especiales](leyes/reg_lfzee.md) | RLFZEE | 30-06-2016 | 29-09-2017 | 146 | [1](leyes/reg_lfzee.reformas.md) | 1 |
| [Reglamento de la Ley Federal del Derecho de Autor Nueva reforma](leyes/reg_lfda.md) | RLFDA | 22-05-1998 | 24-09-2026 | 196 | [2](leyes/reg_lfda.reformas.md) | 1 |
| [Reglamento de la Ley Federal para el Control de Precursores Químicos, Productos Químicos Esenciales y Máquinas para Elaborar Cápsulas, Tabletas y/o Comprimidos](leyes/reg_lfcprecquim.md) | RLFCPrecQuim | 15-09-1999 | sin reforma | 18 | [0](leyes/reg_lfcprecquim.reformas.md) | 1 |
| [Reglamento de la Ley Federal para la Administración y Enajenación de Bienes del Sector Público](leyes/reg_lfaebsp.md) | RLFAEBSP | 17-06-2003 | 29-11-2006 | 74 | [1](leyes/reg_lfaebsp.reformas.md) | 1 |
| [Reglamento de la Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita](leyes/reg_lfpiorpi.md) | RLFPIORPI | 16-08-2013 | 27-03-2026 | 70 | [1](leyes/reg_lfpiorpi.reformas.md) | 1 |
| [Reglamento de la Ley Federal Sobre Monumentos y Zonas Arqueológicas, Artísticos e Históricos](leyes/reg_lfmzaah.md) | RLFMZAAH | 08-12-1975 | 03-12-2020 | 56 | [3](leyes/reg_lfmzaah.reformas.md) | 1 |
| [Reglamento de la Ley General de Acceso de las Mujeres a una Vida Libre de Violencia](leyes/reg_lgamvlv.md) | RLGAMVLV | 11-03-2008 | 14-03-2014 | 72 | [2](leyes/reg_lgamvlv.reformas.md) | 1 |
| [Reglamento de la Ley General de Cambio Climático en Materia del Registro Nacional de Emisiones](leyes/reg_lgcc_mrne.md) | RLGCC MRNE | 28-10-2014 | sin reforma | 29 | [0](leyes/reg_lgcc_mrne.reformas.md) | 1 |
| [Reglamento de la Ley General de Cultura Física y Deporte](leyes/reg_lgcfd.md) | RLGCFD | 23-05-2014 | 01-04-2024 | 147 | [2](leyes/reg_lgcfd.reformas.md) | 1 |
| [Reglamento de la Ley General de Cultura y Derechos Culturales](leyes/reg_lgcdc.md) | RLGCDC | 29-11-2018 | sin reforma | 22 | [0](leyes/reg_lgcdc.reformas.md) | 1 |
| [Reglamento de la Ley General de Desarrollo Forestal Sustentable](leyes/reg_lgdfs.md) | RLGDFS | 09-12-2020 | 20-11-2025 | 234 | [1](leyes/reg_lgdfs.reformas.md) | 1 |
| [Reglamento de la Ley General de Desarrollo Social](leyes/reg_lgds.md) | RLGDS | 18-01-2006 | 28-08-2008 | 83 | [1](leyes/reg_lgds.reformas.md) | 1 |
| [Reglamento de la Ley General de la Infraestructura Física Educativa](leyes/reg_lgife.md) | RLGIFE | 05-07-2013 | sin reforma | 77 | [0](leyes/reg_lgife.reformas.md) | 1 |
| [Reglamento de la Ley General de los Derechos de Niñas, Niños y Adolescentes](leyes/reg_lgdnna.md) | RLGDNNA | 02-12-2015 | sin reforma | 114 | [0](leyes/reg_lgdnna.reformas.md) | 1 |
| [Reglamento de la Ley General de Población](leyes/reg_lgp.md) | RLGP | 14-04-2000 | 28-09-2012 | 240 | [3](leyes/reg_lgp.reformas.md) | 1 |
| [Reglamento de la Ley General de Prestación de Servicios para la Atención, Cuidado y Desarrollo Integral Infantil](leyes/reg_lgpsacdii.md) | RLGPSACDII | 22-08-2012 | 10-05-2016 | 66 | [1](leyes/reg_lgpsacdii.reformas.md) | 1 |
| [Reglamento de la Ley General de Protección Civil](leyes/reg_lgpc.md) | RLGPC | 13-05-2014 | 09-12-2015 | 114 | [1](leyes/reg_lgpc.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Control Sanitario de Actividades, Establecimientos, Productos y Servicios](leyes/reg_lgs_mcsaeps.md) | RLGS MCSAEPS | 18-01-1988 | 28-12-2004 | 1,356 | [3](leyes/reg_lgs_mcsaeps.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Control Sanitario de la Disposición de Órganos, Tejidos y Cadáveres de Seres Humanos](leyes/reg_lgs_mcsotcsh.md) | RLGS MCSOTCSH | 20-02-1985 | 26-03-2014 | 136 | [3](leyes/reg_lgs_mcsotcsh.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Control Sanitario para la Producción, Investigación y Uso Medicinal de la Cannabis y sus Derivados Farmacológicos](leyes/reg_lgs_mcspiumc.md) | RLGS MCSPIUMC | 12-01-2021 | sin reforma | 80 | [0](leyes/reg_lgs_mcspiumc.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Investigación para la Salud](leyes/reg_lgs_mis.md) | RLGS MIS | 06-01-1987 | 02-04-2014 | 143 | [1](leyes/reg_lgs_mis.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Prestación de Servicios de Atención Médica](leyes/reg_lgs_mpsam.md) | RLGS MPSAM | 14-05-1986 | 17-07-2018 | 310 | [6](leyes/reg_lgs_mpsam.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Publicidad](leyes/reg_lgs_mp.md) | RLGS MP | 04-05-2000 | 08-09-2022 | 116 | [5](leyes/reg_lgs_mp.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Sanidad Internacional](leyes/reg_lgs_msi.md) | RLGS MSI | 18-02-1985 | sin reforma (act. 10-07-1985) | 88 | [0](leyes/reg_lgs_msi.reformas.md) | 1 |
| [Reglamento de la Ley General de Salud en Materia de Trasplantes](leyes/reg_lgs_mt.md) | RLGS MT | 26-03-2014 | sin reforma | 89 | [0](leyes/reg_lgs_mt.reformas.md) | 1 |
| [Reglamento de la Ley General de Turismo](leyes/reg_lgt.md) | RLGT | 06-07-2015 | 25-11-2025 | 114 | [2](leyes/reg_lgt.reformas.md) | 1 |
| [Reglamento de la Ley General de Víctimas](leyes/reg_lgv.md) | RLGV | 28-11-2014 | sin reforma | 93 | [0](leyes/reg_lgv.reformas.md) | 1 |
| [Reglamento de la Ley General de Vida Silvestre](leyes/reg_lgvs.md) | RLGVS | 30-11-2006 | 09-05-2014 | 154 | [3](leyes/reg_lgvs.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Áreas Naturales Protegidas](leyes/reg_lgeepa_anp.md) | RLGEEPA ANP | 30-11-2000 | 21-05-2014 | 149 | [2](leyes/reg_lgeepa_anp.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Autorregulación y Auditorías Ambientales](leyes/reg_lgeepa_maaa.md) | RLGEEPA MAAA | 29-04-2010 | 31-10-2014 | 48 | [1](leyes/reg_lgeepa_maaa.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Evaluación del Impacto Ambiental](leyes/reg_lgeepa_meia.md) | RLGEEPA MEIA | 30-05-2000 | 31-10-2014 | 65 | [1](leyes/reg_lgeepa_meia.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Ordenamiento Ecológico](leyes/reg_lgeepa_moe.md) | RLGEEPA MOE | 08-08-2003 | 31-10-2014 | 79 | [2](leyes/reg_lgeepa_moe.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Prevención y Control de la Contaminación de la Atmósfera](leyes/reg_lgeepa_mpcca.md) | RLGEEPA MPCCA | 25-11-1988 | 31-10-2014 | 53 | [2](leyes/reg_lgeepa_mpcca.reformas.md) | 1 |
| [Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Registro de Emisiones y Transferencia de Contaminantes](leyes/reg_lgeepa_mretc.md) | RLGEEPA MRETC | 03-06-2004 | 31-10-2014 | 32 | [1](leyes/reg_lgeepa_mretc.reformas.md) | 1 |
| [Reglamento de la Ley General para el Control del Tabaco](leyes/reg_lgct.md) | RLGCT | 31-05-2009 | 16-12-2022 | 86 | [2](leyes/reg_lgct.reformas.md) | 1 |
| [Reglamento de la Ley General para la Atención y Protección a Personas con la Condición del Espectro Autista](leyes/reg_lgappcea.md) | RLGAPPCEA | 21-07-2016 | sin reforma | 34 | [0](leyes/reg_lgappcea.reformas.md) | 1 |
| [Reglamento de la Ley General para la Inclusión de las Personas con Discapacidad](leyes/reg_lgipd.md) | RLGIPD | 30-11-2012 | sin reforma | 93 | [0](leyes/reg_lgipd.reformas.md) | 1 |
| [Reglamento de la Ley General para la Prevención Social de la Violencia y la Delincuencia](leyes/reg_lgpsvd.md) | RLGPSVD | 19-09-2014 | sin reforma | 42 | [0](leyes/reg_lgpsvd.reformas.md) | 1 |
| [Reglamento de la Ley General para la Prevención y Gestión Integral de los Residuos](leyes/reg_lgpgir.md) | RLGPGIR | 30-11-2006 | 31-10-2014 | 164 | [1](leyes/reg_lgpgir.reformas.md) | 1 |
| [Reglamento de la Ley General para Prevenir, Sancionar y Erradicar los Delitos en Materia de Trata de Personas y para la Protección y Asistencia a las Víctimas de estos Delitos](leyes/reg_lgpsedmtp.md) | RLGPSEDMTP | 23-09-2013 | sin reforma | 86 | [0](leyes/reg_lgpsedmtp.reformas.md) | 1 |
| [Reglamento de la Ley Minera](leyes/reg_lmin.md) | RLMin | 12-10-2012 | 31-10-2014 (act. 11-12-2025) | 108 | [1](leyes/reg_lmin.reformas.md) | 1 |
| [Reglamento de la Ley Orgánica de la Procuraduría General de Justicia del Distrito Federal](leyes/reg_lopgjdf.md) | RLOPGJDF | 24-10-2011 | sin reforma | 137 | [0](leyes/reg_lopgjdf.reformas.md) | 1 |
| [Reglamento de la Ley Orgánica de la Procuraduría General de la República](leyes/reg_lopgr.md) | RLOPGR | 23-07-2012 | sin reforma (act. 21-09-2012) | 137 | [0](leyes/reg_lopgr.reformas.md) | 1 |
| [Reglamento de la Ley Orgánica del Instituto Nacional de Antropología e Historia](leyes/reg_loinah.md) | RLOINAH | 24-05-2021 | sin reforma | 57 | [0](leyes/reg_loinah.reformas.md) | 1 |
| [Reglamento de la Ley para el Desarrollo de la Competitividad de la Micro, Pequeña y Mediana Empresa](leyes/reg_ldcmpme.md) | RLDCMPME | 24-05-2006 | 24-05-2018 | 37 | [1](leyes/reg_ldcmpme.reformas.md) | 1 |
| [Reglamento de la Ley para el Fomento de la Inversión en Infraestructura Estratégica para el Desarrollo con Bienestar](leyes/reg_lfiiedb.md) | RLFIIEDB | 08-05-2026 | sin reforma | 320 | [0](leyes/reg_lfiiedb.reformas.md) | 1 |
| [Reglamento de la Ley para el Uso y Protección de la Denominación y del Emblema de la Cruz Roja](leyes/reg_lupdecr.md) | RLUPDECR | 25-03-2014 | sin reforma | 17 | [0](leyes/reg_lupdecr.reformas.md) | 1 |
| [Reglamento de la Ley para la Protección de Personas Defensoras de Derechos Humanos y Periodistas](leyes/reg_lppddhp.md) | RLPPDDHP | 30-11-2012 | sin reforma | 114 | [0](leyes/reg_lppddhp.reformas.md) | 1 |
| [Reglamento de la Ley que Crea el Fondo de Garantía y Fomento para la Agricultura, Ganadería y Avicultura](leyes/reg_lfgfaga.md) | RLFGFAGA | 06-05-1955 | 10-05-2007 | 25 | [2](leyes/reg_lfgfaga.reformas.md) | 1 |
| [Reglamento de la Ley que Declara Reservas Mineras Nacionales los Yacimientos de Uranio, Torio y las demás Substancias de las cuales se Obtengan Isótopos Hendibles que puedan Producir Energía Nuclear](leyes/reg_lrmineras.md) | RLRMineras | 17-01-1952 | sin reforma | 27 | [0](leyes/reg_lrmineras.reformas.md) | 1 |
| [Reglamento de la Ley Reglamentaria del Artículo 5o. Constitucional, Relativo al Ejercicio de las Profesiones en el Distrito Federal](leyes/reg_lrart5c.md) | RLRArt5C | 01-10-1945 | 05-04-2018 | 102 | [3](leyes/reg_lrart5c.reformas.md) | 1 |
| [Reglamento de la Ley sobre el Escudo, la Bandera y el Himno Nacionales](leyes/reg_lebhn.md) | RLEBHN | 09-09-2025 | sin reforma | 43 | [0](leyes/reg_lebhn.reformas.md) | 1 |
| [Reglamento de la Ley sobre Refugiados y Protección Complementaria](leyes/reg_lrpc.md) | RLRPC | 21-02-2012 | sin reforma | 96 | [0](leyes/reg_lrpc.reformas.md) | 1 |
| [Reglamento de los Artículos 121 y 122 de la Ley Federal del Trabajo](leyes/reg_art121_122_lft.md) | RArt121-122 LFT | 05-06-2014 | sin reforma | 29 | [0](leyes/reg_art121_122_lft.reformas.md) | 1 |
| [Reglamento del Artículo 122 de la Ley Federal de Protección al Consumidor](leyes/reg_lfpc_art122.md) | RLFPC Art122 | 27-08-1997 | sin reforma | 14 | [0](leyes/reg_lfpc_art122.reformas.md) | 1 |
| [Reglamento del Artículo 95 de la Ley Federal de Instituciones de Fianzas, para el Cobro de Fianzas Otorgadas a Favor de la Federación, del Distrito Federal, de los Estados y de los Municipios, Distintas de las que Garantizan Obligaciones Fiscales Federales a cargo de Terceros](leyes/reg_lfif_art95.md) | RLFIF Art95 | 15-01-1991 | sin reforma | 7 | [0](leyes/reg_lfif_art95.reformas.md) | 1 |
| [Reglamento del Código de Comercio en Materia de Prestadores de Servicios de Certificación](leyes/reg_ccomer_mpsc.md) | RCComer MPSC | 19-07-2004 | sin reforma | 29 | [0](leyes/reg_ccomer_mpsc.reformas.md) | 1 |
| [Reglamento del Código Fiscal de la Federación](leyes/reg_cff.md) | RCFF | 02-04-2014 | sin reforma | 113 | [0](leyes/reg_cff.reformas.md) | 1 |
<!-- leyes:table:end -->

«Última reforma» es el último decreto que cambió la ley. Si después la Cámara actualizó
cantidades, incorporó una sentencia o una fe de erratas, la fecha va entre paréntesis con «act.».

La lista vive en [`catalog.yml`](catalog.yml); agregar una ley es una línea.

## Qué dice el encabezado de cada ley

| Campo | Qué es |
|---|---|
| `published_dof` | Publicación original. |
| `last_reform_dof` | Fecha del texto: lo más reciente que recoge, sea reforma, sentencia, cantidades o fe de erratas. Es la fecha del commit de la versión. |
| `last_decree_dof` | Última reforma, sólo cuando es otra fecha. Vacío: nunca se ha reformado. |
| `in_force` | Desde cuándo rige el texto, si el transitorio da una fecha fija posterior a su publicación. |
| `deferred` | Lo mismo, cuando sólo se difieren algunos de los decretos de la versión. |
| `in_force_until` | Fin del ejercicio, en la Ley de Ingresos y el Presupuesto. |
| `status`, `status_since`, `status_note` | `invalidada`, `abrogada` o `nota`: lo que la Cámara anota sobre la ley completa, con sus palabras. |
| `history_since` | Fecha de la versión más antigua en git. |

**Publicado no es vigente.** Un plazo que hay que contar («a los ciento ochenta días
naturales») no se calcula aquí: léelo en los transitorios.

## De dónde sale la historia

LeyesBiblio sólo publica el texto *vigente* de cada ley. Pero el
[Internet Archive](https://web.archive.org/) ha guardado copias de esos mismos
archivos `.doc` desde 2006, con los tres esquemas de nombres que ha usado la
Cámara (`doc/125.doc`, luego `doc/125_120615.doc`, hoy `doc/LFT.doc`).
`leyes history` recupera los nombres antiguos a partir de copias archivadas
del índice, enlista cada captura con la API pública CDX, descarga una sola vez
cada archivo distinto, lee su encabezado *Última reforma publicada DOF
dd-mm-aaaa* y conserva una versión por fecha de reforma. Cada commit agrupa
las reformas publicadas entre dos copias archivadas de la fuente y lleva la
fecha de la más reciente. Las fechas son las de
la publicación en el DOF que refleja cada texto, no las de la captura: las
capturas más antiguas son de 2006 y algunas guardan textos reformados por última
vez años antes (la Ley Agraria capturada en 2006 no cambiaba desde 1993, así que
su historia empieza ahí).

La línea *Última reforma* no se mueve cuando la Cámara incorpora al texto una sentencia
de la SCJN o una fe de erratas. Por eso cada versión lleva la fecha más reciente que cita
su propio texto y, entre varias copias con la misma fecha, se usa la que no menciona nada
posterior. Una copia se descarta si su título o su publicación original no son los de la
ley: hay tres Leyes de Amnistía. `history_since`, en el encabezado de cada ley, es la
fecha de su versión más antigua.

<!-- history:start -->
Resultado: **1,795 versiones** en git. 245 de 322 leyes tienen más de una versión. Estas son las 40 con más; el detalle de todas está en [`data/historia/`](data/historia/).

| Ley | Versiones | Desde |
|---|---:|---|
| [CPEUM](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/cpeum.md) · Constitución Política de los Estados Unidos Mexicanos | 44 | 2006-04-07 |
| [CPF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/cpf.md) · Código Penal Federal | 37 | 2006-06-30 |
| [LGS](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgs.md) · Ley General de Salud | 37 | 2006-06-06 |
| [LOAPF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/loapf.md) · Ley Orgánica de la Administración Pública Federal | 30 | 2006-06-02 |
| [LFD](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfd.md) · Ley Federal de Derechos | 28 | 2006-02-03 |
| [CFF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/cff.md) · Código Fiscal de la Federación | 27 | 2006-05-12 |
| [LFPC](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfpc.md) · Ley Federal de Protección al Consumidor | 27 | 2006-06-06 |
| [LFISAN](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfisan.md) · Ley Federal del Impuesto sobre Automóviles Nuevos | 22 | 2006-12-27 |
| [LGEEPA](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgeepa.md) · Ley General del Equilibrio Ecológico y la Protección al Ambiente | 21 | 2006-05-23 |
| [CCom](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/ccom.md) · Código de Comercio | 20 | 2006-06-06 |
| [LIEPS](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lieps.md) · Ley del Impuesto Especial sobre Producción y Servicios | 19 | 2005-12-23 |
| [LSS](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lss.md) · Ley del Seguro Social | 18 | 2006-08-11 |
| [LFCDO](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfcdo.md) · Ley Federal contra la Delincuencia Organizada | 17 | 2004-12-21 |
| [LAdua](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/ladua.md) · Ley Aduanera | 16 | 2006-04-10 |
| [LFPRH](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfprh.md) · Ley Federal de Presupuesto y Responsabilidad Hacendaria | 16 | 2006-03-30 |
| [LGAMVLV](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgamvlv.md) · Ley General de Acceso de las Mujeres a una Vida Libre de Violencias | 15 | 2007-02-01 |
| [LGVS](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgvs.md) · Ley General de Vida Silvestre | 15 | 2006-06-26 |
| [REG DIPUTADOS](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/reg_diputados.md) · Reglamento de la Cámara de Diputados | 15 | 2014-09-08 |
| [CCF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/ccf.md) · Código Civil Federal | 14 | 2004-12-31 |
| [LEBHN](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lebhn.md) · Ley sobre el Escudo, la Bandera y el Himno Nacionales | 14 | 2007-10-20 |
| [LFT](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lft.md) · Ley Federal del Trabajo | 14 | 2006-01-17 |
| [LGIMH](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgimh.md) · Ley General para la Igualdad Sustantiva entre Mujeres y Hombres | 14 | 2006-08-02 |
| [LIC](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lic.md) · Ley de Instituciones de Crédito | 14 | 2006-07-18 |
| [LISSSTE](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lissste.md) · Ley del Instituto de Seguridad y Servicios Sociales de los Trabajadores del Estado | 14 | 2007-03-31 |
| [CNPP](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/cnpp.md) · Código Nacional de Procedimientos Penales | 13 | 2014-03-05 |
| [LCF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lcf.md) · Ley de Coordinación Fiscal | 13 | 2006-12-27 |
| [LCPAF](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lcpaf.md) · Ley de Caminos, Puentes y Autotransporte Federal | 13 | 2005-10-25 |
| [LGPGIR](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgpgir.md) · Ley General para la Prevención y Gestión Integral de los Residuos | 13 | 2006-05-22 |
| [LGT](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgt.md) · Ley General de Turismo | 13 | 2009-06-17 |
| [LMigra](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lmigra.md) · Ley de Migración | 13 | 2011-05-25 |
| [LOEFAM](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/loefam.md) · Ley Orgánica del Ejército y Fuerza Aérea Mexicanos | 13 | 1998-01-23 |
| [LFPED](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfped.md) · Ley Federal para Prevenir y Eliminar la Discriminación | 12 | 2003-06-11 |
| [LGCFD](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgcfd.md) · Ley General de Cultura Física y Deporte | 12 | 2013-06-07 |
| [LGDNNA](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lgdnna.md) · Ley General de los Derechos de Niñas, Niños y Adolescentes | 12 | 2014-12-04 |
| [LIFNVT](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lifnvt.md) · Ley del Instituto del Fondo Nacional de la Vivienda para los Trabajadores | 12 | 2005-06-01 |
| [LAmp](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lamp.md) · Ley de Amparo, Reglamentaria de los artículos 103 y 107 de la Constitución Política de los Estados Unidos Mexicanos | 11 | 2013-04-02 |
| [LAN](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lan.md) · Ley de Aguas Nacionales | 11 | 2004-04-29 |
| [LCNDH](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lcndh.md) · Ley de la Comisión Nacional de los Derechos Humanos | 11 | 2006-06-30 |
| [LFDA](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfda.md) · Ley Federal del Derecho de Autor | 11 | 2003-07-23 |
| [LFEP](https://github.com/BEG-lag/leyes-mx/commits/main/leyes/lfep.md) · Ley Federal de las Entidades Paraestatales | 11 | 2006-06-02 |
<!-- history:end -->

**Quién registra qué.** Todo commit que registra una versión de una ley lo
hace, como autor *y* como committer, `Diario Oficial (leyes-mx)
<dof@leyes-mx.invalid>`, con `GIT_AUTHOR_DATE` y `GIT_COMMITTER_DATE` a mediodía
(hora de la Ciudad de México) de la fecha de publicación en el DOF. Los
mensajes citan el título del decreto, su fecha en el DOF y la liga, además de la
fuente consolidada y la copia archivada (ver en Limitaciones los de la primera importación). La fusión que trajo la historia y las
actualizaciones de datos generados también son del bot, con sus fechas reales.
Los commits de herramientas, de documentación y de correcciones de la conversión son del
autor del proyecto, con sus fechas reales, y pueden tocar archivos de `leyes/`. Así la línea de tiempo jurídica vive
en `git log` y `git blame` sin atribuirle a una persona actividad con fecha
retroactiva.

**Cómo se unen las dos historias.** Las herramientas viven en `main` desde su
primer commit. La historia reconstruida de las leyes se construyó como una raíz
aparte (un commit por versión, de la más antigua a la más reciente, entre todas
las leyes) y se fusionó con `main`: primero 36 leyes y después las demás. Así, `git log -- leyes/cpeum.md`
recorre las reformas de la Constitución, `git log --first-parent` muestra cómo
se construyó el proyecto, sin reescribir nada.

## Limitaciones

Este repositorio copia el texto de la Cámara de Diputados tal como está, también cuando no
coincide con el Diario Oficial. El informe [Donde la Cámara no coincide con el Diario
Oficial](informes/camara-y-dof.md) reúne 24 artículos con el facsímil al lado: en el
artículo 2605 del Código Civil Federal, por ejemplo, desaparece un «no».

- **No oficial y derivado.** Los textos son las versiones consolidadas de la
  Cámara de Diputados, no el DOF. La consolidación puede tener errores; prevalece
  el DOF.
- **Historia parcial.** Sólo hay versiones antiguas donde el Internet Archive
  guardó el archivo. Cuando varias reformas caen entre dos capturas, un solo
  commit las agrupa y su mensaje lo dice. De las leyes expedidas en 2025, dos no empiezan
  en su publicación: la de la Comisión Nacional de Energía (26-12-2025) y la general de
  datos personales (14-11-2025).
- **Reformas recién publicadas.** La Cámara tarda días en consolidar una reforma. Las que ya
  están en el DOF y no en estos textos se anotan, artículo por artículo, en
  [`data/pendientes.yml`](data/pendientes.yml). Una ley nueva se toma del DOF mientras tanto,
  y su encabezado lo dice (`publisher`).
- **Sin leyes abrogadas.** Están las leyes que LeyesBiblio lista como vigentes. Las que ya
  se abrogaron (Ley de Hidrocarburos, Ley Federal de Telecomunicaciones y Radiodifusión...)
  no están, aunque todavía rijan casos anteriores.
- **Mensajes de la primera importación.** 156 commits, casi todos de las primeras 36
  leyes, citan mal sus decretos: 116 dicen que la Cámara no lista ninguno y sí lo lista.
  La fecha y el texto son correctos. La relación completa y corregida está en
  [`data/reformas/`](data/reformas/).
- **Dos versiones con texto posterior a su fecha.** La de la Ley General de
  Responsabilidades Administrativas del 27-12-2022 y la de la Ley General de Partidos
  Políticos del 02-03-2023 ya traen la sentencia de la SCJN publicada el 24-11-2023: no hay
  una copia archivada del `.doc` de esos días. Corregir la primera obligaría a reescribir la
  historia.
- **El índice y el archivo pueden no coincidir.** A veces la Cámara actualiza su índice
  antes que el archivo. La ley se vuelve a descargar todos los días hasta que el archivo
  tenga la fecha del índice (45 días como máximo), y mientras tanto el decreto ya aparece en
  su lista de reformas. [`data/en-espera.json`](data/), si existe, dice cuáles van atrás.
- **Peculiaridades de las versiones antiguas.** 28 versiones tienen anomalías de
  numeración que vienen de los archivos archivados: 13 Códigos de Comercio capturan el
  artículo 291 como `29l`, 10 versiones de la Ley del IEPS repiten el 26-A, a 4 de la Ley
  Federal de Derechos les faltan el 189 y el 251, y la copia de 2014 de la Ley Federal de
  Competencia Económica incluye artículos de otra ley. Entre los textos vigentes, al
  Reglamento de la Ley General de Salud en materia de sanidad internacional le falta el
  artículo 23 en la propia fuente. Los demás pasan `leyes validate --strict` sin excepción.
- **Una corrección de captura.** Algunos `.doc` escriben las fracciones con L minúscula:
  `lV.` en el artículo 539 de la LFT, o `l.`, `ll.` y `lll.` en la Ley Aduanera. El parser
  las normaliza al inicio de un párrafo, sólo si el resultado es un número romano válido y
  salvo que sigan a un inciso `k.`. Son 105 etiquetas en 15 textos, 71 de ellas en la Ley
  Aduanera.
- **Lo que Word no guarda en el texto.** Los símbolos insertados (Δ, α, ≤), las fracciones
  que Word numera solo y las viñetas se reconstruyen con las propiedades del documento. Las
  versiones anteriores a diciembre de 2026 se convirtieron sin eso: ahí un símbolo puede
  salir como «(», a una fracción puede faltarle su número y dos filas de una tabla pueden ir
  unidas.
- **Formato.** No se conservan negritas ni cursivas de Word (las notas
  editoriales van en cursivas a propósito); las tablas se conservan como tablas de
  Markdown. No se incluyen imágenes ni anexos escaneados, y algunas tablas y fórmulas de
  la ley son imágenes en el `.doc` (por ejemplo, la cuota social del artículo 168 de la
  LSS): en su lugar queda la marca `[Imagen en el documento original...]`. Casi todas
  ya están transcritas, ligadas a la huella de la imagen
  ([cómo](src/leyes_mx/transcripciones/README.md)). Falta transcribir ocho fórmulas del
  Reglamento de la Ley de Obras Públicas (artículos 191 a 206), dos tablas del de la Ley
  Minera, la fórmula del artículo 36 del de Ascensos y Recompensas, cuatro láminas del de
  Símbolos Patrios, la partitura del Himno Nacional, once anexos del Presupuesto 2026 y uno
  del Presupuesto 2027.
- **Alcance.** Leyes y códigos federales, y los reglamentos de esas leyes que publica
  la Cámara, éstos sólo con su texto vigente. No están los reglamentos interiores de las
  dependencias, las NOM, las leyes estatales ni la jurisprudencia. Se evaluó el portal de legislación de la SCJN y
  no se usó: está detrás de una protección contra bots y de formularios con
  sesión, y este proyecto no la rodea.
- **Transitorios.** Se conservan como texto con etiquetas en negritas y no como
  encabezados, para que el índice de cada archivo siga siendo legible.
- **Tamaño.** Los textos más grandes pesan entre 0.7 y 2.1 MB de Markdown (la tarifa de la
  LIGIE es el mayor).
  GitHub los muestra, pero si la vista enriquecida llega a agotar su tiempo,
  usa *Raw*, la [página de docs](docs/) o un clon local.

## Estructura del repositorio

```text
leyes/                  un archivo Markdown por ley + su línea de tiempo de reformas
data/reformas/          decretos de reforma por ley (JSON, de LeyesBiblio)
data/pendientes.yml     decretos ya publicados que los textos aún no incluyen
data/historia/          qué archivo archivado se volvió qué versión (JSON)
src/leyes_mx/           doc.py, parse.py, sources.py, wayback.py, history.py, cli.py ...
tests/                  pruebas con pytest (parser, fuentes, historia en git)
docs/                   página estática de índice (lista para GitHub Pages)
CHANGES.md              reformas recientes de todas las leyes
catalog.yml             la lista de leyes, por materia
```

## Cortesía con los servidores

El pipeline se identifica con un User-Agent genérico `leyes-mx/0.1` que apunta
a este repositorio, espera 3 segundos entre peticiones al mismo servidor (igual
para la Cámara de Diputados que para el Internet Archive), usa tiempos límite y
reintenta con espera exponencial. La revisión diaria descarga dos páginas de
índice; los archivos sólo se descargan para las leyes cuya fecha cambió o cuyo archivo va
atrás del índice (más una revisión completa por hash los lunes).

## Aviso

No oficial. Sólo el Diario Oficial de la Federación tiene validez oficial. No es
asesoría legal. Este proyecto no está afiliado a la Cámara de Diputados, al DOF
ni al Internet Archive.

## Licencia

Código: [MIT](LICENSE). Textos legales: excluidos de la protección del derecho
de autor por el artículo 14, fracción VIII, de la Ley Federal del Derecho de
Autor; lo que este proyecto agrega a los datos se dedica al dominio público
(CC0). Ver [DATA-LICENSE.md](DATA-LICENSE.md), que cita el artículo. Es la
lectura del autor, no asesoría legal.

## Autor

**Benjamín Esponda García**, abogado corporativo en la Ciudad de México
(energía, hidrocarburos y minería, cerca de ocho años de práctica) que construye
herramientas jurídicas con IA. Este repositorio es lo que un abogado quiere y
lo que un desarrollador puede mantener: la ley como datos, con su historia
intacta.

[pivotek.mx](https://pivotek.mx) · [Portafolio de IA](https://github.com/BEG-lag/portafolio-ia) · [@BEG-lag](https://github.com/BEG-lag)
