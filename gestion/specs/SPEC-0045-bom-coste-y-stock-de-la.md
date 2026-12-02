---
id: SPEC-0045
titulo: BOM, coste y stock de la v3.0
fase: 4
estado: cerrada
responsable: jr-conformidad
revisor: ing-validacion
rama: spec/SPEC-0045-bom-coste-y-stock-de-la
requisitos: [REL-01, FAB-05, FAB-06]
depende_de: []
creada: 2026-12-02
cerrada: 2026-12-02
validacion: VAL-0045-01
---

# SPEC-0045 · BOM, coste y stock de la v3.0

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

La BOM de la v3.0 (`hardware/v2`, 5 salidas, DEC-0023) con tipo, stock y precio de JLCPCB al día, y el coste por placa recalculado con 5 y con 50 uds, en el escenario aceptado: Economic a una cara, THT a mano (DEC-0018), J2 a mano (DEC-0021) y sin rieles (DEC-0024).

## Alcance

- Incluye:
  - paso 1 (`jr-conformidad`):
    - tipo, stock y precio (tramos de 5 y de 50 placas) de cada línea de la BOM de `hardware/v2`, principal y alternativa, con la consulta por lotes de `herramientas/kicad/` y la fecha;
    - `Tipo`, `Stock` y `Fecha` en las tablas `hardware/componentes/campos-*.csv`; los `stock-*.csv` al día;
    - las fichas de `hardware/componentes/` que dan cantidades por placa, con las de la v3.0;
    - `hardware/componentes/bom-v3.0.csv`, una fila por referencia con las columnas de `docs/diseno/estudio-coste-bom.csv`, y en `montaje`: JLCPCB, o «a mano» para los THT y J2;
    - las piezas sin stock suficiente para 50 placas o con una equivalente *Basic* se tratan con DEC-0007: se aplican los cambios de compra que no exigen recalcular y se proponen los demás.
  - paso 2 (`ing-diseno`):
    - `docs/diseno/estudio-coste-bom.csv`, con los datos de `bom-v3.0.csv`;
    - `campos.py`: `Stock` y `Fecha` son columnas solo de la tabla: `aplicar` no las copia y `revisar` no las compara; se quitan esos dos campos de los símbolos de `hardware/v2` y de las huellas (`sincronizar.py`), que el paso 1 copió. `Tipo` se queda en el esquema. README al día y, en el parte, el fragmento de prueba para `test_kicad.py`, que integra el coordinador;
    - `estudio-coste.md`: coste por placa de la v3.0 con 5 y 50 uds, con el modelo de §1, en §0 y §9, y la diferencia frente a 41,96 / 23,95 $ de la v2.0 desglosada (canal 6, J2 fuera del montaje, precios); §3 con 5 canales; la nota de cabecera sobre la v2.0, al día.
- Excluye:
  - el paquete de fabricación (BOM y CPL para el pedido, fase 5);
  - los cambios de pieza que exigen recalcular, que van a PENDIENTE;
  - el rutado;
  - `bom-expansion.csv`.

## Entradas

- `gestion/decisiones/VIGENTES.md` (filas de coste y fabricación); DEC-0007, DEC-0018, DEC-0021, DEC-0023 y DEC-0024 a través de VIGENTES.
- `docs/diseno/estudio-coste.md` §0, §1, §3, §6, §7 y §9; `docs/diseno/estudio-coste-bom.csv` (formato y datos de la v2.0).
- `hardware/componentes/campos-*.csv` y `stock-*.csv`; netlist de `hardware/v2` (182 huellas).
- `herramientas/kicad/README.md`: `jlc.py` y `campos.py`.

## Entregables

- Paso 1: `hardware/componentes/bom-v3.0.csv`; `campos-*.csv`, `stock-*.csv` y las fichas cambiadas; parte `01-jr-conformidad.md`, con las líneas sin stock suficiente y los cambios de compra aplicados o propuestos.
- Paso 2: `estudio-coste-bom.csv` y `estudio-coste.md`; parte `02-ing-diseno.md`.

## Criterios de aceptación

- [ ] `bom-v3.0.csv` tiene una fila por pieza montable de la netlist de `hardware/v2`, sin ninguna del canal 6, y sus LCSC coinciden con los campos del esquema.
- [ ] Cada línea tiene tipo, stock y precios con fecha del paso 1; ninguna principal se queda sin stock para 50 placas sin su propuesta en PENDIENTE.
- [ ] `campos.py` sin diferencias entre las tablas y el esquema; `Stock` y `Fecha` no están en los símbolos ni en las huellas.
- [ ] El coste por placa de la v3.0 con 5 y 50 uds sale de `estudio-coste-bom.csv` con el modelo de §1, y la diferencia frente a la v2.0 está desglosada.
- [ ] J2 y los THT van «a mano», fuera del montaje y de la carga de Extended; no se cuentan rieles.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 y paridad 0 (los campos no cambian conexiones).

## Plan de validación

Nivel **ligero** (BOM y documentación de coste; DEC-0005).

- Se reproduce de forma independiente: el total por placa con 5 y 50 uds desde `estudio-coste-bom.csv`, y que la BOM coincide con la netlist.
- Por muestreo: stock y precio de 5 líneas con `jlc.py`, y 3 filas de `campos-*.csv` frente al esquema.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-02 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-02 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-02 | jr-conformidad | paso 1: BOM v3.0, tipo, stock y precios del 2026-12-02 | 01-jr-conformidad | 119683 | 52 | 6 |
| 2026-12-02 | ing-diseno | paso 2: coste de la v3.0 (42,34 / 24,23 $) y Stock y Fecha solo en las tablas | 02-ing-diseno | 177300 | 68 | 10 |
| 2026-12-02 | ing-validacion | VAL-0045-01 — APROBADO_CON_OBSERVACIONES | VAL-0045-01 | 141309 | 40 | 5 |
| 2026-12-02 | coordinador | Cierra la spec | VAL-0045-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
