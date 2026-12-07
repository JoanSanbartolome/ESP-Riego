# Plan de rutado de señales, analógica y planos (SPEC-0047, pasos 1 y 2)

Versión 0.2 · 2026-12-04 · ing-diseno · estado: **D1–D5 aprobadas (DEC-0029, DEC-0030) y corregido con DEC-0031 (paso 2); pendiente R33/R34 (§2)**. Imágenes: `rutado-plan.png` (paso 1) y `rutado-colocacion.png` (paso 2). Trazado, en capas User.* sobre una copia: `rutado/plan-paso1.json` (paso 1) y `rutado/plan-paso2.json` (vigente).

## 0. Resumen

**Conclusión.** Con DEC-0029 aplicada y los filtros en su origen (DEC-0031), las siete analógicas tienen camino a U5. `rutado.py margen` sobre `plan-paso2.json` da ≥ 0,74 mm en las troncales, salvo en la salida del pad de R45–R47 (0,67 en 0,10 mm). Quedan fuera del 0,75 los ramales de los filtros de IS1 e IS2, que van sobre «B BUS arriba» (§3). Y R33 sigue en el carril de IS1–IS3 junto a los pines 15–18 (§2).

| # | Decisión | Estado |
|---|---|---|
| D1 | Girar U6 180° e intercambiar R20↔R21 | Aplicada (DEC-0029) |
| D2 | GPIO de las analógicas: IS1→GPIO10 (pin 18), IS2→GPIO9 (17), IS3→GPIO3 (15), IS4→GPIO4 (4), IS5→GPIO5 (5), LIM_IMON→GPIO6 (6), VIN_SENSE→GPIO7 (7); SW3–SW7 girados 180° | Aplicada (DEC-0029). Los filtros, por DEC-0031, en su origen y no junto a U5 |
| D3 | Contornos de «B +3V3 U4» y «B BUS abajo» | Aplicada (DEC-0029) |
| D4 | Cruces de analógica: la otra red salta a B.Cu en ≤ 3 mm | DEC-0030 |
| D5 | B.Cu de más de 10 mm: salida de U1 y autopista bajo U5 | DEC-0030 |

**Piezas movidas en el paso 2** (posición, giro; ninguna cambia de valor ni de MPN):

| Pieza | Dónde | Por qué |
|---|---|---|
| R51 / C39 | (149,9; 88,0) / (151,6; 88,0), 270° | Filtro de IS1 a ≤ 5,9 mm de R45, en la zona que comparten los anillos de U7 y U8 (Q13) |
| R52 / C40 | (172,4; 88,0) / (174,1; 88,0), 270° | Ídem IS2, entre U8 y U9 |
| R53 / C41 | (190,9; 92,125) / (192,5; 92,075), 270° | IS3, bajo R47; pad 1 en y 91,3, fuera del borde de «B BUS arriba» |
| R54 / C42 | (138,1; 130,8) / (138,1; 129,1), 0° | IS4, en la bahía de GND de «B BUS abajo», con el pad 1 sobre el eje de R48 (x 137,3) |
| R55 / C43 | (162,6; 131,0) / (162,6; 129,3), 0° | IS5, ídem sobre R49 (x 161,8) |
| C20 | (144,1; 123,0), 270° | Junto a R15.1 (VIN_SENSE) |
| C5 | (179,9; 126,0), 0° | Junto a R4.2 (LIM_IMON); a 126,9 el pad quedaba sobre «B BUS abajo» |
| R16 / C23 | (111,3; 107,15), 90° / (113,0; 107,15), 270° | Al oeste del pin 4: C4 desaparece (DEC-0031, §0 del plan) |
| R36 | (123,4; 108,3), 0° | 0,5 mm (DEC-0026), para el 0,5 mm del USB y la vía del puente de IN5 |

`colocacion.py evaluar`: 1 obligatoria (Q13 U1 325/330, la de partida era 326/330) y 37 objetivos, sin N01 ni N02. Reglas nuevas: O11 y O14 (R_IS y C_IS a ≤ 5 mm de su R_SENSE, por pares) y E07 (C20 y C5 junto a R15 y R4).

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

## 2. GPIO y piezas (D2, DEC-0031)

- **GPIO3 para IS3.** MCU-05 prohíbe salidas en los pines de arranque, no entradas. GPIO3 solo se lee como *strapping* (origen de JTAG) si está quemado el eFuse `STRAP_JTAG_SEL`, que no se quema (`mcu.md` §5.2).
- **Pines 9–11.** IN5 (pin 9) e IN4 (pin 8) cruzan el par en C3 (§4). Los pines 10 y 11 siguen libres; el 11 queda tapado por R21.
- **SW3–SW7 girados 180°.** Los pads de BTN quedan al sur, hacia U18, y la banda IS pasa entre las dos filas de pads.
- **Filtros en su origen (DEC-0031).** R_IS y C_IS junto a su R_SENSE, dentro de su canal; C20 y C5 junto a su divisor (tabla del §0). La pista larga hasta U5 sale ya filtrada. Los de IS1 e IS2 no caben bajo y 89,8 junto a R45/R46 sin bajar el cobre estimado de U7 por debajo de 330 (Q13: 328/330). Por eso van en la zona que comparten los anillos de U7/U8 y U8/U9, sobre «B BUS arriba» (§3).
- **C23/R16** pasan al oeste del pin 4 y C4 desaparece.
- **R33/R34 (pendiente).** R33 (96,4) está en el carril de IS1–IS3, junto a los pines 15–18. R33.1 (IN2) y R34.1 (IN3) quedan al sur de la banda IS, y sus pines (20 y 21) al norte. Probado:
  - **Columna x 131,6 reapilada al norte de la banda** (R44, R6, R32–R34 en horizontal, y 82,45–92,69). Da N01 R34/SW3 0,8, N02 en x 138 (11/10) y Q13 U7 324/330.
  - **Franja al este de la columna** (x 133,4–134,5, entre R32 y R26/C27): 1,1 mm libres para un patio de 1,56. No cabe.
  - **Carriles entre los pads de la columna** (IS1 en y 94,4, IS2 en 96,4 entre los pads de R33, IS3 en 98,4). Margen ≥ 0,67 y 0,30 mm a los pads, pero IN2 e IN3 quedan encerradas. Pedirían puentes de B.Cu de ≈ 3,3–3,6 mm bajo la banda, fuera de D4 (≤ 3 mm).

  Ninguna cabe en DEC-0026 ni en el §0. Decisión en PENDIENTE del parte 02.

## 3. Analógicas: camino y margen

Pistas en F.Cu de 0,25 mm, a paso de 0,45. Margen = distancia del eje al borde del relleno de GND de B.Cu, menos 0,125. Medido con `rutado.py margen` sobre `rutado/plan-paso2.json` (capa User.1, `--ancho-fijo`), en `hardware/v2`, con un punto cada 0,05 mm. Los puentes de B.Cu (§4) no se miden.

| Red | Pin (GPIO) | Desde | Camino | Long. F.Cu | Margen mín. |
|---|---|---|---|---|---|
| IS1 | 18 (10) | R45.2 (144,16; 90,5) | Baja 3 mm. Banda y 96,2 hacia el oeste entre los pads de SW3–SW7. Pin 18 | 20,9 | 0,67 en la salida del pad (0,10 mm); el resto ≥ 0,75 |
| IS1, filtro | — | R45.2 (144,7; 89,6) | Ramal a R51/C39 por y 87,2 | 7,9 | **−3,12**: todo sobre «B BUS arriba» |
| IS2 | 17 (9) | R46.2 | Ídem, y 96,65 | 43,3 | Ídem IS1 |
| IS2, filtro | — | R46.2 (167,2; 89,6) | Ramal a R52/C40 por y 87,2 | 7,9 | **−3,12**, ídem |
| IS3 | 15 (3) | R47.2 | Ídem, y 97,1. Entra al pin 15 por el chaflán de la isla (y 99,285) | 67,4 | Ídem IS1 |
| IS3, filtro | — | Troncal (189,16; 91,3) | Ramal por y 91,3 a R53/C41 | 3,3 | 0,77 |
| VIN_SENSE | 7 (7) | R15.1 (145,7; 122,8) | Baja por x 145. Franja y 126,225 → 126,675 hacia el oeste. Columna x 126,6. Fila y 109,8. Puente C1. Pin 7 por x 118,95 | 52,6 | 0,74 en la franja (13,4 mm) |
| VIN_SENSE, filtro | — | R15.1 | Ramal a C20.1 (144,1; 122,3) | 1,8 | 1,77 |
| LIM_IMON | 6 (6) | Vía (169,5; 126,7), tras la salida por B.Cu (C11) | Franja y 126,675. Columna x 126,15. Fila y 110,6. C1. Pin 6 | 75,6 | 1,08 |
| LIM_IMON, filtro | — | R4.2 (177,6; 125,2) | Ramal a C5.1 (179,1; 126,0) | 1,9 | 0,87 |
| IS5 | 5 (5) | R49.2 (161,8; 132,4) | Sube por el centro de la bahía (x 161,8) pasando por R55.1 y C43.1. Franja y 127,125 → 127,575. Columna x 125,7. Fila y 111,4. C1. Pin 5 por x 115,8 | 74,6 | 0,74 en la franja (15,2 mm) |
| IS4 | 4 (4) | R48.2 (137,3; 132,4) | Ídem por x 137,3, con R54.1 y C42.1. Franja y 128,025. Columna x 125,25. Fila y 112,2. C1. Pin 4 | 51,1 | 0,74 en la franja (10,5 mm) |

- **0,74 en la franja.** Los cuatro carriles de D3 a paso de 0,45 dan 0,75 nominal. El relleno real deja entre 0,744 y 0,745, 6 µm por debajo, y no hay holgura para recentrarlos. Es el «0,75 justo» del paso 1, que se midió con 0,01 de tolerancia.
- **Ramales de IS1 e IS2 (desviación).** Van sobre BUS_24V de B.Cu, que es continua y está desacoplada a GND junto a cada BTT. Llevarlos junto a R45/R46, bajo y 89,8, deja a U7 en 328/330 (Q13). Extender la bahía de GND bajo el ramal quitaría unos 16 mm² a U7: de 338 medidos a ≈ 322, por debajo de 330. Decisión en PENDIENTE del parte 02.
- **Bahías de «B BUS abajo».** IS4 e IS5 suben por su centro, con 0,77 a cada lado. Fuera del centro (x 136,6 y 161,1) quedaban en 0,07.
- **Medida corregida.** `rutado.py margen` sumaba mal el relleno: el `Unfracture()` final borraba los agujeros, y todo punto lejos de los bordes exteriores daba 2,88. Corregido: se desfractura cada relleno antes de sumarlo. Con la herramienta corregida, el `plan-paso1.json` del paso 1 da 0,74 en la franja, como medía `s47_margen.py`.

## 4. Cruces y pistas de B.Cu

Base de cada cruce: DEC-0028 (≤ 3 mm, en perpendicular o bajo el cuerpo de R20, R21 o U6), DEC-0031 (≤ 3,5 mm para IN4 e IN5), D4 o D5. En `plan-paso2.json`, capa User.5.

| Cruce | Redes que van por B.Cu | Ancho × longitud | Bajo qué pasa | Base | Motivo |
|---|---|---|---|---|---|
| C1 | VIN_SENSE, LIM_IMON, IS5, IS4 | 4 × 0,25 × 2,775 (x 118,95–121,725; y 109,8 / 110,6 / 111,4 / 112,2) | Par USB (x 120,35/120,8) | DEC-0028 | Las 4 analógicas cruzan el par para llegar a los pines 4–7 |
| C2 | VBUS (pad norte de J2 → sur) | 0,6 × ≈ 2,9 | Par, donde se estrecha (x ≈ 109,5–110,5) | DEC-0028 | Los pads de VBUS quedan uno a cada lado del par; bajo J2 lo impiden los NPTH |
| C2 | CC1 | 0,25 × ≈ 2,9 | Par | DEC-0028 | A5 está al norte del par y R18 al sur |
| C2 | VBUS de U6-5 | 0,6 × 1,9–2,2 | Pista de D+ al oeste de U6 | DEC-0028 | Tras el giro, el pin 5 queda entre las dos pistas del par |
| C3 | IN4 (pin 8 → R35) | 0,25 × 2,125 (y 113,2; x 119,6–121,725) | Par (x 120,35/120,8) | DEC-0031 | Baja en F.Cu por x 119,6, sobre los puentes C1, con 0,5 al par justos, y cruza bajo el par hasta R35.1 |
| C3 | IN5 (pin 9 → R36) | 0,25 × 2,3 (x 121,8; y 105,675–107,975) | Tramo horizontal del par | DEC-0031 | Pin 9 encerrado por el par. R36 se movió 0,5 mm para la vía (§0) |
| C4 | — | 0 | — | — | C23 y R16 al oeste del pin 4 (§0) |
| C5 | VBUS | 0,6 × 3,7 (x 124,075–127,775; y 118,2) | Columna analógica (y 118,2) | DEC-0036 | Hecho (`rutado/paso3e.json`). Vías a 0,75 de borde a borde de IS4 (x 125,25) y de VIN_SENSE (x 126,6): oeste ≤ 125,25 − 0,125 − 0,75 − 0,3 = 124,075; este ≥ 126,6 + 0,125 + 0,75 + 0,3 = 127,775. La vía oeste sigue sin conectar (aviso `via_dangling`) hasta resolver el cruce de D-SO |
| C5 | +5V | 0,6 × 3,0 | Columna (y 121,6) | D4 | De C18 a la expansión (C48, U14) |
| C5 | +3V3 | 0,4 × 3,0 | Columna (y 114) | D4 | De la zona F +3V3 a TP3, R77, C49, U13 y U15 |
| C6 | I2C_SDA/SCL, I2C_EXP_SDA/SCL, EXP_INT, EXP_EN (6 × 0,25) y +3V3 (0,6) | ≈ 4,1 cada una; banda de ≈ 3,5 mm | Cuerpo de U6 | DEC-0028 | Paso de la región norte a la sudoeste |
| Autopista bajo U5 | Las 6 de C6, EN (hacia SW1) y +3V3 | Hasta 8 × 0,25 × ≈ 31 (de los pines de arriba hasta (111,5; 109,4)); banda de ≈ 3,6 mm | GND bajo el módulo, fuera de la antena | D5 | Baja hasta y 109,4, al oeste de R16/C23, y sigue en F.Cu (D-SO) hasta U6 |
| Autopista: EN | EN (pin 3 → SW1.1) | 0,25 × 28,7 en B.Cu (x 109,55 de y 98,45 a 83,0; y 81,0 de x 111,55 a 120,45) | GND bajo el módulo | D5 | Hecho (`rutado/paso3e.json`). Carril oeste: entre la antena (x 108,75) y la vía de GND del pin 40 (110,24; 85,0). Vías en (110,65; 99,55) y (120,45; 81,0), entre R22 y R24; sube en F.Cu por x 120,45 hasta SW1.1 |
| C7 | +3V3 hacia las pull-up de arriba | 0 (sube por la autopista) | Banda IS junto a los pines 15–18 | D4 | — |
| C7b | IN2, IN3 (R33.1/R34.1 al sur de la banda IS) | Pendiente (§2) | Banda IS | — | Sin R33/R34 al norte de la banda, cruzan IS1–IS3 |
| C8–C10 | Lo que siga al este de x 144, 167 y 189 | ≈ 7 / 5 / 2 × ≤ 2 | Bajadas de IS1, IS2 e IS3 | D4 | Las bajadas de R45–R47 cortan la banda digital D-N |
| C11 | LIM_IMON (9,0), LIM_EN (14,4), LIM_FLT (20,6) | — | Polígono F VIN_PROT | D5 | Bolsillo de U1 (F2). Mover C1 o L1 ≤ 1 mm no abre x 170,5: lo cierran los rellenos, no las piezas («F VIN_PROT C2» en x 168,6–173,69, y 106–108; entre +5V_BUCK y VIN_PROT, 0,61 mm de 1,05). Lado de U1 de la propuesta del parte 05, viable (parte 06); el extremo de U5 no cierra (R6 al norte del par LIM) |
| C12 | — (cuello de VBUS en F.Cu) | 0,25 × ≈ 3,0 | — | Fila 73 de `restricciones.csv` | — |
| C13 | I2C_SDA, I2C_SCL, BTN_INT | 3 × ≤ 2 | Banda IS3 (x ≈ 179) | D4 | Llegada a U18 |
| C2b | VBUS (A4 → sur) y CC1 | 0,6 × ≤ 3,6 (VBUS) y 0,25 × ≤ 3 (CC1) | Par, junto a J2 | DEC-0034 | En el patio de J2 rige 0,2 mm (abanico). Sin rutar (paso 3, 2.ª parte): ver nota C14 |
| D-SO | VBUS (DEC-0036), CC1 (A5 → R18.1) y CC2 (B5 → R19.1) | 0,6 × ≤ 4,5 y 2 × 0,25 | Banda D-SO al sur de R18/R19 | DEC-0036 | Bloqueado (parte 06). CC1 y CC2 también cruzan D-SO, y DEC-0036 contaba solo VBUS. Con C6 de ≈ 4,1 mm bajo U6 (y 119–123,5) queda un carril entre D+ (y 122,45, 0,5 al par) y R18 (y 124,525): tres puentes no caben. Propuesta: alargar C6 bajo U6 y R18 hasta una fila de vías en y ≈ 126,9 (≈ 8 mm × 7 carriles) y cruzar VBUS, CC1 y CC2 por F.Cu, sin puente de VBUS |
| C14 | VBUS hacia C15/U3-6 | 2 × 0,6 × 1,8 / 1,7 (x 138,3; y 109,4–111,2 y 115,55–117,25) | Rama de +5V de U3 (y 110,3) y rama de C16 (y 116,4) | DEC-0035 | Hecho (`rutado/paso3d.json`). El de y 110,3 va sobre GND (no sobre «B +3V3 U4»); el de C16, sobre «B +3V3 U4»: U4 448/440. C17 cuelga de C16 (x 139,525) y C18 de C17 (y 121,6); el tramo bajo de x 137,3 y la rama x 131,2 se quitan. VBUS rodea C15 por el norte y entra en U3-6 por el este con un cuello de 0,25 × 2,0 mm |
| C15 | EN_BUCK (U2-3 → C13, R10) | 0,25 × 1,7 (x 154,1; y 119,15–120,85) | +5V_BUCK (y 120) | DEC-0034 | Rutado (`rutado/paso3c.json`). Baja por el oeste de U2-3/4, pasa bajo U2-4 (VIN_PROT a C7.1 rehecho en diagonal hasta y 115,5) y por el hueco de C7 |
| C15b | EN_BUCK (→ R9.2) | 0,25 × 2,7 (y 121,5 → (151,3; 121,05)) | VIN_PROT de 0,25 (x 150,1) | DEC-0035 | Hecho (`rutado/paso3d.json`). La vía este va a (151,3; 121,05) para quedar a 0,8 de la vía de GND de R10.2 y a 0,6 de VIN_PROT; vías de GND junto a él: R10.2 y R15.2 |
| C16 | U2_FB (U2-5 → R7.2, R8.1) | 0,25 × 1,7 (x 156,9; y 119,15–120,85) | +5V_BUCK (y 120) | DEC-0034 | Rutado. Baja por x 159,3, cruza entre los pads de C10 y baja por x 156,9. U2_VCC llega a C10.1 por el este y la vía de GND de (156,5; 118,8) pasa a (156,0; 118,35) |
| — | U1_ILIM, U1_DVDT | 0 | — | DEC-0034 | R2↔C4: pin 9 → C4.1 (186,225) y pin 10 → R2.1 (189,775), sin cruce. Rutado |

- **Ninguna pista de B.Cu va bajo el buck** (U2, L1, C7–C12; x 148–172, y 104–120).
- **Ninguna va sobre las islas** «B +3V3 U4», «B VIN_F Q1» ni «B BUS».
- **El par USB va en F.Cu, sin vías.** Longitudes de D+ y D−: diferencia < 1 mm, que se iguala al rutar.

## 5. Puntos de «Lo que ya se sabe»

| Punto | Solución |
|---|---|
| **Cruce del par USB (DEC-0028)** | C1, C2 y C6, ≤ 3 mm o bajo el cuerpo de U6; C3 (IN4 e IN5), de 2,125 y 2,3 mm (≤ 3,5, DEC-0031). EN ya no cruza el par: sube a SW1 por la autopista. +3V3 llega a U5-2 bajo el cuerpo de U6 (C6) |
| **Orden D+/D−** | D1. Al girar U6, el orden de J2 (D− arriba) coincide con los pines oeste 4 (D−, y 120,55) y 6 (D+, 122,45). Con R20↔R21, al subir queda D− al oeste (x 122,9) y D+ al este (125,2), como los pines 13 y 14. Sin vías |
| **En J2** | D− se une delante (pad A6, x ≈ 109,0); D+, bajo el cuerpo (lazo en x 106,8). El par sube por x 120,35–120,8, entre la columna de C (119,675) y la de R35/R36 (121,725) |
| **Pin 5 de U6 (VBUS)** | Tras el giro queda en el lado de J2, entre las dos pistas del par (1,6 mm de hueco). Vía en (112,0; 121,5) y B.Cu de ≈ 2 mm hacia el sur (C2). Cumple el 0,5 mm de USB justo, con 0 de holgura. Si no cabe, se pasa por debajo del cuerpo de U6 |
| **VBUS** | 0,6 mm: J2 → C26 → y 126,4 → C5 → y 118,2 (entre U4.3 y C18, y entre C16 y C17) → x 138 → C15. De C15 a U3-6, un cuello de 0,25 × ≈ 3 mm con entrada por el este (x 143,45), entre U3 y +5V_BUCK (x 143,6 desde y 113,7). Propuesta: reescribir las filas 14 y 44 con `Tramo`, como BUS_24V, y en `alimentacion.md` §8 el cálculo: IPC-2221 externa, 1 oz, 0,25 mm → A = 13,6 mil² → I(ΔT = 10 °C) = 0,048·10^0,44·13,6^0,725 = 0,88 A ≥ 0,75 A. R = 1,97 mΩ/mm × 3 = 5,9 mΩ → 4,4 mV y 3,3 mW a 0,75 A |
| **Franja de IS4** | Con D3, la franja crece a 3,1 mm y lleva 4 carriles con 0,75 mm (§3): IS4, IS5, LIM_IMON y VIN_SENSE. Sin D3, solo cabe IS4 centrada, y las otras tres no tienen camino (F1) |
| **Lado derecho de U5** | VIN_SENSE y LIM_IMON no suben a los pines 38/39 (F1). Van a los pines 6 y 7 por la franja (D2). Por x 128,8–131,1 solo pasan IS1–IS3, hacia los pines 15–18. Ahí, las salidas digitales de los pines 19–25 van al norte de la banda y no la cruzan; C7 es el único cruce que queda (0–1 redes). R33 sigue en ese carril e IN2/IN3 lo cruzan (§2, pendiente) |
| **Salida del puente del SHT40** | Las 4 pistas, a paso de 0,45, van por x 100,9–102,3 bajo el puente. Después, por el canal bajo U16 (y 150,15–152,0) hasta x ≥ 108, y allí las vías, fuera de «Isla SHT40» |
| **Longitud del SHT40** | Lazo dentro de la isla: U13 (103,6–104,4; 134,3–135,7) → este hasta x ≈ 106 → norte hasta y ≈ 130 (sobre C47, que queda a 0,35) → oeste hasta x ≈ 101,6 → sur por el puente hasta y = 146,5. Total ≈ 27 mm ≥ 20 (filas 57 y 58). No hace falta recalcular f |
| **B.Cu (FAB-04)** | Lista en §4. Las de más de 10 mm son la salida de U1 (14,4 y 20,6; LIM_IMON 9,0) y la autopista (≈ 31, hasta y 109,4), con su justificación (D5). Bajo analógica solo van los puentes de C5, C7–C10 y C13 (D4) |
| **Cobre justo de U4 y U7** | §7. En «F +3V3 U4 norte» no entra ninguna pista. En la isla de B.Cu y en el polígono BUS de U7, tampoco |

## 6. Grupos digitales (paso 3, indicativo)

| Pasillo | Redes | Camino |
|---|---|---|
| D-N | IN1–IN3, OUT_DEN, LIM_EN, LIM_FLT, I2C hacia U18, BTN_INT | Sale de los pines 19–25 y de la fila superior hacia el este por y ≈ 91–93, entre la fila R45–R47 y los SW. Al este de x 189 pasa al sur de R53/C41 (y ≥ 94) |
| D-SO | Las 7 redes de la autopista | Autopista bajo U5 → C6 → región sudoeste |
| U18 | — | Baja de D-N en C13 |
| LIM_EN / LIM_FLT | — | De C11 hacia el norte por x ≈ 170,5, o por B.Cu hasta D-N; en el paso 3, con DRC |

## 7. Cobre de disipación

`rutado.py cobre`, en mm², sin pistas nuevas:

| Fuente | Paso 1 (con D3) | Paso 2 (DEC-0031) | Mínimo |
|---|---|---|---|
| U4 | 451 (F 115 + B 336) | 451 (F 115 + B 336) | 440 |
| U7 | 339 | 338 (F 22 + B 316) | 330 |
| U8 / U9 | 395 / 455 | 394 / 451 | 330 |
| U10 / U11 | 339 / 414 | 339 / 414 | 330 |
| U2 | 542 | 542 | 315 |
| Q1 / U1 | 326 / 441 | 326 / 441 | 275 / 330 |

- **U4** pierde 4 mm² por D3. No pierde nada por las pistas: el VBUS de x 138 va a 0,7 de la zona F. Las vías de C5 están fuera de la isla.
- **U7–U9** pierden 1–4 mm² de F.Cu por los filtros de su canal.
- **U10** sigue a 9 del mínimo, por el escalón de «B BUS abajo» en x 123,8–145.

## 8. Reproducción

Copia de `hardware/v2` en la carpeta temporal.

1. **Margen:** `python herramientas/kicad/rutado.py margen hardware/v2 --json docs/diseno/rutado/plan-paso2.json --capa User.1 --ancho-fijo --detalle margen.txt`. No modifica el proyecto. Da 8 de 12 trazos por debajo de 0,75, con los tramos del §3.
2. **Trazado:** `rutado/plan-paso2.json`, con cada `trazo` en su capa User.N (polilínea, con su ancho), las `marcas` (círculos de cruce) y las `cajas` (bloques de filtros). User.1 lleva las analógicas, User.2 el par y las IN, User.3 las de potencia, User.5 las de B.Cu y User.7 los pasillos.
3. **Cobre:** `python herramientas/kicad/rutado.py cobre hardware/v2`.
