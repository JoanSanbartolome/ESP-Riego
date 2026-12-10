---
spec: SPEC-0047
agente: ing-diseno
n: 11
fecha: 2026-12-10
estado: parcial
---

# SPEC-0047 · 11 · ing-diseno (paso 6, 1.ª parte: VBUS de J2, canales y pulsadores)

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`, con `generar` + `aplicar` en 3 grupos, cada uno con DRC 0 y `estilo` 0 antes de aplicarlo: VBUS entre los grupos de J2 (L3, 1,3 mm); IN_HS, DEN_HS, IS_HS y LED_A de los canales 1–3; IS_HS y LED_A del canal 5; LED_A del canal 4 (por L3: cruza OUT4); los pares de pads de SW3–SW7; Net-(D4-A); LED_A de MCU (D5–R23). Sin conectar: 184 → 161.
- **Huellas que cambian frente a `main`:** R23.
- `docs/diseno/rutado/paso6-canales.gen.json`/`.json`, `paso6-pulsadores.*`, `paso6-led.*` y `paso6-movimientos.csv` (R23 +0,0375 mm en y: R23.2 en el eje de D5.2).

## Decisiones y desviaciones

- **VBUS:** el tramo del parte 10 cruza el +5V de L3 que se rutó después en el paso 5 (`tracks_crossing` en x 123,0). Sigue la misma solución (L3 de 1,3 mm desde la vía de J2 (111,75; 121,5)), pero va hacia el este por y 120,35 y 118,95, por encima de la vía de GND (128,0; 120,425), hasta la diagonal de VBUS en (138,65; 118,95): 28 mm en L3. Corta L3 de x 111 a 138 (D-SO, ver Pendiente). No se tocan CC1 ni CC2.
- **IS_HS de los canales 1–3:** entra en R4x.1 por su lado derecho (baja de U.6, se aparta 0,5 al este y vuelve). Por arriba no es posible: con U.6 y R4x.1 a 0,8025 en x, un tramo a 45° deja un vértice fuera de la rejilla de los dos pads (F7).
- **DEN_HS de los canales 1–3:** pasa entre IN_HS y R4x.1 por x 139,95 (+22,5·k), justo en el mínimo: 0,2 a IN_HS y 0,6 a IS_HS.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (0 avisos), paridad 0; 161 sin conectar (GND 70; el resto en Pendiente).
- `estilo --excepciones`: 0 fallos (16 exentos, los mismos). `cobre` 9/9 (U7 338, U10 337; el resto igual). `restricciones.py`: 54 filas, 0 fallos. `margen` F/In1 e In2/B: igual que al acabar el paso 5. `colocacion.py evaluar`: 10 103 puntos, 6 obligatorias (las mismas). B.Cu sin pistas nuevas; L3 solo con VBUS y LED_A del canal 4; la isla del SHT40 no se toca.

## Pendiente

- **Coordinador/usuario (piezas):** en los canales 4 y 5, R48 y R49 (IS_HS/IS4–IS5) quedan a 0,675 mm de la columna de pines de U10/U11. Por ese hueco no salen IN_HS ni DEN_HS: necesitan 0,2 + 0,25 + 0,6 (IS_HS). Tampoco cabe una vía. En el canal 4, IS_HS tampoco llega, porque U10.6 está a 0,61 de R48.2 (IS4). Para resolverlo hay que mover R48/R49 al menos 1 mm al este, o subir R48 0,35 mm, y en los dos casos se toca IS4/IS5.
- **Coordinador (plan):** el resto no cabe en el §8.7 con lo rutado en los pasos 4 y 5. Pide replanificarlo sobre la placa actual:
  - **Bus D-N (IN1–IN3, OUT_DEN):** los arranques de LIM_EN y LIM_FLT en L3 (vías en (129,3; 89,125) y (130,3; 90,395), y las líneas en y 91,6 y 92,4) no dejan sitio a las vías de IN2 e IN3 junto a U5.20 y U5.21. Además, R6x.1 queda al norte de las líneas de LIM en L3 y R2x.1 al sur: cada IN las cruza por F.Cu, y por x 152,4 (canal 1) falta 0,025 mm entre C39 y la vía de BUS (153,4; 86,2).
  - **Fila superior de U5:** TXD0 y UART_RX se cruzan; EN en L3 (en L, de (120,45; 81,0) a x 113,75) cierra las vías de los pines 36 y 37; BOOT (x 126,6–127,3) y EN (x 120,45) cortan F.Cu; R17.1 (+3V3) queda encerrada por BOOT. Esto afecta a LED_STATUS, BTN_INT a R79, SDA/SCL a R24/R25 y a +3V3 (R24, R25, R17, R6).
  - **D-SO (EXP_*, I2C_EXP_*, I2C a U13, +3V3/+5V_EXP):** en L3 lo cierran el tronco de +3V3 (y 104,6), las líneas IS4/IS5 (y 117,1 y 118,5), VBUS (y 119–120), CC1/CC2 y el +5V (x 120,5). En F.Cu, la columna analógica y el par USB. Hay que elegir dónde cruza por F.Cu.
  - **Sur (IN4, IN5, OUT_DEN a R41/R42):** la valla de IS4/IS5 en F (y 127,25–127,7) y la diagonal de VBUS en L3 se cortan en x ≈ 129.
  - **U18:** BTN1–BTN4 llegan en el orden contrario al de sus pines (4–7). Con C2 y el relleno de VIN_PROT al oeste, el abanico pide vías al tresbolillo en x 173,95 y 174,4.
- Los GND de los pasivos y el cosido son del paso 7.
- `.kicad_pro`: `aplicar` (pcbnew) reordena la clase «Analogica» en la lista; el contenido no cambia.
