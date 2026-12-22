# Transcripciones

La Cámara de Diputados publica algunas tarifas, tablas y fórmulas como imagen dentro del
documento de Word. Aquí está el texto de las que ya se transcribieron, una por archivo.

```
---
imagen: 64654c2be6b5bbb1        # huella de la imagen; varias, separadas por comas
ley: lisr                       # leyes en las que aparece
lugar: Artículo 96, tarifa mensual
cotejo: cómo se comprobó
---
TARIFA MENSUAL
...
```

**La huella manda.** Es el inicio del SHA-256 de los bytes de la imagen, más el recorte si
el documento sólo muestra una parte. Si la Cámara cambia la imagen, la huella ya no
coincide, la transcripción deja de aplicarse y vuelve la marca «[Imagen en el documento
original: …]». Así una tarifa vieja nunca pasa por la nueva.

**En la ley** la transcripción queda entre `<!-- imagen:HUELLA -->` y `<!-- /imagen -->`,
con una nota visible. Quien compare versiones debe ignorar ese bloque: que hoy se pueda
leer la tabla no es una reforma.

**Una tabla dentro de un recuadro** de Word sale justo después del recuadro: Markdown no
admite una tabla dentro de otra. Los objetos vacíos del documento van en `en-blanco.md`
(`en_blanco: sí`) y no dejan marca.

**Faltan por transcribir** las de cuatro reglamentos (Obras Públicas, Ley Minera, Símbolos
Patrios y Ascensos y Recompensas) y las del Presupuesto 2026.

**Las que siguen con su marca,** a propósito: las ocho páginas de la partitura del Himno
Nacional (no son texto) y el anexo 23.5.2.A del Presupuesto 2027, donde una firma digital
tapa el último dígito de varias cantidades.

**Para agregar una:** transcribe la imagen, no la corrijas ni la completes; si algo no se
lee, no la agregues. Escapa `$` y `*` con `\`. Una imagen dentro de un párrafo o de una
celda sólo admite una línea. Cuando la tabla tenga aritmética propia (cuotas fijas,
columnas que crecen parejo), agrega la comprobación en `tests/test_images.py`.

No es una fuente oficial: ante cualquier duda vale la imagen publicada en el Diario Oficial
de la Federación.
