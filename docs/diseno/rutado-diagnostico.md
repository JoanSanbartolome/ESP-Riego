# Diagnóstico del rutado de señales (SPEC-0048)

Versión 0.1 · 2026-12-08 · ing-diseno · paso 1 (diagnóstico). Placa: `hardware/v2` en el estado de 1bf0ab1 (SPEC-0047, paso 3 a medias: 174 conexiones sin rutar, 126 de señal y 48 de GND). Imagen: `rutado-diagnostico.png`. Cortes: `rutado/diagnostico-cortes.json`, medidos con `rutado.py pasillos`. §Forma (paso 2) y §Soluciones (paso 3) se añaden después.

## 0. Resumen

**Conclusión.** El rutado no se atasca por falta de sitio en general, sino en **9 pasillos concretos** y en **cruces obligados** que el plan contó por *airwires* y no por capacidad. Las analógicas (banda IS, columna y franja), el par USB y los rellenos de SPEC-0046 parten la placa en regiones (imagen), y casi todas las redes pendientes tienen que cruzar una o dos de esas barreras. Donde la barrera tiene 3 o 4 pistas, el puente de B.Cu con las vías fuera de la banda de 0,75 mm mide 3,25–3,7 mm y la regla D4 (≤ 3 mm) no lo deja: de ahí la cadena de límites puntuales (3,5 → 3,6 → 3,7 → 4,2 mm).

**Freerouting** (misma colocación, potencia bloqueada; §5):

| Variante | B.Cu | Sin rutar (de las 174) | Lo que queda |
|---|---|---|---|
| A, dos caras libres | sin límite (1134 mm de B.Cu nuevo, 41 tramos > 10 mm: rompe FAB-04) | 14: 4 de señal y 10 de GND | La isla del SHT40 (I2C_SDA ×2, I2C_SCL, +3V3 de U13) y GND que quedan sueltos al trocear el plano de B.Cu |
| F, solo F.Cu | ninguna pista | 69: 63 de señal en 32 redes y 6 de GND | Todo lo que cruza una barrera: USB/CC/VBUS, I2C y EXP, IN2–IN5, LIM, OUT_DEN, BTN, +3V3 |
| C, B.Cu con coste ×20 | tanto como haga falta, pero cara | Se queda en 61–64 elementos del *router* (pases 1–5, ≈ 100 s cada uno; parado, sin SES) | No mejora a F: el *router* no encuentra puentes cortos que le compensen |

Es decir: **con la colocación actual todo cabe si B.Cu se usa sin límite**, y casi nada que cruce una barrera cabe si no se usa. La pregunta del paso 3 es cuánto B.Cu y dónde: hoy, con D4 y la banda de 0,75, faltan puentes en los sitios de la tabla.

**Cuellos de botella** (§3; capacidad en carriles de 0,25/0,2 o huecos de vía a paso 0,8):

| # | Dónde | Capacidad / demanda | Causa |
|---|---|---|---|
| C1 | Dientes de IS1 e IS2 en D-N (bajada y ramal al filtro) | IS1: 5 por encima + 4 puentes = 9 / 9; IS2: 5 + 6 = 11 / 8 | Decisión (DEC-0031: ramales en y 87,2) y relleno «F BUS C45» |
| C2 | R33 y R34 dentro de la banda IS | 0 / 2 (IN2, IN3) | Pieza (pendiente desde SPEC-0047 paso 2) y regla (banda de 0,75) |
| C3 | Bolsillo de U1 | 0 / 2 en F.Cu (LIM_EN, LIM_FLT) | Rellenos de SPEC-0046 («F VIN_PROT C2», «F VIN_PROT U1», «F BUS U1») |
| C4 | LIM_EN y LIM_FLT en U5 | 5 / 2, pero se cruzan | Pieza (R6 al norte del pin 23) y GPIO |
| C5 | Columna analógica (4 pistas) | 14 huecos a 3,7 mm; 0 / 2 con D4 (+3V3, +5V) | Regla: D4 ≤ 3 mm frente a la banda de 0,75 |
| C6 | Pasillo par–columna al este de las vías de C5 | 1 / 2 (IN4, IN5) | Decisión (DEC-0036: vía oeste a 0,75 de IS4) |
| C7 | D-SO frente a VBUS, CC1 y CC2 | 24 / 13 de sitio; 3 cruces obligados | Decisión (C6 de 4,1 mm acaba antes de R18/R19; DEC-0036 contó solo VBUS) y piezas (R18, R19, C26) |
| C8 | Bajada de IS4 (R54/C42 y R48) | 1 / 2 huecos de vía al este (IN5, OUT_DEN) | Decisión (DEC-0031: filtro sobre el eje de IS4) |
| C9 | Puente de la isla del SHT40 | 4 / 4 | Regla (0,5 al borde) y ancho del puente (3 mm) |
| C10 | Entrada a U18 entre C2 y SW7 | 6 / 5 (8 si I2C y BTN_INT llegan por el oeste) | Relleno «F VIN_PROT C2» y pieza (SW7) |
| C11 | Autopista bajo U5 | 8 / 8 por regla (43 de sitio) | Regla (DEC-0030: ≤ 8 pistas) |

Saldo negativo: C2, C3, C5, C6 y C8. Saldo 0: C1 (IS1), C9 y C11. Lo demás del mapa (§2) tiene holgura.

## 1. Método

- **Corte.** Un segmento perpendicular al paso, de obstáculo a obstáculo, en una capa. `rutado.py pasillos` engorda cada objeto de cobre de esa capa con la separación que pide una pista nueva (Default 0,25/0,2) frente a él (la mayor de las dos clases y las reglas del `.kicad_dru`: USB 0,5; IS_HS, Q1_G, U2_SW, U2_BOOT y Power_In 0,6; H1–H4 0,8; Salidas 1,0) más medio ancho, y cuenta las posiciones libres del eje: ⌊L / 0,45⌋ + 1 por tramo libre. Con ancho 0,6 y separación 0,2 cuenta huecos de vía (paso 0,8; el agujero a agujero de 0,45 da 0,75, que manda menos).
- **Puente.** Una red que cruza una analógica salta a B.Cu con las vías fuera de la banda de 0,75 (VIGENTES, FAB-04): vía a ≥ 0,125 + 0,75 + 0,3 = 1,175 mm del eje de la pista que cruza. Longitud = separación entre los ejes extremos + 2 × 1,175: 1 pista 2,35 mm; 2 pistas (paso 0,45) 2,8; 3 pistas 3,25; 4 pistas 3,7. Los cortes de puente se trazan en esas dos líneas (norte y sur, u oeste y este); la capacidad es el menor de los dos.
- **Demanda.** Redes de los pasos 3 y 4 que, por la región en que están sus pads, tienen que pasar por el corte. Las regiones (imagen): NO (pines de arriba de U5, J3, SW1/SW2), D-N1/D-N2/D-N3 (entre los BTT y la banda IS, separadas por las bajadas de IS1 e IS2), C (centro: SW3–SW7, U4, U3, buck, U18), U1P (bolsillo de U1), W (pines de abajo de U5, encerrada por el par USB y la antena), P (entre el par y la columna), SO (J2, U6, expansión, isla) y S (BTT de abajo). No se usan los *airwires*: un *airwire* une los dos puntos más cercanos y no dice por dónde se puede pasar.
- **Límites.** Un corte que acaba en hueco («extremo» en `--detalle`) mide de menos. La demanda supone el camino más corto por regiones; un rodeo largo puede cambiarla. Los obstáculos se engordan con error hacia fuera (5 µm): un eje justo en el límite cuenta como ocupado (por eso VP3 va en x 119,4 y no en 119,425).

## 2. Mapa de pasillos

Carriles medidos sobre `hardware/v2` (1bf0ab1). Demanda: redes que tienen que pasar. Detalle de cada corte (tramos libres y qué los limita): `rutado.py pasillos … --detalle`.

| Corte | Dónde (mm) | Carriles | Demanda | Saldo | Lo limita |
|---|---|---|---|---|---|
| N01 | y 86,6, x 128,4–131,5: entre U5 y la columna de R | 6 | 3: I2C_EXP_SDA/SCL (al norte), +3V3 (R17 → R6) | +3 | U5.25 |
| N02 | x 131,6, y 85–91,8: columna R44/R6/R32 | 5 (2 + 1 + 2) | 2: LIM_EN, LIM_FLT | +3 (C4: se cruzan) | R44, R6, R32 |
| N03 | y 84, x 131,5–136: NO → D-N1 | 8 | 3: I2C_SDA, I2C_SCL, BTN_INT | +5 | R44.2, U7.15 |
| N04 | x 136,6: D-N1 por C27/R26 | 9 (2 + 7) | 9: IN1, IN2, IN3, OUT_DEN, LIM_FLT, LIM_EN, I2C_SDA, I2C_SCL, BTN_INT | 0 | C27 (BUS_24V), R26, IS1 |
| N05 | x 139: D-N1 entre R26 y R38 | 21 | 9 | +12 | U7.4, IS1 |
| N06 | x 141,3: D-N1 por R38/R45 | 12 | 9 | +3 | R45.1 (IS_HS, 0,6) |
| T1a | x 142,6, y 85,5–89,2: entre U7 y R45 | 5 | 9 (las de N04) | −4 | U7.6 (IS_HS) |
| T1b | x 148,8: entre R63 y el ramal de IS1 (y 87,2) | 6 | 9 | −3 | R63.1, ramal IS1 |
| T1c | y 86, x 154–158,2: entre «F BUS C45» y U8 | 5 | 8 (IN1 acaba en R63) | −3 | Relleno «F BUS C45» (0,6) |
| VT1 | Puentes bajo la bajada de IS1 (x 142,225 / 145,335) | 4 (oeste) / 6 | — | 4 puentes | R38.2 (DEN_HS) |
| N07 | x 155,5: D-N2 | 14 | 8 | +6 | «F BUS C45», SW5 |
| T2a / T2b / T2c | Encima de IS2: U8–R46 / R64–ramal / C40–U9 | 5 / 6 / 13 | 8 | −3 / −2 / +5 | U8.6, R64.1, U9 |
| VT2 | Puentes bajo la bajada de IS2 | 6 / 7 | — | 6 puentes | R39.2 |
| N08 | x 178: D-N3 | 25 | 7 | +18 | IS3 |
| T3 | x 187,7: encima de IS3 (R28 → R65) | 5 | 1: IN3 | +4 | U9.6 |
| N09 | y 95, x 188,8–196: paso este, entre IS3 y «F BUS tronco» | 5 | 1: +3V3 (C52 → R13) | +4 | «F BUS tronco» |
| VB3 | Puentes bajo la banda IS, 3 pistas (x 134–143; 3,25 mm) | 7 / 8 | — (D4 no los admite; IN2–IN5 sí, ≤ 3,6) | — | SW3 |
| VB2 | Ídem, 2 pistas (x 144–166; 2,8 mm) | 16 / 19 | — | 16 | SW4–SW6 |
| VB1 | Ídem, 1 pista (x 167–189; 2,35 mm) | 23 / 22 | 6: OUT_DEN, LIM_FLT, LIM_EN, I2C_SDA, I2C_SCL, BTN_INT | +16 | SW6, SW7 |
| C01 | x 152,5: pasillo de los BTN (SW → VIN_PROT del buck) | 7 | 3: BTN1, BTN2, +3V3 | +4 | VIN_PROT (y 102,6, 0,6) |
| C02 | x 173,6: entrada a U18, entre SW7 y C2 | 6 | 5: BTN1–BTN4, +3V3 | +1 | C2.2, «F VIN_PROT C2» |
| C03 | y 110,5, x 166–176: hacia U1 por x 170,5 | 0 | 2: LIM_EN, LIM_FLT | −2 | +5V_BUCK y VIN_PROT (0,61 mm) |
| C04 | y 114, x 171–194: bolsillo de U1 por el norte | 0 | 2 | −2 | «F VIN_PROT U1», «F BUS U1» |
| C05 | x 136, y 98,8–110: SW3 → «F +3V3 U4 norte» | 4 | 0 | +4 | Zona de U4 |
| C06 | x 145, y 99–120,5: oeste del buck | 21 | 1: OUT_DEN | +20 | VBUS, VIN_PROT, +5V_BUCK |
| VF2 | Puentes bajo la franja, 2 pistas (x 145,5–150; 2,8 mm) | 3 / 6 | 1: OUT_DEN | +2 | VIN_SENSE, R9.1 |
| W01 | B.Cu bajo U5, y 96 (autopista) | 43 de sitio; 8 por regla | 8: EN (hecha), I2C_SDA/SCL, I2C_EXP_SDA/SCL, EXP_INT, EXP_EN, +3V3 | 0 | DEC-0030 (≤ 8) |
| W02 | y 109,4: salida de la autopista | 10 | 7 | +3 | Antena, vía GND |
| W03 | y 117, x 108,7–119: región W hacia U6 | 20 | 7 | +13 | Par (D−) |
| W04 | B.Cu bajo U6 (C6) | 12 | 7 | +5 | — |
| VP3 | Puentes bajo el par vertical (x 119,4 / 121,75) | 4 / 6 | 1: IN4 (C3) | +3 | Vía de IS4, R35 |
| P01 | y 116: pasillo P | 8 | 3: IN4, IN5, +3V3 | +5 | D+ (0,5), IS4 |
| P02 | y 118,2: entre la vía oeste de C5 e IS4 | 1 | 2: IN4, IN5 | −1 | Vía de VBUS (x 124,075) |
| P03 | y 123,4: P → SO | 13 | 5: IN4, IN5, +3V3, +5V, VBUS | +8 | IS4 |
| VC4 | Puentes bajo la columna, 4 pistas (x 124,075 / 127,775; 3,7 mm) | 14 / 11 de sitio; 0 con D4 | 2: +3V3, +5V | −2 (regla) | D4 ≤ 3 mm |
| SO1 | y 125, x 108–125,5: bajo U6, por R18/R19 | 24 (11 + 3 + 10) | 13: D-SO (7), CC1, CC2, VBUS, IN4, IN5, +5V | +11 (C7: cruces) | R18, R19 |
| SO2 | y 128,6: hacia la expansión | 37 | 8 | +29 | — |
| SO3 | y 140: puente de la isla | 4 | 4: I2C_SDA, I2C_SCL, +3V3, GND | 0 | Borde (0,5) |
| SO4 | x 104,5: bajo U16 | 5 | 4 | +1 | U16.4, H4 (0,8) |
| S01 | x 129,6, y 128–130,3: esquina de la columna | 3 | 2: IN4, IN5 | +1 | IS4, R29.1 |
| VS4 | Puentes bajo la bajada de IS4 (x 136,125 / 138,475) | 5 / 1 | 2: IN5, OUT_DEN (R41–R42) | −1 | R54.2, R48.2 |
| S02 | x 145, y 127,3–140: región S | 28 | 2: IN5, OUT_DEN | +26 | IS5 |

## 3. Cuellos de botella

**C1. Dientes de IS1 e IS2 (D-N).** Las bajadas de IS1 (x 143,4–144,2) e IS2 (x 166,7) van de la banda (y 96,2) a R45/R46 (y 89,6), y sus ramales al filtro (DEC-0031) siguen hasta y 87,2. Parten D-N en tres compartimentos. Por encima solo se pasa entre los pads de los BTT (y 86,4) y el ramal, y en IS1 además entre «F BUS C45» (Power_In, 0,6) y U8: 5 carriles. Las 9 redes que van al este desde U5 (N04) caben con los 4 puentes de VT1 (bajo la bajada, 2,35 mm; la vía oeste choca con R38.2): 9 / 9, saldo 0. N04 es también 9 / 9, porque C27 y R26 dejan 2 carriles al norte de la fila. Es el «D-N sin hueco» del parte 06: el plan (§6) contaba solo los carriles al sur de la fila R26–R45.

**C2. R33 y R34 en la banda IS.** En x 131,6 la banda va en y 94,4 / 96,4 / 98,4. R33.1 (IN2, y 97,22) queda entre IS2 e IS3: 2,0 mm entre ejes, y una vía necesita 2 × 1,175 = 2,35. R34.1 (IN3, y 101,22) queda al sur de las tres: el puente desde el norte de IS1 mide 4,0 + 2,35 = 6,35 mm. Ni IN2 ni IN3 tienen camino con la banda de 0,75. Es el C7b del plan, pendiente desde el parte 02.

**C3. Bolsillo de U1.** U1, R2–R5, C3–C5 quedan dentro de «F VIN_PROT U1», «F BUS U1» y «F VIN_PROT C2». En F.Cu no entra ninguna pista (C03 y C04: 0 carriles). En x 170,5 quedan 0,61 mm entre +5V_BUCK y VIN_PROT, y hacen falta 0,6 + 0,25 + 0,2 = 1,05. Mover C1 o L1 no lo abre, porque lo cierran los rellenos, no las piezas (parte 06). LIM_EN y LIM_FLT solo salen por B.Cu bajo el relleno, que DEC-0030 (D5) admite. El lado de U1 es viable (parte 06: 14,7 y 18,8 mm).

**C4. LIM_EN y LIM_FLT en U5.** El pin 22 (LIM_FLT, y 90,39) está al sur del 23 (LIM_EN, y 89,12), y R6.2 (LIM_FLT, y 87,58) al norte de los dos. La pista de LIM_FLT a R6.2 cruza la salida de LIM_EN. Sitio sí hay (N02: 5 carriles para 2): es un cruce de orden. Se evita intercambiando los dos GPIO (MCU-05), con R6 al sur del pin 23, o con un puente de 2,35 mm.

**C5. Columna analógica.** IS4, IS5, LIM_IMON y VIN_SENSE bajan juntas por x 125,25–126,6 (y 112,6–126,3). Cruzarlas pide 1,35 + 2 × 1,175 = 3,7 mm. Hay 14 huecos de vía al oeste y 11 al este, pero D4 limita a 3 mm. VBUS cruza con 3,7 por DEC-0036. El plan (§4, C5) daba 3,0 mm para +5V y +3V3, una cifra que no sale con la banda de 0,75. Sin cambiar la regla, +3V3 (TP3 y la expansión) y +5V (C18 → C48) no tienen cruce. Es el «C5 no cumple D4» del parte 05.

**C6. Pasillo P al este de las vías de C5.** IN4 e IN5 bajan por P hasta la esquina de la columna (S01) para ir a R29 y R30, al este. VBUS, +3V3 y +5V salen de las vías oeste de C5 (x 124,075) hacia el oeste. Si IN4 e IN5 van al oeste de esas vías, se cruzan con las tres. Al este de la vía, hasta IS4, cabe 1 carril (P02) y hacen falta 2. La causa es la posición de la vía de DEC-0036, a 0,75 justos de IS4. Con las vías 0,45 mm más al oeste (puente de ≈ 4,15 mm) caben 2: los ≈ 4,2 mm del parte 06.

**C7. D-SO frente a J2.** Las 7 redes de la autopista bajan de U6 (C6) hacia la expansión (norte → sur). VBUS (C26 → vía oeste de C5), CC1 (J2.A5 → R18.1) y CC2 (J2.B5 → R19.1) van de oeste a este y cortan esa banda. Sitio hay (SO1: 24 carriles para 13), pero son 3 cruces obligados, y R18 y R19 están en el camino de la banda, justo al sur de U6. DEC-0036 contó solo VBUS. La propuesta del parte 06 (alargar C6 bajo R18 hasta y ≈ 126,9) cambia los 3 cruces por 7 tramos de B.Cu de ≈ 8 mm.

**C8. Bajada de IS4.** IN5 (hacia R30) y OUT_DEN (R41 → R42) cruzan la bajada de IS4 (x 137,3, y 128–132,6) por debajo de la franja. Al oeste hay 5 huecos de vía; al este, entre R54.2 y R48.2, solo 1 (C42 y R54, el filtro de DEC-0031, están sobre el eje). Un puente cabe y el otro no; la alternativa es cruzar la franja más al este (VF2: 3 huecos a 2,8 mm).

**C9. Puente de la isla.** El puente mide 3,0 mm (x 100–103), y con 0,5 al borde caben 4 pistas: SDA, SCL, +3V3 y GND (la isla no admite vías). Saldo 0: es la única ruta y no admite otro orden. En la variante A, Freerouting no conectó estas 4 redes.

**C10. Entrada a U18.** Entre SW7 y C2 («F VIN_PROT C2») caben 6 carriles para BTN1–BTN4 y +3V3. Si I2C_SDA, I2C_SCL y BTN_INT cruzan la banda al oeste y llegan por el centro, serían 8. Tienen que llegar por el norte (VB1, encima de U18).

**C11. Autopista bajo U5.** Hay sitio para 43 pistas, pero DEC-0030 permite 8, y la demanda es 8 (EN, ya rutada, y las 7 de D-SO). Saldo 0.

## 4. Cruces pendientes de los partes 04–06

| Parte | Cruce | Explicación |
|---|---|---|
| 04 | VBUS sin camino a C15/U3-6 | El árbol de +5V ocupaba el único pasillo (x 137–138,9) y salía hacia los dos lados. Resuelto con DEC-0035 (2 puentes, U4 448/440) |
| 04 | R9.2 (EN_BUCK) encerrado | VIN_PROT de 0,25 rodea R9 (rama de SPEC-0046). Resuelto con DEC-0035 (puente de 2,7 mm) |
| 05, 06 | VBUS, CC1 y CC2 cortan D-SO | C7 |
| 05 | C5 no cumple D4 | C5: 4 pistas → 3,7 mm |
| 05, 06 | LIM_EN y LIM_FLT sin camino al norte | C3 (rellenos) en el lado de U1; C4 y C1 en el de U5 |
| 06 | IN4 e IN5 frente a las salidas oeste de C5 | C6 |
| 06 | LIM en U5 (R6 al norte del par) | C4 |
| 06 | Carriles de D-N sin hueco | C1: saldo 0 en N04 y en el diente de IS1 |
| Plan §2 | IN2 e IN3 (R33/R34) | C2 |

## 5. Freerouting

Copia: `hardware/v2` (1bf0ab1) con `libraries` al lado, en la carpeta temporal. Las 610 pistas y vías existentes y las huellas se bloquean, y se exporta a DSN con `pcbnew.ExportSpecctraDSN`. Freerouting 2.6.0 (Temurin 25), sin interfaz. El SES se importa con `pcbnew.ImportSpecctraSES`, se rellenan las zonas y se pasa el DRC de `kicad-cli` (JSON). Las cifras son de conexiones (`unconnected_items`).

| Variante | Orden | Sin rutar | Cobre nuevo |
|---|---|---|---|
| A | `java -jar freerouting-2.6.0.jar --gui.enabled=false -de placa.dsn -do placa.ses -mp 30` (con optimización) | 14 de las 174: I2C_SDA 2, I2C_SCL 1, +3V3 1 (isla) y 10 de GND. DRC: 33 `clearance` y 15 `copper_edge_clearance` | F.Cu 1151 mm, B.Cu 1134 mm en 69 tramos (41 de más de 10 mm: OUT_DEN 77, I2C_SCL 69, I2C_EXP_SCL 56…), 195 vías |
| F | La de A, con `(layer B.Cu (type power))` en el DSN y `--router.autorouter.max_passes=3` | 69: 63 de señal (+3V3 12, OUT_DEN 4, I2C_SDA 3, IN3 3, EXP_INT 3, VBUS 3, DEN_HS 4…) y 6 de GND | F.Cu 850 mm, 36 vías; B.Cu, nada |
| C | La de A, con `-dr coste.rules` (traza en B.Cu a coste 20, en F.Cu a 1), `(postroute off)`, `--router.optimizer.enabled=false` y `-mp 30` | 64 → 61 → 61 → 64 → 62 elementos sin rutar en los pases 1–5 (A: 39 en el 1.º, 9 en el 30.º). Parado en el 5.º, a ≈ 100 s por pase y sin bajar; no hay SES | — |

- **Lo que Freerouting no sabe:** las reglas del `.kicad_dru` (USB 0,5, IS_HS…; de ahí las 33 `clearance` de A), la banda de 0,75 de las analógicas, D4, DEC-0030 y que B.Cu es el plano de GND. Además ve las zonas por su contorno, no por su relleno. Por eso A es una cota optimista (cabe todo si B.Cu no cuenta) y F una pesimista (sin puentes). Ninguna es un rutado válido.
- **Artefactos que no cuentan:** en F, 8 conexiones de OUT y VIN_PROT que ya estaban hechas quedan sin conectar, porque las pistas nuevas recortan los rellenos de SPEC-0046 (las 610 pistas existentes siguen; comprobado). En A, la BUS_24V y los 10 GND salen del plano de B.Cu troceado.
- **Lectura de C:** penalizar B.Cu no da un término medio; el *router* deja sin rutar casi lo mismo que en F. Los puentes cortos que harían falta (§3) no existen con la colocación actual, o salen más caros que dejar la red.
- **Lectura:** con la colocación actual, el reparto entre F.Cu y B.Cu decide si se puede rutar. Las redes que F no ruta son las de las barreras del §3, y la única que falla también en A es la de C9 (isla).

## 6. Reproducción

1. `python herramientas/kicad/rutado.py pasillos hardware/v2 docs/diseno/rutado/diagnostico-cortes.json --detalle pasillos.txt` (≈ 7 s): 53 cortes, 9 con saldo negativo (T1a–T1c, T2a, T2b, C03, C04, P02, VS4e). VC4 y W01 llegan por sitio, pero no por regla (§2). No modifica el proyecto.
2. Freerouting: §5. Los DSN, SES, `coste.rules` y DRC quedan en la carpeta temporal de la sesión (`s48_fr/`); no se versionan.
3. Imagen: fondo `vista.py placa hardware/v2 --capas F.Cu,Edge.Cuts --zona 99,59,201,161 --ancho 2040`, con las analógicas, el par, los cortes (color por saldo) y C1–C11 dibujados encima con PIL.
