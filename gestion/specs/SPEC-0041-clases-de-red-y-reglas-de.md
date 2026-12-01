---
id: SPEC-0041
titulo: Clases de red y reglas de diseño
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0041-clases-de-red-y-reglas-de
requisitos: [FAB-02, FAB-03, KIC-04, MCU-02, AMB-02, REL-05]
depende_de: []
creada: 2026-11-30
cerrada: 2026-12-01
validacion: VAL-0041-02
---

# SPEC-0041 · Clases de red y reglas de diseño

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

El proyecto `hardware/v2` tiene las clases de red, sus asignaciones y las reglas del `.kicad_dru` que pide el rutado (DEC-0019, punto 2), sacadas de las tablas de restricciones de cada bloque y de las reglas de JLCPCB, y una tabla única `docs/diseno/restricciones.csv` contra la que `restricciones.py` y `comprobar.py` miden la PCB.

## Alcance

- Incluye (paso 1, `ing-diseno`):
  - clases `Default`, `Power`, `Power_In` y `Salidas` (FAB-03) en el `.kicad_pro`, con ancho, separación y vía; asignación de redes por patrón, coherente con las clases que ya usa `docs/diseno/colocacion-reglas.csv`;
  - reglas generales del tablero con FAB-02 (pista y separación ≥ 0,2 mm, vía 0,3 / 0,6 mm, cobre a borde ≥ 0,5 mm) y la clase estándar de 2 capas de JLCPCB, con página y fecha (DEC-0016);
  - `.kicad_dru`, partiendo del que existe y **conservando** su regla de serigrafía al borde de J2, U5 y J10: separación de `Salidas` ≥ 1 mm y ≥ 0,6 mm junto a los pads del *high-side*, su R_OL y su C_OUT (DEC-0008); la separación por tensión de `Power_In`; lo que pidan las tablas de cada bloque que el DRC pueda comprobar;
  - áreas de regla (*keepout*): la zona de la antena de U5 en todas las capas (MCU-02, la de la huella actual); la isla del SHT40 y su puente en F.Cu y B.Cu, sin relleno ni vías, hasta y = 146,5 (AMB-02; VAL-0040-01-05);
  - revisar si la regla de serigrafía al borde debe limitarse al contorno exterior y no a la ranura de la isla junto a J2 (VAL-0040-02);
  - `docs/diseno/restricciones.csv`, con las filas de `alimentacion.md` §8, `salidas.md` §11, `mcu.md` §12, `sensores.md` §6 y `conectores.md` §5, cada una con su origen.
- Excluye:
  - rutado, pistas, vías y zonas de cobre (planos de GND);
  - el diseño térmico y la elección de 1 oz o 2 oz (spec de rutado, DEC-0019);
  - mover huellas o cambiar el contorno;
  - la zona de U5 de un solo lado con recorte (D5).

## Entradas

- `gestion/decisiones/VIGENTES.md` (fabricación y colocación); `docs/02-especificaciones-v2.md`: FAB-02, FAB-03, KIC-04, MCU-02, AMB-02, REL-05.
- Restricciones por bloque: `alimentacion.md` §8, `salidas.md` §11, `mcu.md` §12, `sensores.md` §6 (y §6.5), `conectores.md` §5.
- `gestion/informes/VAL-0040-01.md` (hallazgo 05) y `VAL-0040-02.md` (observación de la regla de serigrafía).
- `docs/diseno/colocacion-reglas.csv` (clases de red de las reglas).
- `herramientas/kicad/README.md`: `restricciones.py`, `comprobar.py`, `verificar.py`.

## Entregables

- `hardware/v2/esp-riego.kicad_pro` (clases y asignaciones) y `esp-riego.kicad_dru`; reglas del tablero en la PCB si viven allí.
- `docs/diseno/restricciones.csv`.
- Parte `01-ing-diseno.md` con la tabla de clases (o la ruta donde está) y la salida de `restricciones.py`.

## Criterios de aceptación

- [ ] Las cuatro clases de FAB-03 existen con los anchos de las tablas de bloque (citadas), y cada red de la netlist cae en la clase que dicen esas tablas; las que no se citan, en `Default`.
- [ ] Las reglas del tablero cumplen FAB-02 y no son más laxas que la clase estándar de JLCPCB (página y fecha).
- [ ] El `.kicad_dru` tiene la separación de `Salidas` de FAB-03 y DEC-0008 y conserva la regla de serigrafía al borde; cada regla lleva un comentario con su origen.
- [ ] Áreas de regla: la de la antena de U5 en todas las capas y la de la isla y el puente en F.Cu y B.Cu, medidas en la PCB.
- [ ] Una prueba en una copia demuestra que cada regla del `.kicad_dru` dispara: una pista de `Salidas` a 0,8 mm de otra red da un error y a 1,0 mm no; una vía en la isla da un error.
- [ ] `restricciones.py hardware/v2 docs/diseno/restricciones.csv` corre sin errores de lectura y da la lista de redes sin rutar.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 (sin conectar, aparte) y paridad 0.

## Plan de validación

Nivel **completo** (reglas que van a cobre; DEC-0005).

- Se reproduce de forma independiente: la asignación de clases red a red frente a las tablas de bloque; las pruebas de disparo de las reglas en una copia; las cotas de las áreas de regla; los valores de FAB-02 y de JLCPCB.
- Por muestreo: las filas de `restricciones.csv` frente a su origen (una por bloque) y los comentarios del `.kicad_dru`.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-11-30 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-11-30 | coordinador | Abre la spec |  |  |  |  |
| 2026-11-30 | ing-diseno | clases de red, reglas del tablero, .kicad_dru, áreas de regla y restricciones.csv | 01-ing-diseno | 305210 | 89 | 33 |
| 2026-11-30 | ing-validacion | VAL-0041-01 — RECHAZADO | VAL-0041-01 | 249896 | 67 | 19 |
| 2026-12-01 | ing-diseno | corrige VAL-0041-01 (01–04): excepciones solo en pads, Q1_G, U2_BOOT y U2_SW a 0,6 mm, fuentes de JLCPCB y fila USB | 02-ing-diseno | 78088 | 43 | 22 |
| 2026-12-01 | ing-validacion | VAL-0041-02 — APROBADO | VAL-0041-02 | 33955 | 19 | 7 |
| 2026-12-01 | coordinador | Cierra la spec | VAL-0041-02 (APROBADO) |  |  |  |
