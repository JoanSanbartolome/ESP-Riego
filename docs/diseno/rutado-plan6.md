# Plan del resto del paso 6 (SPEC-0047)

Versión 0.1 · 2026-12-10 · ing-diseno · estado: **aprobado (P1–P6)**, como recomienda el §6 (usuario, 2026-12-10; `gestion/ESTADO.md`). Base: commit 8875442 (161 sin conectar: GND 70, señales 91). Imagen: `rutado-plan6.png` (F.Cu en claro, L3 existente en gris; rojo, lo que se quita; azul, L3 nuevo; verde, F nuevo; magenta, piezas). Sin cambios en `hardware/v2`.


> **DEC-0040 (2026-12-14):** sin pulsadores. Ya no existen U18, R79, C52, SW3–SW7, BTN1–BTN5 ni `BTN_INT`: lo que este documento dice de ellos (P1, P5, el grupo 5, el cruce de `BTN_INT` bajo U5 y la rama de SDA/SCL a U18) ya no se aplica. Tras quitarlos, la PCB queda con 106 sin conectar.

## 0. Resumen

- **Causa.** Tres recorridos largos de L3 de los pasos 5 y 6 cierran los pasillos que el §8.7 de `rutado-diagnostico.md` reservaba: LIM_EN/LIM_FLT en y 91,6/92,4 (bajo la fila R26–R40), EN en «L» bajo la fila superior de U5, y VBUS de J2 a lo largo de y 119–120,35 (28 mm). Además, VBUS-B y +5V cruzan la columna analógica justo donde debe girar la autopista D-SO.
- **Cota.** `rutado.py factible` (Freerouting 2.6, In1 y B como planos) sobre una copia con esos tres recorridos quitados: **12 de 165 conexiones sin rutar** (A); quitando además el tronco +3V3 y el +5V de L3: **11 de 169** (B). En los dos casos, lo que queda es la isla del SHT40 (se ruta a mano, C9), I2C_EXP_SDA o I2C_SDA de U18, e islas de zona que parte el propio Freerouting. No lee el `.kicad_dru` (31 `clearance`, 22 `track_width`): prueba que la topología existe, no es el rutado.
- **Orden bajo U5 (L3).** Toda red que entra bajo el módulo es una cuerda entre dos puntos de su borde; dos cuerdas no se cruzan si sus extremos no se alternan. De ahí: EN sale por el **oeste**; UART, LED_STATUS y el ramal norte de OUT_DEN, por el **norte**; LIM e IN1–IN3, por vías **fuera** del lado este; y todo lo demás que viene de la fila superior y de los pines 24/25 baja a la **bolsa P1** (bajo los pines 8–12, entre las verticales analógicas y el par). En P1, los que siguen al este (SDA-E, SCL-E, BTN_INT, OUT_DEN-S) llegan al oeste de los que bajan (EXP_*, I2C_EXP_*): hacen falta **4 cruces por F bajo el cuerpo de U5** (P2).
- **Piezas:** R79 junto a U18 (P1); R48 y R49 a +1,0 mm en x (P3). R34 no se mueve: IN3 le llega desde P1.

## 1. Qué se quita y por qué

| Se quita (paso) | Coordenadas | Motivo | Lo sustituye |
|---|---|---|---|
| LIM_EN y LIM_FLT en L3 (5) | y 92,4 y 91,6, x 129,3–192,3; vías (129,3; 89,125), (130,3; 90,395) se quedan | Corren bajo la fila de pads de IN/OUT_DEN: no caben las vías de R2x/R3x ni los ramales de IN1–IN3 a R63–R65 | §3, bus D-N: y 90,9 / 91,35, bajada en x 186,3 / 188,9 |
| EN en L3 y su tramo de F en x 120,45 (5) | (112,78; 99,5) → x 113,75 → y 81,0 → (120,45; 81,0) → SW1 | Cierra las vías de los pines 36 y 37 y el paso de RX y TXD0 | §3, por el oeste |
| VBUS de J2 en L3 (6) | (111,75; 121,5) → y 120,35 → (138,65; 118,95); 1 vía | Corta D-SO y el sur en x 112–138 | Puente corto junto a J2 (§3) |
| VBUS-B en L3 (5) | (121,75; 128,9) → (128,7; 128,9) → (144,6; 113); vías en y 128,9 | Su diagonal y la valla IS4/IS5 se cortan en x ≈ 129: el sur no pasa | F sube por x 123,3; L3 en y 125,0 y diagonal |
| +5V en L3 desde C18 (5) | (128,75; 121,975) → (120,5; 126,075) | Está donde gira la autopista D-SO | Sale de C17 (§3) |
| Colas de CC1 y CC2 en L3 (4) | CC1 hasta (114,675; 123,95); CC2 por y 126,3 hasta 118,075 | Cruzan el puente nuevo de VBUS | Suben a F antes (§3) |

## 2. Reglas de orden que salen del análisis (para `generar`)

- Bus D-N, de norte a sur en L3 al este de U5: ramales de IN a R63/R64/R65 (y 90,2), LIM_EN (90,9), LIM_FLT (91,35), IN3 (91,8), IN2 (92,25), fila de vías A en y 93,0 (bajo R26–R40), IN1 (93,8), OUT_DEN-N (94,25), grupo P1-este (95,0–97,25, de sur a norte: IN4-E, OUT_DEN-S, IN5, SCL-E, SDA-E, BTN_INT), BTN1–BTN5 (100,6–101,95, BTN4 al norte). Entre y 89,8 (isla «B BUS arriba») y 99,8 («B +3V3 U4»): todo sobre GND de B.Cu.
- Cada IN cruza los LIM **por F**: vía bajo su R2x.1 (fila A) y otra al norte del pad, a (135,2 | 157,7 | 180,2; 90,2), y de ahí L3 al norte hasta R63/R64/R65. LIM baja al este de la última vía de OUT_DEN (R40, x 185,475).
- Bajada al sur por x 146,6–147,5 (entre «B +3V3 U4», x ≤ 146,5, y la vía de EN_BUCK): IN4-E, OUT_DEN-S e IN5, en ese orden de oeste a este; en la franja bajo la valla (y 126,0–128,4) IN4-E y OUT_DEN-W giran al oeste e IN5 y OUT_DEN-E al este.

## 3. Camino por zona

| Zona | Redes | Capa y camino | Vías y cruces |
|---|---|---|---|
| J2 | VBUS-A ↔ VBUS-B | L3 de 1,3 mm de (111,75; 121,5) a (111,75; 125,3); F de 0,6 a C26.1 | 2 vías (111,4 / 112,15; 125,3); pasa bajo el par sin vías en él |
| J2 | CC1 | L3 (106,3; 120,75) → (108,05; 122,5) → (109,45; 122,5) → (110,3; 124,3); F por y 124,3 a R18.1 | 0,955 mm de D+ (≥ 0,5) |
| J2 | CC2 | L3 (106,3; 123,75) → (111,3; 126,3) → vía (111,9; 126,2); F por y 126,2 a R19.1 | |
| Norte de U5 | EN | Vía (112,78; 99,5) → L3 x 110,9 al norte (oeste de la vía GND de U5.40, 0,235) → y 75,0 al este → vía (122,6; 70,6) → F a la línea EN de SW1 (y 71,925) | Fuera de la antena (x 108,75) |
| Norte | UART_RX | F: pin 36 → x 115,32 al norte → al oeste por el sur de TP4 → J3.3 | |
| Norte | TXD0 / UART_TX | TXD0: L3 de una vía al N del pin 37 a una vía junto a R22.1 (cruza RX). UART_TX: F R22.2 → x 118,5 → y 66,84 → J3.2 (al norte de RX) | |
| Norte | LED_STATUS | Vía al N del pin 33 → L3 → vía S de R23.1 (129,9; 77,9) | Por el norte del ramal OUT_DEN-N |
| Norte | SDA, SCL, +3V3 | SDA por y 81,3 a R24.2; SCL por y 78,3 a R25.2; +3V3 de R24.1/R25.1/R17.1 con una vía a L3 (por fijar con `generar`) | Sin BTN_INT (P1) |
| Norte | OUT_DEN-N | Vía N del pin 31 → L3 y 82,2 → vía (130,6; 84,3) → R44.1 → F x 132,44 → vía (132,44; 94,6) → L3 y 94,25 → vías A de R38, R39, R40 | Vía a 1,175 de la banda IS |
| Este | IN1 / IN2 / IN3 | IN1: vía (130,5; 94,7) (1,075 de IS1), L3 y 93,8 a R26 (A). IN2: vía (130,4; 92,935), L3 y 92,25 a R27 (A). IN3: vía (129,4; 91,665), L3 y 91,8 a R28 (A) | R33.1: vía de IN2 junto a R33, por fijar (nudo N3) |
| Este | IN→R6x | F de R2x.1 a la vía N; L3 y 90,2 al este; al norte en x 149,5 / 172,0 (5 mm sobre la isla); IN3: x 190,6 → y 84,2 → vía (195,4; 83,6) → F a R65.1 (11 mm sobre la isla) | Vía BUS (191,7; 85,3) a 1,1 mm (Power_In 0,6) |
| Este | LIM_EN / LIM_FLT | Vías de U5 actuales; L3 y 90,9 / 91,35 al este; LIM_EN baja por x 186,3 y gira a x 183,6 antes de U1 hasta (183,6; 125,325); LIM_FLT baja por x 188,9 hasta y 111,5 y va a (192,3; 118,25) | 90 mm cada una, como ahora |
| Bajo U5 → P1 | D-SO (I2C_EXP_*, EXP_*, SDA-S, SCL-S), BTN_INT, OUT_DEN-S, IN3-R34 | Vías dentro de la huella, junto a cada pad; cuerdas por el este del EPAD (x 120,3–127,2) hasta el borde inferior (x 119,9–126,5) | 4 cruces por F bajo el cuerpo (P2) |
| P1 y tronco | +3V3 tronco | Se queda en L3 (y 104,6) salvo un salto por F de (123,85; 104,6) a (119,24; 104,6) | 0,955 de VIN_SENSE; 0,5 del par en R21 |
| P1 → sur | D-SO (6), +3V3_exp (del salto), IN4-R35 | 8 carriles en L3 bajo el salto (x 119,9–123,2); bajo el par; por x 122,1–128,5 (bajo la columna); giran al oeste en y 119,8–123,7; IN4 sube a R35 (vía 122,1; 115,6), +3V3_exp a TP3; ventana x 114–120 bajo VBUS F (y 128,9) | Ningún cruce con VBUS ni +5V |
| P1 → este | SDA-E, SCL-E, BTN_INT, OUT_DEN-S, IN5, IN4-E, IN3-R34 | L3 bajo R21/R20 (y 100,5–103,9), al NE por x ≤ 128,9 hasta el bus; IN3-R34 baja a la vía (130,6; 102,0) | Al N de las vías de U4 (129,5; 103,6) |
| U18 | BTN1–BTN5, SDA, SCL, BTN_INT | BTN: vía S de cada SW (y 99,9; BTN1 por F a (149,5; 99,9)); 9 vías bajo el cuerpo de U18: BTN1–4 (177,3 / 177,95 / 178,6 / 179,25; 104,175–106,125), SDA/SCL/BTN_INT (180,45 / 179,8 / 180,45), BTN5 (180,4; 106,775) | P5 |
| U18 | +3V3 | F de la zona «F +3V3 U4» por y 100,5 hasta (183,3; 102,2), a U18.16 y C52.1 | 0,6 al relleno VIN_PROT junto a C2 |
| Sur | VBUS-B | F de (122,5; 128,9) a (123,3; 125,4); vías (123,1; 124,6 / 125,4) (1,025 de IS4); L3 1,3 por y 125,0 hasta x 131 y diagonal a (144,6; 109,6) | Sigue sobre «B +3V3 U4» (excepción del paso 5) |
| Sur | +5V | Vía bajo C17.1 (139,5; 122,4); L3 0,6 por y 126,275 al oeste hasta x 120,8; al sur y a U14 como ahora (vías a x ≥ 110,75) | Al norte de IN4-E/OUT_DEN-W |
| Sur | IN4-E, OUT_DEN-S, IN5 | Bajada x 146,6–147,5; franja y 126,9–127,35; vías en y 129,0–129,3 junto a R29.1, R41.1, R30.1, R42.1 (≥ 1,175 de la valla); R66 y R67 por F al oeste de los rellenos OUT | Sin correr sobre «B BUS abajo» |
| Expansión | I2C_SDA, I2C_SCL, +3V3 a la isla | L3 por x 108,9–110,1 (entre la ranura y las vías de +5V) hasta y 146,5 y al puente | 4 pistas en F en el puente (C9) |
| Canales 4–5 | IN_HS, DEN_HS, IS_HS | F por el hueco que deja R48/R49 a +1 mm (1,675 mm; piden 1,5) | P3 |

## 4. Piezas

| Pieza | De → a | Distancia | Cabe en | Motivo |
|---|---|---|---|---|
| R79 (10 k, *pull-up* de BTN_INT) | (111,15; 77,4) → junto a U18.13 (sitio por medir) | ≈ 70 mm | No: P1 | Quita el ramal de BTN_INT hacia el oeste, que cruzaría RX, TXD0 y EN |
| R48 / R49 (IS de los canales 4 y 5) | x 137,3 / 161,8 → 138,3 / 162,8 | 1,0 mm | No (tocan IS4/IS5): P3 | Hueco para IN_HS y DEN_HS (parte 11) |
| C42/R54, C43/R55 | +1,0 mm en x con su R48/R49 | 1,0 mm | DEC-0026 (filtro, ≤ 3 mm) | Mantener el eje de la vertical de IS4/IS5 |

## 5. Efecto

- **Analógicas:** no se toca ningún tramo salvo el final de IS4 e IS5 en R48/R49 (P3). Vías nuevas junto a analógicas, todas ≥ 0,95 mm de borde a borde (cifras en §3). `margen` de L3 sin cambios (las analógicas de L3 no se tocan).
- **Par USB:** sin cambios; CC1 nuevo a 0,955 mm; la vía del salto del tronco, a 0,5 de R21.
- **Cobre:** sin vías nuevas en «F/B +3V3 U4» (el +3V3_exp sale del salto); VBUS sigue sobre la isla «B +3V3 U4». La vía de IN3 junto a R65 aparta el relleno F BUS: medir U9 con `cobre`.
- **Reglas:** ninguna cambia. B.Cu sin pistas; L3 sin Power_In ni Salidas. L3 sobre islas que no son GND: ramales IN→R6x (5, 5 y 11 mm) y VBUS (como ahora): P4.

## 6. Decisiones para el usuario

| # | Pregunta | Recomendación |
|---|---|---|
| P1 | Mover R79 (≈ 70 mm) junto a U18 | Sí: sin ello BTN_INT cruza RX, TXD0 y EN en L3 |
| P2 | 4 pistas de F bajo el cuerpo de U5 (y 96–100, fuera del EPAD y de la antena) para que SDA-E, SCL-E, BTN_INT y OUT_DEN-S crucen EXP_* e I2C_EXP_* | Sí; alternativa: 8 vías y 4 puentes en P1, que no caben |
| P3 | R48/R49 +1 mm y el final de IS4/IS5 rehecho | Sí |
| P4 | L3 sobre «B BUS arriba» en los ramales IN→R6x (señales lentas; C45 a ≤ 5 mm solo en el canal 1) | Sí, o mover R63–R65 al sur de y 89,8 |
| P5 | 9 vías (tapadas) bajo el cuerpo de U18 | Sí: al oeste no caben (C2 y relleno VIN_PROT a 0,6) |
| P6 | +3V3 a R13 (194,5; 74,1): sin camino que no cruce IN3→R65 o LIM | Mover R13/D4 cerca de C52, o L3 por x ≈ 189,9 cruzando IN3 por F |

## 7. Nudos sin comprobar con `generar` y orden de trabajo

- **N1** P1: 8 carriles exactos bajo el salto del tronco (3,36 mm útiles). **N2** Cuerdas bajo U5 y los 4 cruces de P2. **N3** Arranque del bus junto a U5 (x 128–135, y 84–95: LIM, IN1–IN3, R6, R32, R33, R44, OUT_DEN F x 132,44); la vía de IN2 para R33.1 aún no tiene sitio. **N4** U18: carriles BTN frente a la vía de SCL (0,1 mm de holgura).
- Orden: (1) quitar §1 y rehacer J2 (VBUS-A, CC); (2) VBUS-B y +5V; (3) EN, norte y bus D-N con sus vías; (4) P1, salto del tronco y D-SO hasta la expansión y la isla; (5) U18 y BTN; (6) sur y canales 4–5. Cada grupo, con DRC 0 y `estilo` 0 antes de aplicarlo.
- Reproducción: `rutado.py factible <copia>/v2 --quitar rutado/plan6-quitar-a.json --planos In1,B --jar … --pasadas 30` (variante B: `rutado/plan6-quitar-b.json`).
