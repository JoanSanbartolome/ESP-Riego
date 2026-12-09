---
spec: SPEC-0047
agente: ing-diseno
n: 07
fecha: 2026-12-09
estado: completado
---

# SPEC-0047 · 07 · ing-diseno (paso 3: pila, reglas y herramientas)

## Hecho

- `hardware/v2`: `capas4` (L2 y L3 de GND, «Isla SHT40 (In1, In2, B)»); clases `USB` (0,30/0,20) y `Analogica`; 8 reglas «4 capas» y «Vías a 0,95 mm de las analógicas» en el `.kicad_dru`; movimientos del §8.6 (`docs/diseno/rutado/plan4-movimientos.csv`); rutado de `paso3*.json` quitado (334 objetos, `plan4-quitar-paso3.json`).
- **Huellas que cambian frente a `main`:** R20, R21, C39, R33, R26, R34. En R26 y R34 solo cambia la referencia.
- `rutado.py`: `capas4 --isla` y L3; `margen --pistas F|In2` (plano por defecto In1 o B); `pasillos` con vías a 0,95/1,35, anchos de L3 y sin los rellenos L2/L3 como obstáculo; `estilo` F8 (paso del par) y `--excepciones` (`docs/diseno/rutado/excepciones-estilo.json`, D+ en J2, DEC-0038); `factible` nuevo (M04). `comprobar.py layout.capas`; `restricciones.py` no lee las reglas solo de vías como separación de red. README al día.
- `restricciones.csv` (fila «Capas (4 capas)» y filas 21, 43, 44, 48), `reglas-disparo.json` (+28 casos `c4_*`, B07), `rutado-diagnostico.md` v0.4 (B05 §7.3, B06 §8.1, M04 §8.9).

## Decisiones y desviaciones

- Se quedan las pistas de `paso3*.json` de VIN_PROT, U2_VCC y +5V: son potencia de SPEC-0046 que el paso 3 había reescrito; quitarlas dejaba la potencia sin rutar.
- VBUS en L3 a 1,3 mm: ΔT 8,9 °C (IPC-2221 interior, 1,2 mm da 10,1). +5V y +5V_EXP en L3 a 0,6 mm (9,5 °C).
- Referencias de R26 (derecha, 90°), R33 (encima, 90°) y R34 (encima): sin `silk_overlap` (DEC-0039 punto 4).
- `reglas-disparo.json`, casos viejos en 4 capas: USB a 0,30 (la regla nueva da `track_width` a 0,25); `exc_larga_U7*` con la GND desde x 152,6 (C39 subió 0,05 y su pad tocaba la pista); `sw_vinprot_0.45` en la franja y 125 (en y 126 pisaba C43, movido en el paso 2); `puente_pista_FB` pasa a esperar `items_not_allowed` (el puente de la isla va solo en F.Cu, DEC-0039).

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 errores (sin conectar 257, sin rutar), paridad 0; puntos [auto] 26/26.
- `restricciones.py` 54 filas, 0 fallos. `disparo.py hardware/v2`: 103 casos, 0 fallos. `comprobar.py layout.capas` OK. `rutado.py cobre`: 9/9 llegan (U7 338/330).
- `colocacion.py evaluar`: obligatorias nuevas por el movimiento de R33 fijado en DEC-0039: N01 R26/R33 0,2, R33/SW3 0,23, R32/R33 0,25; T12 R26 (R38 a la misma distancia, `referencias` no encuentra sitio); Q13 U7 328/330 (R33 entra en el anillo; el cobre medido da 338/330).
- `factible` (Freerouting 2.6, 30 pasadas, 1394 s, planos In1 y B, sobre la copia): de 257 sin rutar quedan 18 (GND de U13, LIM_EN, +3V3 de U13/C47/U18, USB_DM_C en J2/U6); 199 vías, F.Cu 1633 mm, In2 1167 mm. Es cota, no rutado: su DRC (78 clearance, 32 items_not_allowed…) viene de que Freerouting no lee el `.kicad_dru`.

## Pruebas (herramientas/pruebas, coordinador)

- Casos nuevos: `capas4` (L3 con holgura 0,3 e isla en In1, In2 y B); `margen --pistas In2` y plano por defecto; `pasillos` (vía junto a analógica 0,95, vía Power_In 1,35, ancho de L3, relleno L3 ignorado); `estilo` F8 (par a 0,25: 5 F8; a 0,20: 0) y `--excepciones` (caja de D+ exenta, «exentos … (DEC-0038)»); `factible` sin `--jar` (solo DSN, capas power) y con lock; `comprobar layout.capas` (mutaciones: pista en In1, zona de otra red en L2, área de isla de más, pila distinta); `restricciones` con regla `A.Type == 'Via' && …` ignorada.
- Fallan con esta entrega (corridas `Restricciones Disparo Rutado Generales Comprobar Mutaciones`: 35 pruebas, 6 fallos): `Disparo` (par USB a 0,25 → `track_width`: pasar a 0,30); `Rutado.test_estilo` (el F3 de +3V3 era del rutado de `paso3`, quitado); `Rutado.test_margen` (plano por defecto In1: pasar `--plano B`); `Rutado.test_pasillos` (sin el par de `paso3`, VP3o y VP3x dan 14 y N09 6: «les faltan a 1»); `Generales.test_lineas_de_checklist_del_readme` (l. 47); `Comprobar.test_proyecto_actual` (26 puntos, no 25).

## Pendiente

- Coordinador: marcar `layout.md` l. 47 como `[auto: comprobar.py layout.capas]` (el README ya la cita).
- Coordinador/usuario: aceptar las obligatorias N01/T12/Q13 de R33 (consecuencia de DEC-0039) o anotarlas como Q13 U1.
