# Experimento de colocación en texto (SPEC-0037, M10)

Pregunta (usuario, 2026-11-19): ¿qué cuesta menos en tokens para iterar la colocación, KiCad con imágenes o una herramienta en texto? El coste de desarrollar la herramienta no cuenta.

## Brazos

- **B (texto):** `colocacion.py evaluar` sobre el CSV de `colocar.py`. Informe de ≤ 30 líneas y una sola imagen al final (`vista.py placa`).
- **A (imágenes):** no se hizo. El usuario decidió el 2026-11-19 «probar con una herramienta en texto», en vista del paso 2. La estimación de abajo es la cota del brazo A.

## Resultados (registro de la spec y auditoría)

| Paso | Qué | Tokens | Acciones | Min | Iteraciones | Resultado de `evaluar` |
|---|---|---|---|---|---|---|
| 1 | Herramienta (`extraer`, `evaluar`) y 65 reglas | 296 093 | 86 | 26 | — | — |
| 2 | Brazo B, 100 × 70 (hasta SPEC-0037) | 173 296 | 25 | 18 | 6 | 0 incumplimientos con las 65 reglas |
| 3 | Criterios de DEC-0016 en la herramienta | 329 532 | 109 | 47 | — | — |
| 4 | Brazo B', tamaño variable | 305 463 | 83 | 51 | 25 | 100 × 100, 0 obligatorias, 46 objetivos |
| 5 | J2 y U5 al ras; 116 reglas (dos tandas) | 517 342 | 148 | 91 | 23 | 0 obligatorias, 61 objetivos |
| 6 | Estudio de coste y J10 horizontal | 375 851 | 127 | 35 | 10 | 0 obligatorias, 58 objetivos (hasta SPEC-0037; 57 con `hardware/v2` de SPEC-0038) |

Colocaciones de cada paso: b (paso 2) en el commit `abbcc5e`, b2 (paso 4) en `80a7b8f` y b3 (paso 5) en `36b804c`, como `docs/diseno/colocacion-bN.csv` y `.png` (`git show <commit>:<ruta>`); b4 (paso 6), en `colocacion-b4.csv`.

**v3.0 (SPEC-0044, DEC-0023):** b4 sin el canal 6 da 0 obligatorias y 52 objetivos (PUNTOS 5620). La propuesta b5 (`colocacion-b5.csv` y `.png`) lleva la cadena de entrada J1 → F1 → Q1 → D2 al hueco del borde inferior, separa U10 y U11 y acerca R3, R5 y C46: 0 obligatorias, 46 objetivos, PUNTOS 5023. Se aplica a `hardware/v2` cuando el usuario aprueba la imagen. Aprobada el 2026-12-02 y aplicada en el paso 2 junto con DEC-0024: U5 2,55 mm hacia dentro (antena a 2,7 mm del borde) y 35 piezas recolocadas a su alrededor (parte `02-ing-diseno`): 0 obligatorias, 41 objetivos, PUNTOS 4519 con las reglas A01 (2,5–3,0 mm) y R01 (solo U5) nuevas. `colocacion-b5.csv` y `.png` son ya la colocación aplicada.

Solo de colocar (pasos 2, 4 y 6, contando lo que en el paso 5 corresponde a recolocar):
- en los pasos 2 y 4, unos 7–12 k tokens por iteración;
- cada iteración en texto lee un informe de ≤ 30 líneas, menos de 1 k tokens;
- una imagen de la placa a 2000 px ronda los 5 k tokens de entrada, sin contar el contexto que se acumula entre una imagen y la siguiente.

## Cota del brazo A

Con una imagen por iteración y las mismas 25 iteraciones del paso 4, solo las imágenes suman ≈ 125 k tokens de entrada, y cada una se arrastra en el contexto de las siguientes. Además, la imagen no mide lo que sí comprueba `evaluar`: patios a 0,05 mm, serigrafía de 1,0 mm, anillos de cobre (U10 330/330 mm²), longitud sin rutar y rieles. Esas comprobaciones exigirían mediciones aparte con el MCP. En el paso 2, la imagen sí enseñó lo que las reglas no medían (serigrafía, pasillos, desacoplos). Por eso se sigue haciendo una imagen al final de cada colocación.

## Recomendación para la fase 4

- Iterar en texto con `colocacion.py` y una imagen al final, para que el usuario apruebe. Lo que la imagen enseñe se convierte en regla, como se hizo en los pasos 3 y 5.
- El rutado y la cara inferior no se pueden comprobar en texto (la regla `corte` es una estimación en línea recta): van a KiCad, con DRC.
- Las reglas de `colocacion-reglas.csv` que citan JLCPCB pasan a `.kicad_dru` y a la tabla de restricciones (DEC-0016, consecuencias).
