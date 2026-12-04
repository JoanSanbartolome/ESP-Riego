---
spec: SPEC-0047
agente: ing-diseno
n: 01
fecha: 2026-12-04
estado: parcial
---

# SPEC-0047 · 01 · ing-diseno

## Hecho

- `docs/diseno/rutado-plan.md`: hallazgos F1–F3, decisiones D1–D5, camino y margen de cada analógica, 13 cruces, lista de B.Cu, respuesta a «Lo que ya se sabe» y cobre de U4/U7.
- `docs/diseno/rutado-plan.png` (placa y detalle de U5, sobre copia con D3) y `docs/diseno/rutado/plan-paso1.json` (trazos en User.*). `hardware/v2` sin tocar.

## Decisiones y desviaciones

- Sin decisiones el plan no cabe en el alcance: las analógicas no llegan con margen a los pines 38/39 ni al 12, y la franja de IS4 solo admite una pista (F1).
- Propuesta, que excede el alcance (movimientos > 1 mm, VIGENTES y `mcu.md`): D1 U6 girado 180° y R20↔R21; D2 GPIO analógicas reasignadas (IS3→GPIO3), filtros, C23 y R16 movidos y SW3–SW7 girados; D3 reforma de «B +3V3 U4» y «B BUS abajo»; D4 cruces de analógica con la otra red en B.Cu ≤ 3 mm; D5 B.Cu > 10 mm (salida de U1 y autopista bajo U5).
- GPIO3 para IS3: MCU-05 lo admite como entrada, pero `mcu.md` §5.2 y la fila 54 de `restricciones.csv` lo dejan sin conectar.

## Verificación

- `verificar.py`: no aplica (`hardware/v2` sin cambios). `rutado.py cobre` en la copia con D3: llegan las 9 fuentes (U4 451/440, U7 339/330, U10 339/330).
- Margen de GND de B.Cu bajo las 7 analógicas (erosión por niveles cada 0,05 mm): ≥ 0,75 salvo la salida del pad de R45–R47 (0,6 en 0,15 mm). Los 4 carriles de la franja (3,1 mm) van justos.

## Para validación

- Sin DRC, solo por cotas: C2 (puentes de VBUS y CC1 con la regla de 0,5 mm de USB; vía de U6-5 entre las pistas del par, a 1,6 mm) y C6 (banda de 3,5 mm bajo U6).
- Cuello de VBUS 0,25 × 3 mm: 0,88 A por IPC-2221 (§5 del plan).

## Pendiente

- Usuario, por el coordinador: aprobar la imagen y decidir D1–D5 o volver a colocación.
- Con D2: `mcu.md` §5.2, §9 y §12; `restricciones.csv` (fila 54; VBUS 14 y 44 con `Tramo`; fila 43 con C2 y C6); YAML; `alimentacion.md` §8 (cálculo del cuello).
- Paso 2: añadir `rutado.py margen` a `herramientas/kicad/` (hoy es un script temporal).
