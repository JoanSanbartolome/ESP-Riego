# Plan de rutado de señales, analógica y planos (SPEC-0047, paso 1)

Versión 0.1 · 2026-12-04 · ing-diseno · estado: **propuesta, pendiente de D1–D5**. Imagen: `rutado-plan.png`. Trazado de la imagen, en capas User.* sobre una copia: `rutado/plan-paso1.json`.

## 0. Resumen

**Conclusión.** Con la placa como está, el plan no sale dentro del alcance de la spec. El cuello son los pines analógicos de U5 (§1):

- No se puede llegar con margen a los pines 38/39 (VIN_SENSE, LIM_IMON) ni al 12 (IS5).
- La franja de 1,2 mm admite una sola pista.
- La analógica, el par USB y VBUS se cruzan entre sí sin remedio topológico.

La propuesta resuelve las tres analógicas con cinco decisiones del usuario. Una vez decididas, todas las analógicas llegan a U5 sobre GND continuo de B.Cu con ≥ 0,75 mm a cada lado, salvo en los cruces de la tabla del §4.

| # | Decisión | Propuesta | Alcance que excede |
|---|---|---|---|
| D1 | Orden de D+/D− | Girar U6 180° en su sitio e intercambiar R20↔R21 (DEC-0026) | giro de U6 |
| D2 | GPIO de las analógicas | IS1→GPIO10 (pin 18), IS2→GPIO9 (17), IS3→GPIO3 (15), IS4→GPIO4 (4), IS5→GPIO5 (5), LIM_IMON→GPIO6 (6), VIN_SENSE→GPIO7 (7). Quedan libres GPIO1, 2 y 8. Se mueven los filtros y C23/R16 (§2); los SW3–SW7 se giran 180° | `mcu.md` §5.2, §9 y fila 54 de `restricciones.csv` (GPIO3), YAML, movimientos > 1 mm |
| D3 | Zonas de B.Cu | «B +3V3 U4»: chaflán en la esquina NO, borde inferior de 126,6 a 125,6 y ampliación al este hasta 146,5. «B BUS abajo»: borde superior a 129,5 en x 123,8–145, y a 128,6 en x 163,3–171 | contorno de zonas de SPEC-0046 (los 9 llegan; §7) |
| D4 | Cruces de analógica con otras redes fuera del par USB | (α) La otra red salta a B.Cu en perpendicular, en ≤ 3 mm, y deja una ranura de GND de ≤ 1 mm bajo la analógica. Es una excepción a FAB-04 como DEC-0028 | VIGENTES (FAB-04, DEC-0022) |
| D5 | B.Cu de más de 10 mm | La salida de U1 (LIM_*, 9–21 mm) y la autopista bajo U5 (≈ 28 mm, hasta 7 redes) | VIGENTES (FAB-04) |

**Cambios de piezas** (en el paso 2, si se aprueban):

- Giros: U6 180° y SW3–SW7 180°.
- Intercambio: R20↔R21.
- Movimientos al este de los pines 15–18:
  - R51–R53 y C39–C41 (filtros de IS1–IS3);
  - R33 y R34, que salen de ese hueco.
- Movimientos al bloque de filtros inferior (x 113–127, y 107–120), en el orden de los pines 4–7:
  - C20 y C5;
  - R54, R55, C42 y C43.
- C23 y R16, al oeste del pin 4 (C4).
- No cambia ningún valor ni ningún MPN.

**Alternativa a D1–D5:** volver a colocación (U5, fila de SW y bloque de U4) en una spec nueva.

## 1. Hallazgos

### F1. Las analógicas no llegan a sus pines actuales

| Destino | Qué lo impide | Dato medido |
|---|---|---|
| Pines 38/39 (arriba a la izquierda) | Para llegar desde el este hay que cruzar ≈ 10 redes digitales: salidas de los pines 19–25, UART, BOOT, LED_STATUS, BTN_INT y las R de la fila superior | — |
| VIN_SENSE hacia el norte desde R14/R15 | Lo tapan C22 (x 144,3–148,9, y 115–118,2), +5V_BUCK y VIN_PROT | — |
| Esquina NE de U5 | El eje de la pista tendría que estar a la vez a ≥ 127,525 del pad 14/15 y a ≤ 127,425 del borde de GND de la isla | No queda carril con margen |
| Franja isla / «B BUS abajo» | GND de B.Cu en y 126,8–128,0 | 1,2 mm: una sola pista, con 0,475 de margen |

### F2. El bolsillo de U1

R2–R5 y C4 (x 176,5–197, y 121–127,4) quedan encerrados:

- al oeste y al norte, por el polígono F VIN_PROT;
- al sur, por F BUS.

LIM_IMON, LIM_EN y LIM_FLT solo pueden salir por B.Cu, bajo el polígono.

### F3. Cruces inevitables

La analógica de los pines 4–7 viene del SE. Con eso, la curva «U5 → analógica → franja» separa J2/U6 del resto de la placa: VBUS, +5V y +3V3 tienen que cruzarla al menos una vez.

Además:

- el par USB encierra los pines 9–12;
- las bajadas de IS1–IS3 cortan las salidas digitales hacia el este;
- BTN e I2C hacia U18 cortan la banda IS.

Estimación: ≈ 20–25 cruces, entre los de DEC-0028 y los de D4.

## 2. GPIO y piezas (D2)

- **GPIO3 para IS3.**
  - MCU-05 lo permite: prohíbe salidas en los pines de arranque, no entradas.
  - GPIO3 solo se lee como *strapping* (origen de JTAG) si está quemado el eFuse `STRAP_JTAG_SEL`, que no se quema.
  - Contra: `mcu.md` §5.2 y la fila 54 de `restricciones.csv` lo dejan sin conectar, así que esto cambia una regla de diseño.
  - Alternativas peores:
    - GPIO8 (pin 12): queda encerrado por la pista de D− y pide un puente de B.Cu de ≈ 5,9 mm, fuera de DEC-0028;
    - GPIO1/2 (arriba): F1.
- **Pines 9–11.** IN5 (pin 9) cruza el par en C3. Los pines 10 y 11 siguen libres; el 11 queda tapado por R21 y no se puede usar.
- **SW3–SW7 girados 180°.** Los pads de BTN quedan al sur, hacia U18, y la banda IS pasa entre las dos filas de pads. Sin el giro, C13 sube a 8 redes.

## 3. Analógicas: camino y margen

Las pistas van en F.Cu, de 0,25 mm, a paso de 0,45. Margen = distancia del eje al borde del relleno «B GND» menos 0,125.

Cómo se midió (`s47_margen.py`, en la copia con la reforma D3):

- El relleno se erosiona por niveles y se comprueba un punto cada 0,05 mm.
- «0,75» quiere decir ≥ 0,74, por la tolerancia de 0,01 de la erosión.

Los puentes de los cruces (§4) son la excepción, y no están en la medida.

| Red | Pin (GPIO) | Desde | Camino | Long. F.Cu | Margen mín. |
|---|---|---|---|---|---|
| IS1 | 18 (10) | R45 (144,16; 89,6) | Baja 3 mm. Banda y 96,2 hacia el oeste entre los pads de SW3–SW7. Pin 18 | 20,9 | 0,75; a la salida del pad de R45, 0,6 en 0,15 mm |
| IS2 | 17 (9) | R46 | Ídem, y 96,65 | 43,3 | ídem |
| IS3 | 15 (3) | R47 | Ídem, y 97,1. Entra al pin 15 por el chaflán de la isla (y 99,285) | 67,4 | ídem |
| VIN_SENSE | 7 (7) | R15.1 (145,7; 122,8) | Baja por x 144,9. Franja y 126,225 → 126,675 hacia el oeste. Columna x 126,6. Fila y 109,8. Puente C1. Pin 7 por x 118,6 | 53,2 | 0,75 (justo) |
| LIM_IMON | 6 (6) | Vía (169,5; 126,7), tras la salida por B.Cu (C11) | Franja y 126,675 → 127,125. Columna x 126,15. Fila y 110,6. C1. Pin 6 | 76,1 | 0,75 (justo) |
| IS5 | 5 (5) | R49 (161,8; 132,4) | Muesca de BUS. Franja y 127,125 → 127,575. Columna x 125,7. Fila y 111,4. C1. Pin 5 por x 115,8 | 75,1 | 0,75 (justo) |
| IS4 | 4 (4) | R48 (137,3; 132,4) | Muesca de BUS (GND de 1,8 mm, centrada). Franja y 128,025. Columna x 125,25. Fila y 112,2. C1. Pin 4 | 51,6 | 0,75 (justo) |

- **Franja de 3,1 mm.** Con D3 da para 4 carriles (126,675 / 127,125 / 127,575 / 128,025), sin holgura.
- **Al este de x 142** los carriles suben 0,45: la isla acaba en x 142, y «B BUS abajo» está a 128,6 desde x 145.
- **Columna oeste de la isla.** Los carriles van a x ≤ 126,6 para dejar 0,2 mm a la vía GND (127,3; 111,7). C43 sale de la columna (D2).

## 4. Cruces y pistas de B.Cu

Base de cada cruce: DEC-0028 (≤ 3 mm, en perpendicular o bajo el cuerpo de R20, R21 o U6), D4 o D5.

| Cruce | Redes que van por B.Cu | Ancho × longitud | Bajo qué pasa | Base | Motivo |
|---|---|---|---|---|---|
| C1 | VIN_SENSE, LIM_IMON, IS5, IS4 | 4 × 0,25 × 2,3 | Par USB (x 120,35/120,8) | DEC-0028 | Las 4 analógicas cruzan el par para llegar a los pines 4–7 |
| C2 | VBUS (pad norte de J2 → sur) | 0,6 × ≈ 2,9 | Par, donde se estrecha (x ≈ 109,5–110,5) | DEC-0028 | Los pads de VBUS quedan uno a cada lado del par; bajo J2 lo impiden los NPTH |
| C2 | CC1 | 0,25 × ≈ 2,9 | Par | DEC-0028 | A5 está al norte del par y R18 al sur. Si la regla de 0,5 mm no deja sitio, se sube R18 (consulta) |
| C2 | VBUS de U6-5 | 0,6 × 1,9–2,2 | Pista de D+ al oeste de U6 | DEC-0028 | Tras el giro, el pin 5 queda entre las dos pistas del par (separadas 1,6 mm) |
| C3 | IN5 (pin 9 → R36) | 0,25 × 2,6 | Esquina del par (y 106,6/107,05) | DEC-0028 | Pin 9 encerrado por el par |
| C3 | IN4 (pin 8 → R35) | 0,25 × 2,4 | Par (x 120,35/120,8) | DEC-0028 | R35 queda al este del par |
| C4 | EN, +3V3 | 0 con D2; si no, 2 × ≈ 5 | Pistas de los pines 4–7 | D2 o D4 | C23 y R16 están entre las pistas de los pines 4–7. Con D2 pasan al oeste del pin 4, junto a C25, y no cruzan nada |
| C5 | VBUS | 0,6 × 3,0 | Columna analógica (y 118,2) | D4 | VBUS va de J2 a U3 (F3) |
| C5 | +5V | 0,6 × 3,0 | Columna (y 121,6) | D4 | De C18 a la expansión (C48, U14) |
| C5 | +3V3 | 0,4 × 3,0 | Columna (y 114) | D4 | De la zona F +3V3 a TP3, R77, C49, U13 y U15. Baja al sudoeste con +5V por el canal x ≈ 123,3–125,1 (VBUS se corre a x 123,0) |
| C6 | I2C_SDA/SCL, I2C_EXP_SDA/SCL, EXP_INT, EXP_EN (6 × 0,25) y +3V3 (0,6) | ≈ 4,1 cada una; banda de ≈ 3,5 mm | Cuerpo de U6 (hueco de 3,6 mm) | DEC-0028 | Paso de la región norte a la sudoeste (U13–U17, J10). +3V3 alimenta U5-2 y C25 desde el sur |
| Autopista bajo U5 | Las 6 de C6, EN (hacia SW1) y +3V3 (hacia las pull-up de arriba) | Hasta 8 × 0,25 × ≈ 28 (de los pines de arriba y del 24/25 hasta (111,5; 106,5)); banda de ≈ 3,6 mm | GND bajo el módulo, fuera de la antena; no pasa bajo analógica, buck ni islas | D5 | Es el único camino al SO que no cruza analógica, USB ni potencia. Riesgo: la banda raja el GND bajo el módulo a lo largo, aunque no bajo la antena |
| C7 | +3V3 hacia las pull-up de arriba (R6, R17, R24, R25, R79) | 0 (sube por la autopista); si no, 1 × 2,4 | Banda IS junto a los pines 15–18 | D4 | — |
| C8 | Lo que siga al este de x 144 (IN2, IN3, OUT_DEN, LIM_EN, LIM_FLT, I2C, BTN_INT) | ≈ 7 × ≤ 2 | Bajada de IS1 | D4 | La bajada de R45 corta la banda digital D-N |
| C9 | Ídem, al este de x 167 | ≈ 5 × ≤ 2 | Bajada de IS2 | D4 | — |
| C10 | Ídem, al este de x 189 | ≈ 2 × ≤ 2 | Bajada de IS3 | D4 | — |
| C11 | LIM_IMON | 9,0 | Polígono F VIN_PROT. Bajo B no hay GND de referencia: la referencia es VIN_PROT, en continua | D5 + excepción analógica | Bolsillo de U1 (F2) |
| C11 | LIM_EN | 14,4 | Ídem | D5 | Bolsillo de U1 (F2) |
| C11 | LIM_FLT | 20,6 | Ídem | D5 | Bolsillo de U1 (F2) |
| C12 | — (cuello de VBUS en F.Cu) | 0,25 × ≈ 3,0 | — | Tramo nuevo (§5) | — |
| C13 | I2C_SDA, I2C_SCL, BTN_INT | 3 × ≤ 2 | Banda IS3 (x ≈ 179) | D4 | Llegada a U18 |

- **Ninguna pista de B.Cu va bajo el buck** (U2, L1, C7–C12; x 148–172, y 104–120).
- **Ninguna va sobre las islas** «B +3V3 U4», «B VIN_F Q1» ni «B BUS».
- **El par USB va en F.Cu, sin vías.** Longitudes de D+ y D− en la imagen: diferencia < 1 mm, que se iguala en el paso 2.

## 5. Puntos de «Lo que ya se sabe»

| Punto | Solución |
|---|---|
| **Cruce del par USB (DEC-0028)** | C1, C2, C3 y C6, todos ≤ 3 mm o bajo el cuerpo de U6. EN ya no cruza el par: sube a SW1 por la autopista. +3V3 llega a U5-2 bajo el cuerpo de U6 (C6) |
| **Orden D+/D−** | D1. Al girar U6, el orden de J2 (D− arriba) coincide con los pines oeste 4 (D−, y 120,55) y 6 (D+, 122,45). Con R20↔R21, al subir queda D− al oeste (x 122,9) y D+ al este (125,2), como los pines 13 y 14. Sin vías |
| **En J2** | D− se une delante (pad A6, x ≈ 109,0); D+, bajo el cuerpo (lazo en x 106,8). El par sube por x 120,35–120,8, entre la columna de C (119,675) y la de R35/R36 (121,725) |
| **Pin 5 de U6 (VBUS)** | Tras el giro queda en el lado de J2, entre las dos pistas del par (1,6 mm de hueco). Vía en (112,0; 121,5) y B.Cu de ≈ 2 mm hacia el sur (C2). Cumple el 0,5 mm de USB justo, con 0 de holgura. Si no cabe, se pasa por debajo del cuerpo de U6 |
| **VBUS** | 0,6 mm: J2 → C26 → y 126,4 → C5 → y 118,2 (entre U4.3 y C18, y entre C16 y C17) → x 138 → C15. De C15 a U3-6, un cuello de 0,25 × ≈ 3 mm con entrada por el este (x 143,45), entre U3 y +5V_BUCK (x 143,6 desde y 113,7). Propuesta: reescribir las filas 14 y 44 con `Tramo`, como BUS_24V, y en `alimentacion.md` §8 el cálculo: IPC-2221 externa, 1 oz, 0,25 mm → A = 13,6 mil² → I(ΔT = 10 °C) = 0,048·10^0,44·13,6^0,725 = 0,88 A ≥ 0,75 A. R = 1,97 mΩ/mm × 3 = 5,9 mΩ → 4,4 mV y 3,3 mW a 0,75 A |
| **Franja de IS4** | Con D3, la franja crece a 3,1 mm y lleva 4 carriles con 0,75 mm (§3): IS4, IS5, LIM_IMON y VIN_SENSE. Sin D3, solo cabe IS4 centrada, y las otras tres no tienen camino (F1) |
| **Lado derecho de U5** | VIN_SENSE y LIM_IMON no suben a los pines 38/39 (F1). Van a los pines 6 y 7 por la franja (D2). Por x 128,8–131,1 solo pasan IS1–IS3, hacia los pines 15–18. Ahí, las salidas digitales de los pines 19–25 van al norte de la banda y no la cruzan; C7 es el único cruce que queda (0–1 redes) |
| **Salida del puente del SHT40** | Las 4 pistas, a paso de 0,45, van por x 100,9–102,3 bajo el puente. Después, por el canal bajo U16 (y 150,15–152,0) hasta x ≥ 108, y allí las vías, fuera de «Isla SHT40» |
| **Longitud del SHT40** | Lazo dentro de la isla: U13 (103,6–104,4; 134,3–135,7) → este hasta x ≈ 106 → norte hasta y ≈ 130 (sobre C47, que queda a 0,35) → oeste hasta x ≈ 101,6 → sur por el puente hasta y = 146,5. Total ≈ 27 mm ≥ 20 (filas 57 y 58). No hace falta recalcular f |
| **B.Cu (FAB-04)** | Lista en §4. Las de más de 10 mm son la salida de U1 (14,4 y 20,6; LIM_IMON 9,0) y la autopista (≈ 28), con su justificación (D5). Bajo analógica solo van los puentes de C5, C7–C10 y C13 (D4) |
| **Cobre justo de U4 y U7** | §7. En «F +3V3 U4 norte» no entra ninguna pista. En la isla de B.Cu y en el polígono BUS de U7, tampoco |

## 6. Grupos digitales (paso 3, indicativo)

| Pasillo | Redes | Camino |
|---|---|---|
| D-N | IN1–IN3, OUT_DEN, LIM_EN, LIM_FLT, I2C hacia U18, BTN_INT | Sale de los pines 19–25 y de la fila superior hacia el este por y ≈ 91–93, entre la fila R45–R47 y los SW |
| D-SO | Las 7 redes de la autopista | Autopista bajo U5 → C6 → región sudoeste |
| U18 | — | Baja de D-N en C13 |
| LIM_EN / LIM_FLT | — | De C11 hacia el norte por x ≈ 170,5, o por B.Cu hasta D-N; en el paso 3, con DRC |

## 7. Cobre de disipación

`rutado.py cobre`, en mm², en la copia con D3 (zonas reformadas y rellenas, sin pistas nuevas):

| Fuente | Antes | Con D3 | Mínimo |
|---|---|---|---|
| U4 | 455 (F 115 + B 340) | 451 (F 115 + B 336) | 440 |
| U7 | 339 | 339 | 330 |
| U10 | 354 | 339 | 330 |
| U11 | 418 | 414 | 330 |
| U2 | 556 | 542 | 315 |
| U8 / U9 / Q1 / U1 | 395 / 455 / 326 / 441 | sin cambio | 330 / 330 / 275 / 330 |

- **U4** pierde 4 mm² por D3. No pierde nada por las pistas: el VBUS de x 138 va a 0,7 de la zona F, a más que su separación. Las vías de C5 están fuera de la isla.
- **U7** no pierde nada: ninguna pista ni vía pasa por «B BUS arriba» ni por su polígono.
- **U10** baja a 339, a 9 del mínimo, por el escalón de «B BUS abajo» en x 123,8–145.

## 8. Reproducción

Copia de `hardware/v2` en la carpeta temporal.

1. **Reforma D3:** contornos de §0, después `ZONE_FILLER`.
2. **Zona apta:** el relleno «B GND» erosionado 0,875 mm.
3. **Trazado:** `rutado/plan-paso1.json`, con cada `trazo` en su capa User.N (polilínea, con su ancho), las `marcas` (círculos de cruce) y las `cajas` (bloques de filtros).

Las tres operaciones viven en el script `s47_mod.py` de la carpeta temporal, fuera del repositorio. Propuesta: pasar la medida de margen (§3) a `herramientas/kicad/rutado.py margen` en el paso 2, para que validación la reproduzca.
