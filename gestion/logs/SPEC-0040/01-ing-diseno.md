---
spec: SPEC-0040
agente: ing-diseno
n: 01
fecha: 2026-11-30
estado: parcial
---

# SPEC-0040 · 01 · ing-diseno

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: b4 aplicada (197 huellas, ninguna movida frente a la tabla), contorno 100 × 100 mm, H1–H4 M3 en las esquinas, isla del SHT40 en `Edge.Cuts` y fuera la nota «CONTORNO PRELIMINAR 100 x 70» de Cmts.User. Huellas que cambian frente a `main`: C1–C52, D1–D17, F1, H1–H4, J1–J10, JP1, L1, Q1, R1–R79, SW1–SW8, TP1–TP5, U1–U18.
- `docs/diseno/colocacion-b4.csv`: solo referencias de serigrafía (`rx,ry,rgiro`). R77, U13, U16 y U17, por la isla; D4, D10, Q1, R27, R39, SW1–SW7, U2 y U18, 0,025–0,155 mm, para quitar los 18 `silk_overlap` (0,09–0,148 mm frente a 0,15) que ya traía b4. `colocacion-b4.png` nueva.
- `docs/diseno/sensores.md`: §6.5 con las cotas medidas, el cálculo térmico y las reglas de JLCPCB citadas; una línea en §0.
- `herramientas/kicad/contorno.py` (nueva: `ranura` y `medir`); `colocar.py`: la fila `PLACA` acepta un contorno con ranuras (con la misma caja no lo toca; con otra, cada punto conserva su distancia al borde más cercano). README al día.

## Decisiones y desviaciones

- Isla de **7,2 × 11,0 mm** (pedido: ≈ 10 × 12; mín. 6 × 8): la cierran J2 por arriba, U17 por abajo y la columna R75–R78 por la derecha. Ranura de 1,2 mm, puente de 3,0 × 6,3 mm **hacia abajo, junto al borde** (los otros lados no tienen sitio). f = 0,36 (0,29 con 10 × 12). Detalle y fuentes: `sensores.md` §6.5.
- JLCPCB, «PCB Capabilities» (consultado 2026-11-30): ranura no metalizada ≥ 1,0 mm, tolerancia ± 0,2 mm, sin esquinas vivas; cobre a la ranura ≥ 0,2 (manda FAB-02: 0,5).

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 11 avisos (0 errores; 448 sin conectar), paridad 0. Los 11 son `silk_edge_clearance` de la serigrafía de las huellas de J2, U5 y J10, al ras por DEC-0016/0017; la isla añade 0.
- `colocacion.py evaluar hardware/v2 docs/diseno/colocacion-b4.csv`: 0 obligatorias, 57 objetivos, PUNTOS 6151, serigrafía sin fallos (como b4 sin isla).
- `contorno.py medir hardware/v2`: aire más estrecho 1,20 mm; cuello 3,00 mm; isla x 100–107,2, y 128,6–…
- Zona de U5 (21 × 48 mm, F.Cu y B.Cu): ninguna huella, pad ni cobre dentro (pcbnew; `evaluar` da 0).
- Checklist de layout `[juicio]`: l. 23, la isla está a 12,3 mm de la zona de U5 (objetivo 15, S04 ya incumplido en b4) y sin el área de regla; l. 46, faltan los textos de FAB-09 (rutado y serigrafía).

## Para validación

- Fragmento de prueba `Contorno` (5 casos, pasan): `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\s40_test_contorno.py`; se corre con `s40_correr_test.py` de la misma carpeta.

## Pendiente

- DRC 0: los 11 `silk_edge_clearance` de J2, U5 y J10 no se quitan sin tocar sus huellas (fuera de alcance). Propuesta: una regla en el `.kicad_dru` de la spec siguiente que exima la serigrafía de esas tres huellas, o recortar su serigrafía en la librería.
- `test_kicad.py` (fuera de mi zona): 6 casos dependen de la PCB anterior y fallan con la nueva (`Colocacion.test_cinco_fallos`, `test_extraer`; `ColocacionCriterios.test_placa_y_taladros`, `test_referencias_y_vuelta`, `test_seis_fallos`; `Verificar.test_zona_sin_rellenar`). Con la PCB de `c362082` en la copia pasan los 6 (`s40_correr_antes.py`): fijarlos a ese commit, como `v2_j10_vertical()`. Añadir la clase `Contorno` y `"contorno"` a `HERRAMIENTAS`.
- Spec de reglas: área de regla en F.Cu y B.Cu sobre la isla y el puente (sin relleno ni vías).
- Corrección (usuario, 2026-11-30): isla de 7,2 × 11,0 mm aceptada sin mover J2, U17 ni R75–R78, y referencias de U13 y C47 y marca del pin 1 de U13 sobre la isla (T11/T13): recogido en `sensores.md` §0 (fila de la isla y «U13 (orientación)») y §6.5; la PCB no cambia.
