---
id: SPEC-0042
titulo: restricciones.py por tramos
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0042-restricciones-py-por-tramos
requisitos: [FAB-03, KIC-04]
depende_de: []
creada: 2026-12-01
cerrada: 2026-12-01
validacion: VAL-0042-01
---

# SPEC-0042 · restricciones.py por tramos

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

`restricciones.py` mide la PCB rutada contra `docs/diseno/restricciones.csv` sin fallos falsos: un ancho distinto para un tramo de una red (rama más estrecha que el tronco) y una separación que no se exige entre redes que van juntas a propósito (pares). Es el paso previo al rutado (SPEC-0041, parte 01; ESTADO).

## Alcance

- Incluye (paso 1, `ing-diseno`):
  - en la tabla, una forma de dar a un tramo su propio ancho mínimo (por ejemplo, entre dos pads o dentro de un patio) y de eximir de la separación a una o varias redes (pares USB_DP/USB_DM, I2C_EXP y lo que digan las tablas de bloque); el formato lo elige el autor y lo documenta en el README;
  - `restricciones.py` lee ese formato y lo aplica; las filas actuales siguen valiendo sin cambios;
  - las filas de `restricciones.csv` de OUT_n, VIN_PROT, +3V3, +5V, USB e I2C_EXP pasan al formato nuevo según sus tablas de bloque;
  - pruebas de la herramienta: un fragmento para la clase `Restricciones` de `herramientas/pruebas/test_kicad.py` en la carpeta temporal (lo añade el coordinador), con un caso que falla sin el formato nuevo y pasa con él, y otro que sigue fallando si el tronco es estrecho.
  - llevar `gestion/logs/SPEC-0041/s41_disparo.py` a `herramientas/kicad/` como herramienta de pruebas de disparo de las reglas, con su entrada en el README y un fragmento de prueba.
- Excluye: rutar, cambiar el `.kicad_dru`, las clases o la PCB.

## Entradas

- `herramientas/kicad/restricciones.py` y su README; `herramientas/pruebas/test_kicad.py`, clase `Restricciones`.
- `docs/diseno/restricciones.csv`; `alimentacion.md` §8, `salidas.md` §11, `mcu.md` §12 y `conectores.md` §5 (filas de las redes citadas).
- `gestion/logs/SPEC-0041/01-ing-diseno.md` (pendiente 1) y `s41_disparo.py`.

## Entregables

- `herramientas/kicad/restricciones.py`, la herramienta de disparo y el README.
- `docs/diseno/restricciones.csv`.
- Fragmentos de prueba en la carpeta temporal, con la ruta en el parte.
- Parte `01-ing-diseno.md`.

## Criterios de aceptación

- [ ] Con una PCB de prueba rutada como piden las tablas (tronco ancho y rama estrecha; par USB a 0,2 mm), `restricciones.py` no da fallos; con el tronco estrecho o el par a 0,2 mm de una tercera red, sí.
- [ ] Las filas que no usan el formato nuevo dan el mismo resultado que antes (`restricciones.py hardware/v2 docs/diseno/restricciones.csv` y la clase `Restricciones` actual).
- [ ] El README describe el formato con un ejemplo y sus límites.
- [ ] La herramienta de disparo corre sobre una copia y reproduce los 50 casos de SPEC-0041.
- [ ] `test_kicad.py` pasa con los fragmentos añadidos.

## Plan de validación

Nivel **ligero** (herramienta de comprobación, sin cambios en el diseño; DEC-0005), con `model: sonnet`.

- Se reproduce: los dos casos del primer criterio y que la prueba falla si se quita la lectura del formato nuevo.
- Por muestreo: tres filas convertidas de `restricciones.csv` frente a su tabla de bloque.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-01 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-01 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-01 | ing-diseno | restricciones.py por tramos y separación por red; disparo.py con los casos en reglas-disparo.json | 01-ing-diseno | 371752 | 122 | 45 |
| 2026-12-01 | ing-validacion | VAL-0042-01 — APROBADO_CON_OBSERVACIONES | VAL-0042-01 | 167571 | 48 | 14 |
| 2026-12-01 | coordinador | Cierra la spec | VAL-0042-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
