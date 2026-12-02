---
id: SPEC-0044
titulo: v3.0: quitar el canal 6
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0044-v3-0-quitar-el-canal-6
requisitos: [REL-01, REL-05, REL-06, REL-09, EXP-03, FAB-07, MCU-05, MCU-02]
depende_de: []
creada: 2026-12-02
cerrada: 2026-12-02
validacion: VAL-0044-01
---

# SPEC-0044 · v3.0: quitar el canal 6

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

`hardware/v2` pasa a la placa **v3.0 con 5 salidas** (DEC-0023): sin el canal 6 en el esquema, la PCB y la documentación de diseño, con la colocación adaptada y aprobada por el usuario sobre su imagen, y con ERC, DRC y paridad a 0.

## Alcance

- Incluye:
  - paso 1 (`ing-diseno`):
    - quitar el canal 6 del esquema: su instancia de la subhoja «Canal» (BTT, R_OL, C_OUT, R_SENSE, R_IN, R_DEN, LED y su R, rueda libre), el borne J9, el pulsador SW8, y en MCU sus R_PD, R_IS y C_IS y las etiquetas de IN6, IS6 y BTN6; los GPIO que quedan libres, marcados sin conectar; la entrada de U18 que queda libre, según su datasheet; referencias sin reanotar el resto (se conservan las de los canales 1–5);
    - cajetín y serigrafía de versión a «v3.0» (FAB-09);
    - `salidas.md`, `mcu.md` (tabla de GPIO), `conectores.md` (borde inferior con 4 polos), `sensores.md` si cita el canal 6, `restricciones.csv`, `colocacion-reglas.csv` y `reglas-disparo.json`, sin referencias al canal 6;
    - sincronizar la PCB (`sincronizar.py`): se borran las huellas del canal 6 y el resto no se mueve;
    - proponer en `docs/diseno/colocacion-b5.csv` la colocación de la v3.0: b4 sin el canal 6, aprovechando el hueco del borde inferior junto a la entrada (E01, E04, E05 de `estudio-coste.md` §8.3) y para el cobre de U10 y U11; `evaluar` en una copia y su imagen `colocacion-b5.png`. **No se aplica a `hardware/v2` hasta que el usuario apruebe la imagen.**
  - paso 2 (`ing-diseno`): aplicar b5 a la PCB, aprobada por el usuario el 2026-12-02, y, en la misma colocación, mover **U5 hacia dentro** (DEC-0024):
    - el cuerpo de U5, con la antena, queda a 2,5–3,0 mm del borde lateral; se recolocan solo las piezas que lo necesiten, y se dice cuáles en el parte;
    - el área de regla «Antena U5» se mueve con el módulo y llega hasta el borde, sin cobre en todas las capas;
    - se actualizan A01 y las notas de A03 y A06 en `colocacion-reglas.csv`, `mcu.md` (§0, §3, §12, §13 y §14, donde se anota que se aparta de la HDG §1.4.7) y `estudio-coste.md` §7 (los rieles ya no se preguntan);
    - se comprueba que ninguna pieza montada por JLCPCB queda a < 2,5 mm del borde (salen del montaje J2, los THT y J10);
    - si mover U5 rompe una regla obligatoria o crea un problema de fabricación, el paso se entrega `parcial`, con b5 aplicada sin mover U5, y el motivo va en PENDIENTE;
    - la imagen final, `colocacion-b5.png`, se rehace con la PCB aplicada.
  - El coordinador: VIGENTES (subhoja «Canal» ×5, rueda libre D12–D16, DEN a los 5 BTT; VAL-0043-01-05) y las pruebas de `herramientas/pruebas/` que dependan del número de canales.
- Excluye: la alimentación y la entrada (DEC-0023); el `.kicad_dru` salvo las condiciones que nombran piezas del canal 6; el rutado; la BOM y el coste (spec siguiente).

## Entradas

- `gestion/decisiones/DEC-0023-v3-cinco-salidas.md`, `DEC-0024-u5-a-2-5-mm-del-borde.md`; `VIGENTES.md`; `docs/02` v0.11 (REL-01, REL-05, REL-06, REL-09, EXP-03, FAB-07, MCU-05).
- `docs/diseno/salidas.md`, `mcu.md` (§3 y tabla de GPIO), `conectores.md`, `estudio-coste.md` §8.3, `experimento-colocacion.md`.
- `herramientas/kicad/README.md`: `hoja.py`, `sincronizar.py`, `campos.py`, `colocar.py`, `colocacion.py`, `restricciones.py`, `disparo.py`, `vista.py`.

## Entregables

- Paso 1: esquema y PCB de `hardware/v2` sin el canal 6; los documentos de diseño y las tablas citadas; `colocacion-b5.csv` y `colocacion-b5.png`; salida de `evaluar` de b5 en el parte; lista de pruebas de `test_kicad.py` que fallan por el número de canales; parte `01-ing-diseno.md`.
- Paso 2: PCB con b5; parte `02-ing-diseno.md`.

## Criterios de aceptación

- [ ] La netlist de la v3.0 es la de la v2.0 (etiqueta `v2.0`) sin las piezas y redes del canal 6: comparada pin a pin, sin otros cambios.
- [ ] Ningún documento de `docs/diseno/` ni tabla citada describe el canal 6 como vigente.
- [ ] El cajetín y la serigrafía dicen v3.0.
- [ ] `colocacion.py evaluar` de b5 da 0 obligatorias y no más objetivos que b4 (57).
- [ ] U5 está a 2,5–3,0 mm del borde, con el área de regla de la antena hasta el borde; ninguna pieza montada por JLCPCB queda a < 2,5 mm del borde (DEC-0024).
- [ ] `restricciones.py` y `disparo.py` corren sin errores de lectura con las tablas nuevas.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 (sin conectar, aparte) y paridad 0, en los dos pasos.

## Plan de validación

Nivel **completo** (esquema y PCB; DEC-0005), al final del paso 2.

- Se reproduce de forma independiente: la netlist frente a la de `v2.0`; `evaluar` de b5; que no quedan referencias al canal 6 en el esquema, la PCB y las tablas.
- Por muestreo: la tabla de GPIO, el cajetín, la imagen aplicada frente a la aprobada.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-02 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-02 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-02 | ing-diseno | paso 1: v3.0 sin el canal 6 en esquema, PCB y documentación; propuesta b5 | 01-ing-diseno |  | 149 | 24 |
| 2026-12-02 | ing-diseno | paso 2: b5 aplicada y U5 a 2,7 mm del borde (DEC-0024) | 02-ing-diseno | 289174 | 112 | 23 |
| 2026-12-02 | ing-validacion | VAL-0044-01 — APROBADO_CON_OBSERVACIONES | VAL-0044-01 | 225509 | 81 | 10 |
| 2026-12-02 | coordinador | Cierra la spec | VAL-0044-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
