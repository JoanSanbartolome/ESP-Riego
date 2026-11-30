---
id: SPEC-0040
titulo: Colocación b4 en la PCB
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0040-colocacion-b4-en-la-pcb
requisitos: [FAB-07, FAB-08, AMB-02, MCU-02]
depende_de: []
creada: 2026-11-30
cerrada: 2026-11-30
validacion: VAL-0040-02
---

# SPEC-0040 · Colocación b4 en la PCB

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

La PCB de `hardware/v2` queda con la colocación b4 que el usuario aprobó sobre su imagen el 2026-11-30, con el contorno de 100 × 100 mm, los taladros M3, la isla y las ranuras del SHT40 en `Edge.Cuts` y la zona de U5 libre, lista para las reglas y el rutado (DEC-0019, punto 1).

## Alcance

- Incluye:
  - paso 1 (`ing-diseno`):
    - aplicar `docs/diseno/colocacion-b4.csv` a la PCB de `hardware/v2` (`colocar.py`), con su contorno y sus taladros;
    - dibujar en `Edge.Cuts` la isla del SHT40 (U13) y sus ranuras según `sensores.md` §6, con el puente por donde pasan I2C y la alimentación (`mcu.md` §12, fila I2C); ancho de ranura y radios dentro de las reglas de fresado de JLCPCB, con su página y fecha;
    - si la isla obliga a mover piezas, solo las imprescindibles, listadas en el parte con su desplazamiento, y la tabla `colocacion-b4.csv` al día;
    - comprobar que no hay nada dentro de la zona prohibida de U5 (la huella actual, 15 mm a cada lado);
    - imagen nueva `docs/diseno/colocacion-b4.png` con `vista.py placa`;
    - tras VAL-0040-01: un `.kicad_dru` con **solo** la regla que exime de `silk_clearance` al borde la serigrafía de J2, U5 y J10 (al ras por DEC-0016 y DEC-0017); el papel de la PCB en A3 para que el cajetín no pise la placa.
  - El coordinador, en la rama: FAB-08 y la fila «Tamaño» de `docs/02` §2 a 100 × 100 mm; `docs/02` §7 (D5 y D6) y `docs/03` (fase 4) según DEC-0019.
- Excluye:
  - clases de red, el resto del `.kicad_dru` y rutado (specs siguientes);
  - la zona de U5 de un solo lado con recorte de la placa (HDG Fig. 26) y el recorte que dependa de la caja (D5);
  - cambiar huellas, símbolos o el esquema;
  - la decisión de U5 sin rieles (pendiente del usuario; no cambia la colocación aprobada).

## Entradas

- `gestion/decisiones/VIGENTES.md` (filas de fabricación y colocación).
- `docs/diseno/estudio-coste.md` §8.3, §8.4, §8.8 y §8.10; `experimento-colocacion.md` (b4).
- `docs/diseno/sensores.md` §0 y §6; `mcu.md` §12 (fila I2C_SDA/SCL); `conectores.md` §5.
- `docs/diseno/colocacion-reglas.csv` (S01–S04, A01–A04).
- `herramientas/kicad/README.md`: `colocar.py`, `colocacion.py evaluar`, `vista.py`.

## Entregables

- PCB `hardware/v2/esp-riego.kicad_pcb` con b4, contorno, taladros e isla.
- `colocacion-b4.csv` (si cambia) y `colocacion-b4.png`.
- Salida de `evaluar` sobre la PCB en el parte.
- Parte `01-ing-diseno.md`.

## Criterios de aceptación

- [ ] Cada huella de `colocacion-b4.csv` está en la PCB en su posición, giro y cara, salvo las movidas por la isla, listadas con su desplazamiento.
- [ ] `colocacion.py evaluar` sobre `hardware/v2` da 0 obligatorias y no más de 57 objetivos.
- [ ] Contorno de 100 × 100 mm con 4 taladros M3 en las esquinas.
- [ ] La isla y las ranuras del SHT40 cumplen `sensores.md` §6 (cotas medidas en la PCB) y las reglas de fresado de JLCPCB citadas; el puente lleva las pistas que dice `mcu.md` §12.
- [ ] Ninguna huella ni pieza de cobre dentro de la zona prohibida de U5.
- [ ] FAB-08 y la fila «Tamaño» de `docs/02` dicen 100 × 100 mm; `docs/02` §7 y `docs/03` recogen DEC-0019.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 (sin conectar, aparte) y paridad 0.

## Plan de validación

Nivel **completo** (primer hito de layout; DEC-0005 y manual, paso 6).

- Se reproduce de forma independiente: `evaluar` sobre la PCB; las cotas de la isla, las ranuras y el puente frente a `sensores.md` §6 y a la página de JLCPCB; la zona de U5 frente a la HDG de Espressif; los taladros y el contorno.
- Por muestreo: posiciones de la tabla frente a la PCB (diez huellas, entre ellas U5, J2, J10 y U13); la imagen frente a la aprobada; los cambios de `docs/02` y `docs/03`.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-11-30 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-11-30 | coordinador | Abre la spec |  |  |  |  |
| 2026-11-30 | ing-diseno | b4 aplicada a la PCB, 100 × 100 mm, isla del SHT40 y contorno.py | 01-ing-diseno | 286904 | 111 | 32 |
| 2026-11-30 | ing-diseno | sensores.md con las decisiones del usuario sobre la isla y su serigrafía | 01-ing-diseno | 4846 | 4 | 0 |
| 2026-11-30 | coordinador | Usuario: acepta la isla de 7,2 × 11 mm y las referencias de U13 y C47 sobre ella | | | | |
| 2026-11-30 | ing-validacion | VAL-0040-01 — RECHAZADO | VAL-0040-01 | 189000 | 66 | 15 |
| 2026-11-30 | coordinador | Amplía el alcance tras VAL-0040-01 (01 y 02): regla de serigrafía al borde y papel A3 | VAL-0040-01 | | | |
| 2026-11-30 | ing-diseno | corrige VAL-0040-01 (01–03): regla de serigrafía al borde, papel A3 y sensores.md | 02-ing-diseno | 13320 | 9 | 2 |
| 2026-11-30 | ing-validacion | VAL-0040-02 — APROBADO_CON_OBSERVACIONES | VAL-0040-02 | 10426 | 5 | 1 |
| 2026-11-30 | coordinador | Cierra la spec | VAL-0040-02 (APROBADO_CON_OBSERVACIONES) |  |  |  |
