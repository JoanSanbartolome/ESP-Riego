# Diagnóstico del rutado de señales (SPEC-0048)

Versión 0.4 · 2026-12-09 · ing-diseno · pasos 1 (diagnóstico), 2 (forma) y 3 (plan de 4 capas, §8). v0.4 (SPEC-0047 paso 3, VAL-0048-01): tercer método de impedancia y efecto de la máscara (§7.3), VBUS a 1,3 mm en L3 (§8.1), bloqueo e importación de Freerouting (§8.9) y `factible` (§8.10). Placa: `hardware/v2` en el estado de 1bf0ab1 (SPEC-0047, paso 3 a medias: 174 conexiones sin rutar, 126 de señal y 48 de GND). Imagen: `rutado-diagnostico.png`. Cortes: `rutado/diagnostico-cortes.json`, medidos con `rutado.py pasillos`. §7 Forma (paso 2, v0.2: inventario de forma, pila de 4 capas, impedancia y muestra; imagen `rutado-estilo.png`). §8 Plan de 4 capas (paso 3, v0.3; imagen `rutado-plan4.png`).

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

## 7. Forma (paso 2)

Versión 0.2 · 2026-12-08. Herramientas nuevas de `rutado.py` (README de `herramientas/kicad`): `estilo` (F1–F7 y F10 de la guía §1), `generar` (pistas a partir de pads y puntos de paso), `longitud` (caminos pad a pad), `capas4` (copia a 4 capas) y `margen --plano`. Muestra: `rutado/muestra-estilo.gen.json` (descripción) → `rutado/muestra-estilo.json` (para `aplicar`). Imagen: `rutado-estilo.png` (antes y después; en azul, las redes de la muestra).

### 7.1 Inventario de `hardware/v2`

`rutado.py estilo` con `--origen rutado/paso3*.json`, sobre una copia idéntica a `hardware/v2` (b935180): **301 fallos en 33 redes y capas**. Origen 0047: tramos que escribieron los `paso3*.json` de SPEC-0047 (155). Origen 0046: el resto, es decir, la potencia y el GND de SPEC-0046 y lo anterior (146).

| Origen | Red | Capa | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F10 | Total |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0046 | GND | F | 12 | 3 |  |  | 41 | 25 |  |  | 81 |
| 0046 | OUT | F |  | 3 |  |  | 6 |  | 9 |  | 18 |
| 0046 | VIN_PROT | F | 3 | 5 |  |  | 7 |  |  |  | 15 |
| 0046 | BUS_24V | F | 2 |  |  |  | 10 | 1 |  |  | 13 |
| 0046 | VIN_F | F |  |  |  |  |  | 5 |  |  | 5 |
| 0046 | +5V_BUCK | F | 1 | 3 |  |  |  |  |  |  | 4 |
| 0046 | Q1_G | F |  | 2 |  |  | 1 |  |  |  | 3 |
| 0046 | +3V3 | F |  |  |  |  |  | 2 |  |  | 2 |
| 0046 | +5V | F |  |  |  |  | 2 |  |  |  | 2 |
| 0046 | U2_BOOT | F |  |  |  |  | 2 |  |  |  | 2 |
| 0046 | LIM_IMON | F |  |  |  |  |  | 1 |  |  | 1 |
| 0047 | GND | F | 3 |  |  |  | 14 |  |  |  | 17 |
| 0047 | USB_DM_C | F |  |  | 9 | 1 | 1 |  | 4 |  | 15 |
| 0047 | USB_DP_C | F |  |  | 6 | 1 |  |  | 4 |  | 11 |
| 0047 | IS2 | F |  |  | 2 | 1 | 4 |  | 3 |  | 10 |
| 0047 | VIN_SENSE | F |  |  | 3 |  | 6 |  | 1 |  | 10 |
| 0047 | EN_BUCK | F | 1 |  | 3 |  | 3 |  | 2 |  | 9 |
| 0047 | IS4 | F |  |  | 4 |  | 4 |  |  |  | 8 |
| 0047 | IS5 | F |  |  | 4 |  | 4 |  |  |  | 8 |
| 0047 | IS1 | F |  |  | 1 |  | 3 |  | 3 |  | 7 |
| 0047 | IS3 | F |  |  | 1 |  | 1 |  | 5 |  | 7 |
| 0047 | EN | F |  |  | 1 |  | 4 |  | 1 |  | 6 |
| 0047 | USB_DM | F |  |  | 1 |  | 2 |  | 3 |  | 6 |
| 0047 | LIM_IMON | F |  |  | 3 |  | 2 |  |  |  | 5 |
| 0047 | +3V3 | F |  |  | 2 | 1 | 1 |  |  |  | 4 |
| 0047 | +5V | F |  |  | 1 |  | 3 |  |  |  | 4 |
| 0047 | U2_FB | F |  |  | 1 |  | 3 |  |  |  | 4 |
| 0047 | U3_PR1 | F |  |  | 1 | 1 | 1 |  | 1 |  | 4 |
| 0047 | +5V_BUCK | F |  |  |  |  | 1 |  | 2 |  | 3 |
| 0047 | LIM_EN | F |  |  | 1 | 1 | 1 |  |  |  | 3 |
| 0047 | VBUS | F |  |  | 2 |  | 1 |  |  |  | 3 |
| 0047 | BOOT | F |  |  |  |  | 2 |  |  |  | 2 |
| 0047 | U2_VCC | F | 1 | 1 |  |  |  |  |  |  | 2 |
| 0047 | USB_DP | F |  |  | 1 |  | 1 |  |  |  | 2 |
| 0047 | LIM_IMON | B | 1 |  |  |  |  |  |  |  | 1 |
| 0047 | U1_DVDT | F |  |  |  |  | 1 |  |  |  | 1 |
| 0047 | U1_ILIM | F |  |  |  |  | 1 |  |  |  | 1 |
| 0047 | U1_IMON | F |  |  |  |  | 1 |  |  |  | 1 |
| 0047 | VIN_PROT | F |  |  |  |  | 1 |  |  |  | 1 |
| **0046** | **total** | | 18 | 16 | 0 | 0 | 69 | 34 | 9 | 0 | **146** |
| **0047** | **total** | | 6 | 1 | 47 | 6 | 66 | 0 | 29 | 0 | **155** |

- **SPEC-0046:** mandan F5 (69: pistas anchas que acaban dentro de pads grandes, fuera del centro) y F6 (34: vías de cosido dentro de un pad o a menos de 0,2 mm, sobre todo de GND, VIN_F y +3V3). Los F1 y F2 (34) son tramos a ángulo libre y giros de 90° en GND, VIN_PROT, BUS_24V y +5V_BUCK. No hay F3 ni F4: los tramos de potencia son largos.
- **SPEC-0047:** F3 (47), F4 (6) y F7 (29) son los chaflanes cortos, los dientes y los vértices fuera de rejilla que describe DEC-0037. F5 (66): entradas por el lado del pad o con el vértice dentro.
- **F10:** ninguno. **B.Cu:** 1 (LIM_IMON, F1).
- Lista completa: `rutado.py estilo hardware/v2 --origen … --detalle <archivo>` (7 s).

### 7.2 Copia de 4 capas

`rutado.py capas4 <copia> --gnd GND`:

- **Pila JLC04161H-7628** (JLCPCB, *Impedance calculator* y *PCB capabilities*):

| Capa | Material | Espesor (mm) | εr |
|---|---|---:|---:|
| F.Cu | cobre 1 oz | 0,035 | — |
| — | prepreg 7628 | 0,2104 | 4,4 |
| In1.Cu (L2) | cobre 0,5 oz | 0,0152 | — |
| — | núcleo | 1,065 | 4,6 |
| In2.Cu (L3) | cobre 0,5 oz | 0,0152 | — |
| — | prepreg 7628 | 0,2104 | 4,4 |
| B.Cu | cobre 1 oz | 0,035 | — |

  Máscara: εr 3,8; 0,0152 mm sobre el cobre y 0,0305 entre pistas. Total ≈ 1,59 mm.
- **Zona «L2 GND»** en In1.Cu, sobre todo el contorno, con alivio térmico de 0,3/0,5 mm: 8575 mm² rellenos.
- Las áreas de regla de F y B (de la placa y de las huellas: antena, isla del SHT40) pasan también a In1 e In2. Si no, el DRC da `lib_footprint_mismatch` en U5.
- **DRC de la copia** igual al de 2 capas: 0 errores, 1 aviso (`via_dangling` de VBUS en 124,075; 118,2, que ya estaba), 174 sin conectar y paridad 0.
- **Pendiente:** el área de la isla del SHT40 corta también L2. DEC-0038 pide L2 sin cortes salvo la antena (§7.5).

### 7.3 Impedancia del par USB (F.Cu sobre L2)

| W / S (mm) | A: FD sin máscara | A: FD con máscara y trapecio | B: fórmulas | C: BetterSPICE, sin máscara |
|---|---:|---:|---:|---:|
| 0,30 / 0,20 (**elegido**) | 95,7 | **91,1** | **89,9** | **94,05** |
| 0,35 / 0,20 | 89,1 | 85,0 | 82,9 | — |
| 0,30 / 0,25 | 99,4 | 95,0 | 94,3 | — |

Zdiff en Ω; objetivo 90 Ω ± 10 % (81–99; Espressif, DEC-0038).

- **Método A** (propio, numérico). Laplace 2D cuasi-TEM por diferencias finitas, malla de 3,5 µm. Medio dominio con simetría impar (V = 0 en el eje del par), caja de 1,6 × 1,4 mm con Neumann arriba y a los lados. C = ∫ε|∇V|² con y sin dieléctrico, Z = 1 / (c·√(C·C_aire)) y Zdiff = 2·Z_impar. Trapecio de grabado: cara superior W − 0,0178 mm (0,7 mil, supuesto). Contraste con la microstrip simple (sin máscara): 53,2 Ω frente a 51,4 Ω de Hammerstad-Jensen con W 0,35 mm, y 49,6 frente a 47,7 con W 0,40. Es decir, A da ≈ 3,6 % de más por discretización.
- **Método B.** Hammerstad-Jensen con el ancho efectivo de Wheeler por espesor (Wadell, *Transmission Line Design Handbook*, 1991, §3.5.1) y el acoplamiento de IPC-2141A: Zdiff = 2·Z0·(1 − 0,48·e^(−0,96·S/H)). Con H 0,2104, T 0,035 y εr 4,4: Z0 = 55,7 Ω y Zdiff = 89,9 Ω.
- **Método C** (registro de SPEC-0048, 2026-12-09; reproducido en VAL-0048-01). BetterSPICE 1.1.0, `bspice tline-calc microstrip --diff` (Kirschning-Jansen), W 0,30, S 0,20, H 0,2104, εr 4,4, T 0,035, sin máscara: **94,05 Ω**. Barridos: W 0,28–0,32 a paso 0,5 da 98,8–89,5 Ω; εr 4,2–4,6, 95,8–92,4 Ω.
- **La máscara centra el par** (VAL-0048-01-05). Sin máscara y con el trapecio de grabado (+1,2 %), C sube a ≈ 98 Ω, a 1 Ω del límite alto. Con la máscara de εr 3,8 y 15,2 µm, el método A da −3,9 % si es conforme y −7,3 % si rellena el hueco entre pistas: aplicado a C, ≈ 90,4 y 87,2 Ω (91,5 y 88,3 con el trapecio). Los tres métodos quedan dentro de 81–99 Ω.
- **Elegido: 0,30 / 0,20 mm** (paso de 0,5). Cumple FAB-02 (0,2 / 0,2) y queda dentro de ± 10 % por los dos métodos (91,1 y 89,9). En diagonal, el paso es de 0,5127 mm, para que los vértices caigan en la rejilla: ⌈0,5·√2 / 0,025⌉·0,025 / √2.
- **Calculadora de JLCPCB:** no se ha podido usar. Es una aplicación web sin API pública, y la consulta automática no está permitida. Comprobación pendiente (§7.5).

### 7.4 Muestra: par USB e IS1 rehechos con `generar` sobre la copia de 4 capas

| Comprobación | Resultado | Criterio |
|---|---|---|
| Ancho / separación | 0,30 / 0,20 en todo el par; ≥ 0,5 a las demás redes (regla USB del DRC) | DEC-0038 |
| Δ (D+ − D−), orientación A (A6/A7) | +0,906 mm (38,376 / 37,470) | ± 1 mm |
| Δ, orientación B (B6/B7) | −0,901 mm (35,379 / 36,280) | ± 1 mm |
| Talón de D+ | A6 → B6: 2,997 (en la orientación B) | ≤ 3,5 |
| Talones de D− | A7: 3,485 (orientación B); B7: 2,295 (orientación A) | ≤ 3,5 |
| Vías / cortes de L2 bajo el par | 0 / 0 | DEC-0038 |
| R20, R21, U6 | sin mover | spec |
| DRC | igual que la copia sin muestra (0 errores, 1 aviso previo, 174 sin conectar, paridad 0) | sin errores nuevos |
| `estilo` en USB_* e IS1 | 41 → 3 (F3, explicados abajo) | 0 |
| `margen` de IS1 sobre L2 | mín. 0,77 mm, 0 mm por debajo de 0,75 (antes: 0,77 y 0) | no peor |

- **Longitudes:** `rutado.py longitud`, de centro de pad a centro de pad, por el cobre (Dijkstra), de J2 a U5.13/14 pasando por R20/R21.
- **Igualación.** La diferencia entre orientaciones es fija: dP − dM = (L_A6 − L_B6) − (L_A7 − L_B7) = 2,997 − 1,190 = 1,807 mm. Para cumplir ± 1 en las dos, lo que se añade a D− tiene que caer en [2,877; 3,070] mm.
  - Con F3, una onda achaflanada (patas ≥ 0,5 y chaflán k = 0,375) añade 2h − 4k(2 − √2), con h ≥ 1,25. Dos ondas dan ≥ 3,24 y se salen de la ventana.
  - Ondas trapeciales pequeñas, de 0,828·h cada una (6 de h 0,6), necesitan 14,7 mm de tramo recto junto a J2, y no los hay.
  - Queda **una onda de h 1,925** en el tramo de D− entre J2 y U6, donde el par aún no va acoplado (D+ va por el otro lado de U6). Añade 2,971 mm.
- **«Uniones cortas e iguales»** (DEC-0038, 4). La unión de D+ mide 3,0 mm y el camino A7–B7 de D−, 5,78. El orden de los pads de J2 es B7, A6, A7, B6, a paso 0,5. D+ solo puede unirse por detrás de los pads y D− tiene que ir por delante; con talones ≤ 3,5, dM no llega a dP. Lo que se cumple es el fin de la regla: ± 1 mm en las dos orientaciones, con 0,09 mm de holgura. Pendiente (§7.5).
- **Los 3 F3.**
  - Dos chaflanes de 0,354 en la vuelta de D+ por detrás de A6–B6. Una vuelta de 180° entre carriles separados 1,0 mm necesita ≥ 1,207 mm de desplazamiento para chaflanes de 0,5: es la geometría del conector.
  - Un chaflán de 0,495 en USB_DM, junto a U5.13: R21 no está alineada con U5-13, y eso se resuelve en el paso 3, al alinear R20 y R21 (DEC-0038).
- **IS1.** Misma cadena (U5.18 → R45.2 → R51.1 → C39.1), con 0,25 mm y los F5 y F7 corregidos.
  - El bucle de 0,8 mm hacia el norte en C39.1 se debe a que C39.1 está 0,05 mm fuera del eje de R51.1 (y 87,225 frente a 87,175): en recto saldría un diente (F4). En el paso 3, mover C39 0,05 mm.
  - Sobre el GND de B.Cu (la referencia en 2 capas), el tramo por debajo de 0,75 pasa de 9,46 a 10,71 mm, porque la pista es 1,2 mm más larga. En 4 capas la referencia es L2, donde no hay nada por debajo de 0,75.
- **Lado de U5:** USB_DM y USB_DP (R20/R21 → U5) siguen a 0,2 mm, como redes aparte. Pasan a 0,30/0,20 cuando el paso 3 alinee R20/R21.

### 7.5 Pendiente para el paso 3 o el usuario

1. Comprobar 0,30/0,20 en la calculadora de JLCPCB: JLC04161H-7628, diferencial, L1 con referencia L2, objetivo 90 Ω y S 0,20. Se acepta si da W entre 0,28 y 0,32.
2. DEC-0038, 4, «uniones iguales»: con el pinout de J2 no es posible si los talones son ≤ 3,5. Se propone sustituirlo por «± 1 mm en las dos orientaciones».
3. F3 en el patio de J2: se propone una excepción para la vuelta de D+, con chaflanes de 0,354.
4. Isla del SHT40 en L2 (§7.2): ¿corte, o L2 continuo?
5. Mover C39 0,05 mm (IS1). Alinear R20/R21 con U5-13/14 y llevar USB_DM/DP a 0,30.
6. CC1 (J2.A5): la salida al este queda tapada por el tronco de D−. Saldrá por detrás de los pads con una vía.
7. El script del método A (numpy y scipy) no se versiona: `herramientas/kicad` solo admite la biblioteca estándar y `pcbnew`. Se añade si se admite la dependencia.

### 7.6 Reproducción

1. `rutado.py capas4 <copia>/v2 -o <copia>/v2/esp-riego.kicad_pcb` sobre una copia de `hardware/v2` con `libraries` al lado.
2. `rutado.py generar <copia>/v2 docs/diseno/rutado/muestra-estilo.gen.json -o muestra.json --forzar`. `--forzar` deja pasar los 3 avisos F3 del §7.4; sin él, el código de salida es 1.
3. `rutado.py aplicar <copia>/v2 muestra.json`. Después, el DRC con `kicad-cli` y `rutado.py estilo <copia>/v2 --redes USB_DP,USB_DM,USB_DP_C,USB_DM_C,IS1`.
4. `rutado.py longitud <copia>/v2 --camino "A:D+=J2.A6>R20.1+R20.2>U5.14" --camino "A:D-=J2.A7>R21.1+R21.2>U5.13"`, y lo mismo con B6/B7.
5. `rutado.py margen <copia>/v2 --redes IS1 --plano In1`.

## 8. Plan de 4 capas (paso 3)

Versión 0.3 · 2026-12-09. Imagen: `rutado-plan4.png` (panel A: capas del plan y Freerouting en 4 capas; panel B: piezas movidas, antes y después). Base: la copia de 4 capas del paso 2 (`capas4` + muestra, §7.2 y §7.4). Sustituye, cuando lo apruebe el usuario, la fila FAB-04 de 2 capas de VIGENTES (DEC-0022, DEC-0027, DEC-0028, DEC-0030, DEC-0031, DEC-0032, DEC-0034–DEC-0036). Las reglas citan la guía de rutado v1.1.

### 8.0 Resumen

- **Capas.** L1 (F.Cu) lleva las piezas, la potencia de SPEC-0046, las analógicas y el par USB; L2 (In1.Cu) es el GND continuo de DEC-0038; **L3 (In2.Cu) es la capa de señal**: cruces y recorridos largos, con relleno de GND en lo que quede; **B.Cu se queda como está**: plano de GND, que es la referencia de L3 a 0,21 mm, y las islas térmicas de SPEC-0046 (BUS_24V bajo los BTT, +3V3 de U4, VIN_F), sin pistas de señal.
- **Por qué L3 y no B.Cu.** B.Cu tiene 2 450 mm² de islas que no son GND (BUS arriba 1 103, BUS abajo 743, +3V3 U4 361, VIN_F 244) y son cobre de disipación medido (`rutado.py cobre`, DEC-0025): rutar en B.Cu volvería a los cuellos de 2 capas. L3 está libre, queda entre L2 y el GND de B.Cu (línea *stripline*, guía §3.1) y las vías pasantes ya la atraviesan.
- **Cuellos.** C1–C8, C10 y C11 se resuelven por L3; C2, además, con R33 fuera de la banda IS. C9 (puente de la isla) sigue con 4 pistas en F.Cu, sin alternativa, pero ya no bloquea: las 4 bajan a L3 nada más salir del puente (§8.5).
- **Piezas movidas** (§8.6, imagen panel B): R20 y R21 alineadas con U5-13/14 (talones del lado de U5 a 45°, 0 fallos de `estilo`), C39 0,05 mm y R33 fuera de la banda IS (3,99 mm). DRC de la copia sin errores nuevos.
- **Freerouting en 4 capas** (§8.9), con F.Cu e In2.Cu rutables e In1.Cu y B.Cu como planos: **6 de 185** conexiones sin rutar (5 de la isla del SHT40, que se ruta a mano), frente a 14 (con B.Cu libre, rompiendo FAB-04) y 69 (sin B.Cu) en 2 capas; 1 245 mm de L3.
- **Coste** (§8.11): sin presupuesto automático; los datos exactos del pedido van a PENDIENTE.
- **SPEC-0047** (§8.12): 5 arranques, con la pila, las reglas y las herramientas en el primero.

### 8.1 Uso de cada capa

| Capa | Lleva | No lleva | Referencia de retorno | Fuente |
|---|---|---|---|---|
| L1 F.Cu (1 oz) | Piezas; rellenos de potencia de SPEC-0046; analógicas (IS1–IS5, VIN_SENSE, LIM_IMON) con su filtro, en todo su recorrido salvo el cruce del par USB; par USB entero; CC1, CC2, VBUS; señales locales (IN_HS, DEN_HS, IS_HS, LED_A, BTN1–BTN5, LED_STATUS); +3V3 en tronco y ramas cortas | Relleno general de GND: L2 ya da el retorno (guía §3.1); los rellenos de GND de SPEC-0046 se quedan | L2 a 0,21 mm | DEC-0038; guía §3.1 |
| L2 In1.Cu (0,5 oz) | GND continuo; solo cortes en la antena (MCU-02) y en la isla del SHT40 (AMB-02) | Pistas | — | DEC-0038 y su sección «Tras SPEC-0048, paso 2» |
| L3 In2.Cu (0,5 oz) | Cruces (toda red que cruza una analógica, el par USB o un relleno de potencia); recorridos largos: autopista bajo U5 (EN, I2C, I2C_EXP, EXP_*, +3V3), bus de D-N hacia el este (IN1–IN3, OUT_DEN, LIM_EN, LIM_FLT, I2C, BTN_INT), salida de U1 (LIM_*, LIM_IMON), IN4, IN5 y OUT_DEN al sur, D-SO hacia la expansión; relleno de GND con prioridad 0, cosido | `Power_In`, `Salidas` (DEC-0038, 3); +5V_BUCK, U2_SW y U2_BOOT (lazo del buck, guía §3.5); el par USB | B.Cu (GND) a 0,21 mm; L2 a 1,065 mm | DEC-0038; guía §3.1, §3.4 |
| L4 B.Cu (1 oz) | Plano de GND; islas BUS_24V bajo los BTT, +3V3 de U4 y VIN_F de Q1 (SPEC-0046), sin cambios | Pistas de señal (las de SPEC-0047 pasan a L3, §8.2) | — | VIGENTES (cobre de disipación, DEC-0016, DEC-0025) |

**Anchos en L3** (IPC-2221, capa interior: I = 0,024·ΔT^0,44·A^0,725, A en mil²; cobre de 0,0152 mm = 0,598 mil, pila JLC04161H-7628; ΔT ≤ 10 °C):

| Red | Corriente (restricciones.csv) | Ancho en L1 | Ancho mín. en L3 | ΔT en L3 |
|---|---|---|---|---|
| Señales Default | mA | 0,25 | 0,25 (0,24 A con ΔT 10 °C) | — |
| +3V3, ramas | ≤ 0,15 A (U15) | 0,25 | 0,25 | 3,5 °C |
| +5V hacia U14 / +5V_EXP | 0,44 A | 0,3 | **0,6** | 9,5 °C |
| VBUS | 0,75 A | 0,6 | **1,2** | 10,2 °C |
| +3V3, tronco U4 → U5 | 0,45 A | 0,5 | no va en L3 | — |

VBUS pasa a **1,3 mm** en L3 en SPEC-0047 paso 3 (VAL-0048-01-06): con 1,2 mm el cálculo da 10,1–10,2 °C, por encima de ΔT ≤ 10; con 1,3, 8,9 °C (0,79 A a 10 °C); con 1,25, 9,5 °C. Así está en el `.kicad_dru` («L3: VBUS 1,3 mm») y en `restricciones.csv` (fila «Capas (4 capas)»).

Cada cambio de capa de VBUS y +5V con 2 vías de 0,3/0,6 (≈ 1,4 A por vía con 18 µm de pared, IPC-2221 externa sobre el cilindro; supuesto, sin dato de JLCPCB).

### 8.2 B.Cu, los rellenos de SPEC-0046 y lo rutado en SPEC-0047

- **Islas de B.Cu y rellenos de F.Cu de SPEC-0046:** se quedan, sin bajar anchos ni cobre. L3 pasa bajo los rellenos de F.Cu de potencia (VIN_PROT, BUS, +5V_BUCK) con L2 en medio, que hace de pantalla: es lo que en 2 capas pedía DEC-0030 (D5) con B.Cu bajo VIN_PROT.
- **L3 sobre una isla de B.Cu** (BUS_24V, +3V3 U4, VIN_F): su referencia cercana deja de ser GND. Se cruza en perpendicular y no se corre a lo largo (guía §3.2, aplicada a la referencia de L3); si hay que correr encima, solo una red de flancos lentos frente a su Lc (guía §2) y con el condensador de cosido de la isla a ≤ 5 mm (C27–C31, C45, C46, C19; guía §3.2). Lo mide `margen --pistas In2 --plano B` (§8.10).
- **Lo de SPEC-0047 en B.Cu** (62 mm en 8 redes: EN 28,7, LIM_IMON 11,7, VBUS 7,2, EN_BUCK 4,4, IS4, IS5 y VIN_SENSE 2,8, U2_FB 1,7) pasa a L3. Lo de SPEC-0047 en F.Cu se rehace con `generar` (DEC-0037: 155 de los 301 fallos de forma, §7.1), así que se quita entero salvo la muestra.
- **Vías y cobre de U4:** cada vía de señal que cruza «F +3V3 U4» o «B +3V3 U4» le quita ≈ 0,8 mm² por cara (antipad de Ø 1,0). U4 tiene 455/440 mm²: caben ≈ 9 vías. `rutado.py cobre` tras cada arranque.

### 8.3 Reglas que sustituyen a la fila FAB-04 de 2 capas

| Regla de 2 capas (VIGENTES) | Regla de 4 capas propuesta | Argumento | Comprueba |
|---|---|---|---|
| B.Cu es GND «con pocas pistas y cortas»; F.Cu con rellenos de GND cosidos | B.Cu: GND e islas de SPEC-0046, sin pistas de señal. L3: capa de señal con relleno de GND. F.Cu: sin relleno general de GND | L2 a 0,21 mm lleva el 80 % del retorno a ± 0,65 mm del eje (guía §3.1); las islas de B.Cu son cobre de disipación | DRC (`disallow track` en B.Cu para Default, Power, USB y Analogica) |
| Puentes de B.Cu bajo el par: ≤ 3 mm (≤ 3,6 para IN2–IN5 y VBUS), en perpendicular | Cruce por L3, sin límite de longitud; sin vías bajo el par (DEC-0038) | L2 no se corta (guía §3.2, §4.3); el retorno de la red que cruza cambia a B.Cu con una vía de GND cerca (guía §3.4) | DRC (`disallow via` en el par) |
| D4: analógica cruzada «en ≤ 3 mm y con vías fuera de su banda de margen» | Toda vía de otra red a ≥ 1,375 mm del eje de una analógica de 0,25 mm (0,95 mm de borde a borde): el antipad de L2 (Ø 1,0) queda a ≥ 0,75 mm del borde de la pista. Vías de Power_In, a ≥ 1,775 mm (1,35 de borde a borde) | Margen de 0,75 en L2 = 85 % del retorno dentro (guía §3.1: (2/π)·atan(0,875/0,21)); sin límite de longitud porque L2 no se corta | DRC (regla nueva) y `margen --plano In1` |
| Banda de 0,75 mm medida sobre el GND de B.Cu | Margen ≥ 0,75 mm medido sobre L2 (F.Cu) y sobre B.Cu (tramo en L3) | Ídem | `margen --plano In1`; `margen --pistas In2 --plano B` |
| Analógica: nunca salta; las demás pasan bajo ella | Igual, salvo el cruce del par USB: IS4, IS5, LIM_IMON y VIN_SENSE pasan bajo el par por L3, entre L2 y GND de B.Cu, con vía de GND junto a cada vía de la analógica. LIM_IMON sale de U1 por L3 | El par no admite vías (DEC-0038); en L3 la analógica tiene GND a los dos lados (*stripline*) y L2 la apantalla del par (guía §3.1, §4.4) | DRC (`disallow track` de Analogica en In1 y B.Cu); juicio |
| B.Cu > 10 mm solo en la salida de U1 y en la autopista (≤ 8 pistas) | Sin límite en L3; fuera de la antena (área de regla en In2) y del EPAD de U5 (vías de la huella) | En L3 no se corta ningún plano: el límite de 8 venía de no trocear el GND de B.Cu (DEC-0030) | Área «Antena U5»; DRC |
| Ramales de IS1 e IS2 sobre BUS_24V de B.Cu (DEC-0032) | Sin regla: van sobre L2 | Guía §3.1 | — |
| EN_BUCK y U2_FB cruzan +5V_BUCK con puentes de ≈ 2 mm (DEC-0034); EN_BUCK a R9.2 con 2,4 mm (DEC-0035) | Por L3, en el borde de la caja del buck, sin pasar bajo el nodo SW ni el lazo caliente | Guía §3.5 (TI §3.2) | Juicio; imagen |
| VBUS con 2 puentes de 0,6 × 2 mm sobre el cobre de U4 (DEC-0035), por D-SO con 4,5 mm y por C5 con 3,7 (DEC-0036) | VBUS en F.Cu de J2 a U3; cada cruce, por L3 con 1,2 mm y 2 vías por lado; D-SO va por L3 y VBUS, CC1 y CC2 siguen en F.Cu | IPC-2221 interior (§8.1); guía §4.3 | DRC (`track_width` de VBUS en In2) |
| LIM_EN y LIM_FLT: mover C1 o L1, o B.Cu bajo VIN_PROT ≈ 13 mm y dos puentes sobre IS3 | Por L3 desde U1 hasta U5, bajo los rellenos de VIN_PROT | L2 apantalla (guía §3.1) | — |
| Par USB: puentes «bajo el cuerpo de R20, R21 o U6» (DEC-0028) | Cruces bajo el par por L3, en cualquier punto; sin vías del par | Guía §3b | DRC |

### 8.4 `restricciones.csv`, `.kicad_dru` y clases propuestos

**Clases nuevas** (`.kicad_pro`, por patrón; parámetros de Default salvo lo dicho): `USB` (`/MCU/USB_D*`: pista 0,30, par 0,30/0,20) y `Analogica` (`/IS[1-5]`, `/VIN_SENSE`, `/LIM_IMON`: 0,25/0,2). Las reglas de abajo las usan; Default, Power, Power_In y Salidas no cambian.

**Fila nueva de `restricciones.csv`** (sustituye las excepciones de puentes de las filas 21, 43, 44 y 48, que pasan a citarla):

`Capas (4 capas);;;—;"L3 (In2.Cu): 0,25 mm; +5V y +5V_EXP 0,6 mm; VBUS 1,2 mm (IPC-2221 interior, 0,5 oz, ΔT ≤ 10 °C)";"Vía de otra red a ≥ 0,95 mm de borde a borde de una analógica (1,35 si es Power_In)";;"L1 piezas, potencia, analógicas, par USB y señal local; L2 GND sin pistas; L3 cruces y recorridos largos, con relleno de GND; B.Cu GND e islas de SPEC-0046, sin pistas de señal. Sin Power_In, Salidas, +5V_BUCK, U2_SW ni U2_BOOT en L2 y L3";"Analógicas en L1 salvo el cruce del par USB (L3); margen ≥ 0,75 mm en L2 y, en L3, en B.Cu (guía §3.1)";—;"DRC (.kicad_dru, reglas «4 capas») · rutado.py margen --plano In1 / --pistas In2 --plano B";rutado-diagnostico.md §8, DEC-0038`

**Reglas del `.kicad_dru`** (se añaden; las de separación, en su sitio por valor, de menor a mayor):

```
# 4 capas (DEC-0038; rutado-diagnostico.md §8). L2 = GND sin pistas; L3 = señal; B.Cu = GND e islas de SPEC-0046.
(rule "L2 (In1.Cu): sin pistas"
	(layer "In1.Cu")
	(constraint disallow track))
(rule "Interiores: sin Power_In, Salidas ni el lazo del buck"
	(layer inner)
	(condition "A.NetClass == 'Power_In' || A.NetClass == 'Salidas' || A.NetName == '/Alimentacion/+5V_BUCK' || A.NetName == '/Alimentacion/U2_SW' || A.NetName == '/Alimentacion/U2_BOOT'")
	(constraint disallow track))
(rule "B.Cu: sin pistas de señal"
	(layer "B.Cu")
	(condition "A.NetClass == 'Default' || A.NetClass == 'Power' || A.NetClass == 'USB' || A.NetClass == 'Analogica'")
	(constraint disallow track))
(rule "USB: 0,30 mm, sin vías"
	(condition "A.NetClass == 'USB'")
	(constraint track_width (min 0.28mm) (opt 0.30mm) (max 0.32mm))
	(constraint disallow via))
(rule "L3: VBUS 1,2 mm"
	(layer "In2.Cu")
	(condition "A.NetName == '/VBUS'")
	(constraint track_width (min 1.2mm)))
(rule "L3: +5V y +5V_EXP 0,6 mm"
	(layer "In2.Cu")
	(condition "A.NetName == '+5V' || A.NetName == '/Conectores/+5V_EXP'")
	(constraint track_width (min 0.6mm)))
# Antipad de L2 (Ø 1,0 con 0,2 de separación) a ≥ 0,75 mm del borde de una analógica de 0,25: 1,375 − 0,3 − 0,125.
# Va entre «Power_In: 0,6 mm» y «Salidas: 1 mm».
(rule "Vías a 0,95 mm de las analógicas"
	(condition "A.Type == 'Via' && A.NetName != 'GND' && B.NetClass == 'Analogica' && B.Type == 'Track' && A.NetName != B.NetName")
	(constraint clearance (min 0.95mm)))
# Va detrás de «Salidas: 1 mm» y de su excepción. Antipad de Power_In: Ø 1,8 (0,6 de separación).
(rule "Vías de Power_In a 1,35 mm de las analógicas"
	(condition "A.Type == 'Via' && A.NetClass == 'Power_In' && B.NetClass == 'Analogica' && B.Type == 'Track'")
	(constraint clearance (min 1.35mm)))
```

- La cabecera del `.kicad_dru` pasa a la tabla de JLCPCB de 4 capas (DEC-0016, DEC-0038): «Inner layer via hole to copper clearance» 0,2 mm y anillo de PTH de multicapa 0,15 mm mínimo / 0,20 recomendado (JLCPCB *PCB Capabilities*, consultada el 2026-12-09). El anillo de 0,18 del archivo sigue valiendo.
- La regla «USB: 0,5 mm a otras redes» se queda. «USB_DM» no termina en «N», así que KiCad no lo ve como par diferencial (`diff_pair_gap` no se puede usar): la separación de 0,20 la miden `rutado.py estilo` (F8) y `longitud`.
- **Área «Isla SHT40»:** en In1, In2 y B.Cu, también sin pistas (hoy solo sin vías ni relleno); las 4 pistas van en F.Cu.
- **Prueba de las reglas** (copia de 4 capas del paso 2 con las dos clases nuevas en el `.kicad_pro` y estas reglas al final del `.kicad_dru`): el DRC las lee sin error y disparan donde deben: 17 `items_not_allowed` en las pistas de B.Cu de SPEC-0047, 8 `track_width` en el lado de U5 del par (aún a 0,2 mm) y 14 `clearance` de «Vías a 0,95 mm» en los puentes actuales de las analógicas bajo el par (0,375 mm). Ningún disparo en zonas, pads ni en el resto de la placa.
- La regla de 0,95 vale también entre analógicas: donde IS4, IS5, LIM_IMON y VIN_SENSE bajan juntas a L3 para cruzar el par, sus vías van escalonadas, a ≥ 1,375 mm del eje de la vecina.
- Cada regla, con su caso de disparo y de no disparo en `reglas-disparo.json` (§8.10).

### 8.5 Cuellos C1–C11 en 4 capas

Capacidad en L3 medida con `rutado.py pasillos` sobre la copia de 4 capas, con los mismos cortes del §2 pasados a In2 (`--capa In2`, 0,25/0,2): 17 cortes (`rutado/plan4-cortes-l3.json`), **ninguno con saldo negativo** (T1a y T1b, 9/9; P02, 2/2; el resto con holgura: N04 20/9, W01 45/8, SO1 39/13, C03 23/2, C04 51/2). Los cortes acaban donde acababan en F.Cu, así que en L3 miden de menos.

| # | En 2 capas | En 4 capas | Queda |
|---|---|---|---|
| C1 | Dientes de IS1 e IS2: 9/9 con 4 puentes | Las 9 redes hacia el este van por L3 bajo la banda y los dientes (en L3, con el corte de F.Cu: T1a y T1b 9/9; T1c, T2a y T2b 9/8; más al alargarlo) y suben a la fila R26–R40 con una vía junto a cada pad | Resuelto (L3) |
| C2 | R33 y R34 dentro de la banda IS | R33 sale de la banda (§8.6); IN2 llega por L3. R34 se queda: su pad de IN3 está al sur de la banda y la vía cabe a 1,375 de IS3 | Resuelto (pieza + L3); pide aprobar R33 |
| C3 | Bolsillo de U1 cerrado por los rellenos | LIM_EN, LIM_FLT y LIM_IMON salen por L3 bajo «F VIN_PROT U1/C2» y «F BUS U1» | Resuelto (L3) |
| C4 | LIM_EN y LIM_FLT se cruzan en U5 | LIM_EN baja a L3 junto al pin 23 (vía a ≥ 0,2 del pad); LIM_FLT va en F.Cu a R6.2 por fuera de la vía | Resuelto (L3), sin cambiar GPIO |
| C5 | Columna analógica: D4 frente a la banda | +3V3, +5V y VBUS cruzan por L3 con sus anchos de §8.1; vías a ≥ 1,375 de IS4 y VIN_SENSE | Resuelto (L3) |
| C6 | IN4 e IN5 frente a las vías de C5 | IN4 e IN5 van por L3 desde U5 hasta R29/R30 (P02 en L3: 2/2; P03, 15/5) | Resuelto (L3) |
| C7 | VBUS, CC1 y CC2 cortan D-SO | D-SO (7 redes) baja por L3 bajo U6 y R18/R19; VBUS, CC1 y CC2 siguen en F.Cu (CC1, con vía por detrás de J2, §7.5) | Resuelto (L3) |
| C8 | IN5 y OUT_DEN frente a la bajada de IS4 | Por L3, con las vías fuera del filtro R54/C42 | Resuelto (L3) |
| C9 | Puente de la isla: 4/4 | Igual en F.Cu (la isla no admite vías y L2 se corta bajo ella); al salir del puente (y 146,5) las 4 bajan a L3, así que SO4 deja de contar | Sin cambio: 4/4, la única ruta |
| C10 | Entrada a U18: 6/5 (8 con I2C y BTN_INT) | I2C_SDA, I2C_SCL y BTN_INT llegan por L3 y suben junto a U18: en F.Cu quedan 5/6 | Resuelto (L3) |
| C11 | Autopista: 8/8 por regla | Por L3, sin límite (W01 en L3: 45/8) | Resuelto (L3) |

### 8.6 Movimientos de piezas (los aprueba el usuario: imagen, panel B)

| Pieza | De (mm) | A (mm) | Distancia | Motivo | Comprobación |
|---|---|---|---|---|---|
| R21 (D−, 22 Ω) | (122,900; 103,700) | (125,105; 103,700) | 2,205 | Simetría y alineación con U5-13 (DEC-0038; guía §3b, TI §3.10) | Talones U5 → R21/R20 a 45° (0,375 mm), generados con `generar` (`rutado/plan4-r20r21.gen.json`) y con 0 fallos de `estilo` en las 4 redes del par; R20–R21 a 2,025 entre centros (patios a 0,475, F01 pide 0,1) |
| R20 (D+, 22 Ω) | (125,200; 103,700) | (127,130; 103,720) | 1,930 | Ídem; los 0,005/0,02 mm compensan los 1,27 mm de paso de U5 para que el par baje a paso 0,500 con todos los vértices en la rejilla (F7) | Ídem |
| C39 (100 nF, filtro de IS1) | (151,600; 88,000) | (151,600; 87,950) | 0,050 | C39.1 en el eje de R51.1: quita el bucle de 0,8 mm de IS1 (§7.4) | DRC con el relleno al día: sin errores |
| R33 (100 kΩ, *pull-down* de IN2) | (131,600; 96,400), 90° | (134,050; 93,250), 0° | 3,991 | Fuera de la banda IS (C2); IN2 le llega por L3 | Patios a 0,145 de R32, 0,105 de R26 y 0,135 de SW3 (F01 pide 0,1); la referencia de R33 pisa la de R26 (`silk_overlap`): se recoloca al aplicar |

- R33 no es de desacoplo, filtro ni realimentación: DEC-0026 no lo cubre y se consulta. Un *pull-down* de 100 kΩ vale en cualquier punto de su red.
- DRC de la copia con los 4 movimientos (sin las pistas viejas del par): 0 errores nuevos; 2 `silk_overlap` (R33/R26) y el `via_dangling` de VBUS que ya estaba. Paridad 0.

### 8.7 Redes pendientes por capa (pasos 3 y 4 de SPEC-0047)

174 conexiones sin rutar en la copia del paso 2 (GND 48, +3V3 17, LED_A 6, OUT_DEN 6, IN_HS 5, IS_HS 5, DEN_HS 5, +3V3_EXP 5, EXP_* y EXP_*_J 18, VBUS 4, IN1–IN5 15, +5V_EXP 3, I2C 6, +5V 3, BTN1–BTN5 10, BTN_INT 2, LIM 3, EXP_EN 2, CC1, CC2, I2C_EXP 2, UART 3, ILIM 2, LED_STATUS, Net-(D4-A)), más lo que se rehace (§8.2).

| Grupo | Capa | Notas |
|---|---|---|
| Analógicas IS1–IS5, VIN_SENSE, LIM_IMON y su filtro | F.Cu; L3 solo bajo el par (IS4, IS5, LIM_IMON, VIN_SENSE) y en la salida de U1 (LIM_IMON) | Regeneradas con `generar` (IS1 ya en la muestra) |
| Par USB, CC1, CC2, SH de J2 | F.Cu; CC1 con vía por detrás de J2 a L3 | Par entero de nuevo con R20/R21 movidas; SH a L2 con vías |
| VBUS, +5V, +5V_BUCK, U3_PR1 | F.Cu; cruces por L3 (VBUS 1,2, +5V 0,6) | +5V_BUCK nunca en L3 |
| U2_FB, EN_BUCK, U1_ILIM, U1_DVDT, U1_IMON | F.Cu; FB y EN cruzan por L3 en el borde de la caja del buck | Fuera del nodo SW (guía §3.5) |
| LIM_EN, LIM_FLT | L3 de U1 a U5 | C3, C4 |
| EN, BOOT, I2C, I2C_EXP, EXP_*, +3V3 hacia la expansión | L3 (autopista y D-SO); F.Cu en los extremos | C7, C11 |
| IN1–IN5, OUT_DEN | L3 (bus de D-N; IN4, IN5 y OUT_DEN al sur); F.Cu en los extremos | C1, C2, C6, C8 |
| IN_HS, DEN_HS, IS_HS, LED_A por canal | F.Cu, junto a su BTT | IS_HS a 0,6 mm (regla del `.kicad_dru`) |
| BTN1–BTN5, BTN_INT | F.Cu entre SW3–SW7 y U18; BTN_INT por L3 | C10 |
| UART a J3, LED_STATUS, Net-(D4-A), EXP_*_J, ILIM_*, +3V3_EXP, +5V_EXP | F.Cu local; L3 si cruzan | +5V_EXP en L3 con 0,6 |
| GND (48) | Una vía a L2 junto a cada pad (F6: ≥ 0,2 mm del pad) | Sustituye a los rellenos generales de F.Cu del paso 5 |
| Isla del SHT40 | F.Cu por el puente; L3 desde y 146,5 | ≥ 20 mm hasta el plano, ahora L2 o L3 (filas 57 y 58) |

### 8.8 Corrección de forma (inventario del §7.1)

- **SPEC-0047 (155 fallos):** se quita todo lo rutado de los `paso3*.json` (`aplicar` con `quitar` por red) y se regenera con `generar` según §8.7. Cero fallos al terminar cada arranque.
- **SPEC-0046 (146):** se corrige en sitio sin bajar anchos ni cobre (`rutado.py cobre` antes y después). F6 (34): las vías de cosido salen de los pads o se apartan ≥ 0,2 mm; en 4 capas, las de GND de F.Cu pueden quitarse donde L2 ya une el pad. F5 (69): la entrada de cada pista ancha se rehace por el eje del pad con `generar` (mismo ancho). F1/F2 (34) y F7 (9): tramos regenerados a 45°.
- Excepción vigente: la vuelta de D+ en J2 (F3, 2 × 0,354 mm). `estilo` la lee de un archivo de excepciones (§8.10).

### 8.9 Freerouting en 4 capas

Copia: la del paso 2 (4 capas con la muestra), con `libraries` al lado, en la carpeta temporal (`s48p3/p1`). Antes del DSN se quitan las pistas de B.Cu de SPEC-0047 y todas las vías de sus 8 redes (41 objetos: sus cruces pasan a L3), y se bloquean las 570 pistas y vías que quedan y las huellas. Quedan **185 conexiones sin rutar** (las 174 del paso 2 y 11 de los puentes quitados). El DSN se exporta con `pcbnew.ExportSpecctraDSN` y se le cambia `(layer In1.Cu (type power))` y `(layer B.Cu (type power))`: solo F.Cu e In2.Cu se rutan.

- **Bloqueo** (VAL-0048-01-04): `SetLocked(True)` en cada pista y vía (`board.GetTracks()`) y en cada huella, guardar y volver a cargar la placa antes de `ExportSpecctraDSN`; si no, Freerouting rehace lo existente.
- **Importación:** `pcbnew.ImportSpecctraSES(board, ses)` sobre la copia bloqueada; lo nuevo es lo que queda sin bloquear. Después, relleno de todas las zonas (`ZONE_FILLER`), guardar y DRC JSON de `kicad-cli` (`unconnected_items` y tipos de infracción).
- En SPEC-0048 se hizo con scripts de la carpeta temporal; desde SPEC-0047 paso 3 es `rutado.py factible` (README de `herramientas/kicad`).

| Orden | Sin rutar | Cobre nuevo | DRC del resultado |
|---|---|---|---|
| `java -jar freerouting-2.6.0.jar --gui.enabled=false -de placa.dsn -do placa.ses --router.autorouter.max_passes=30 --router.autorouter.fallback_strategies= --router.optimizer.enabled=false` (24 pases, 7 min; se para por estancamiento) | **6 de 185**: GND, +3V3 ×2, I2C_SDA e I2C_SCL de U13 (isla del SHT40, C9) e I2C_SCL de U18 | F.Cu 1 167 mm; **L3 1 245 mm en 45 redes**; 183 vías | 36 `clearance` de reglas del `.kicad_dru` que Freerouting no lee (IS_HS 0,6: 24; USB 0,5: 12), 5 `copper_edge_clearance` de GND, 2 `track_width` y 2 `connection_width` de IS_HS, 17 `track_dangling` (restos de los puentes quitados) |

- **Comparación** (§5): en 2 capas quedaban 14 de 174 con B.Cu libre (y 1 134 mm de B.Cu nuevo, que rompía FAB-04) y 69 sin B.Cu. En 4 capas, con B.Cu intacto, quedan 6, y 5 son la isla: Freerouting tampoco la rutó en 2 capas. La isla no admite vías ni L2, y sus 4 pistas se dibujan con `generar` (C9).
- **Analógicas en L3:** solo IS4 (15,5 mm), IS5 (9,4), LIM_IMON (9,1) y VIN_SENSE (5,1), en el cruce del par, como dice el plan (§8.3).
- **Lo que no vale como rutado** (Freerouting no lee el `.kicad_dru` ni los rellenos):
  - 70 mm de VIN_PROT (27), OUT (25) y +5V_BUCK (18) en L3: son conexiones que ya hacen los rellenos de F.Cu; la regla «Interiores» las prohíbe;
  - 200 mm de L3 sobre islas de B.Cu que no son GND, sobre todo a lo largo de «B BUS arriba» (OUT_DEN 23, EXP_INT 23, IN5 21, LIM_EN 20…): el plan pide cruzarlas en perpendicular (§8.2). El bus de D-N cabe al sur de la isla, entre y 90 y 97, sobre GND de B.Cu (14 carriles; §8.5);
  - VBUS en L3 con el ancho de clase (0,6), no con 1,2.
- **Lectura:** con la colocación actual y el plan, todo cabe salvo la isla, que se ruta a mano. Es una cota de factibilidad, no el rutado: SPEC-0047 ruta con `generar` y las reglas del §8.4.
- Freerouting 2.6 prueba 6 estrategias más tras estancarse (≈ 6 min cada una) si no se le da `--router.autorouter.fallback_strategies=` vacío; con ellas no mejora (8–11 sin rutar en las dos primeras) y no escribe el SES hasta el final.

### 8.10 Herramientas y `verificar.py`

| Herramienta | Cambio |
|---|---|
| `rutado.py capas4` | Añade el relleno «L3 GND» (In2.Cu, prioridad 0, separación 0,3, mínimo 0,25, alivio 0,3/0,5, sin islas) y pasa a In1, In2 y B.Cu la prohibición de pistas del área «Isla SHT40»; se aplica a `hardware/v2` en el primer arranque |
| `rutado.py margen` | `--pistas F|In2`: mide pistas de L3 sobre `--plano B` (hoy solo F.Cu); por defecto, F sobre In1 |
| `rutado.py pasillos` | `separacion_dru` con las reglas nuevas (vía a analógica 0,95 / 1,35; anchos de L3) |
| `rutado.py estilo` | `--excepciones docs/diseno/rutado/excepciones-estilo.json` (red, regla, caja y DEC), para la vuelta de D+ en J2; F8 mide el paso del par (0,500 recto, 0,5127 en diagonal) |
| `rutado.py cobre` | Sin cambios de método; descuenta ya los antipads de las vías |
| `rutado.py factible` (nueva) | Lo de §8.9 en una orden: bloquea, exporta el DSN con las capas que se le dicen como planos, lanza Freerouting si se le da el `.jar`, importa el SES y cuenta. En los pasos 1 y 3 de SPEC-0048 se usaron scripts temporales; la herramienta se hace en SPEC-0047 paso 3 (VAL-0048-01-04) |
| `disparo.py` / `reglas-disparo.json` | Un caso que dispara, otro que no y uno libre por cada regla del §8.4 |
| `comprobar.py` | Punto `[auto]` nuevo, `layout.capas`: 4 capas con la pila JLC04161H-7628, zona de GND en In1.Cu rellena y sin cortes salvo las dos áreas, y 0 pistas en In1.Cu |
| `verificar.py` | Sin cambios de código: el DRC ya trae las reglas nuevas y `comprobar.py` el punto nuevo |
| `herramientas/pruebas/` (coordinador) | Las clases que dan por hecho 2 capas (`Restricciones`, `Disparo`, Rutado) pasan a la copia de 4 capas |
| Checklist `layout.md` (coordinador) | Líneas 40 y 47: «GND continuo de B.Cu» → «L2 continuo y, en L3, GND de B.Cu»; línea 43: «puente de B.Cu» → «cruce por L3» |

### 8.11 Coste

- **No hay presupuesto automático:** el pedido de JLCPCB es una aplicación web y la consulta automática no está permitida (§7.3). *PCB Capabilities* (consultada el 2026-12-09) da ± 10 % de impedancia y ± 5 % «bajo petición», y no dice si el control tiene cargo; el resto de la página no da precios.
- **Datos para el presupuesto** (PENDIENTE, usuario): JLCPCB, PCB, 100 × 100 mm, FR-4, 1,6 mm, HASL, máscara verde, 1 oz exterior; cantidades 5 y 50; (a) 2 capas, (b) 4 capas, cobre interior 0,5 oz, pila JLC04161H-7628, «Impedance Control: Yes». Anotar el precio de la PCB en cada caso, si «Impedance Control» cambia el precio y el plazo. El montaje Economic no cambia con las capas. Referencia: la PCB de 2 capas cuesta 2 $ (5 uds) y 15 $ (50 uds) por pedido (`estudio-coste.md` §9.1).

### 8.12 Orden de trabajo de SPEC-0047 al reanudarse

| Arranque | Trabajo | Sale con |
|---|---|---|
| 1. Pila, reglas y herramientas | Cambios de §8.10 con su prueba; `capas4` en `hardware/v2` (L2 y L3 GND); clases y `.kicad_dru` del §8.4 con sus casos de disparo; `restricciones.csv`; movimientos del §8.6; se quita lo rutado en SPEC-0047 (`paso3*.json`) | `verificar.py` (DRC 0 errores) y `disparo.py` sin fallos |
| 2. Forma y par | Par USB y analógicas con `generar` (§8.7, filas 1–2); corrección de forma de SPEC-0046 (§8.8) | `estilo` 0 en esas redes y en la potencia; `margen` en L2; `cobre`; `longitud` en las dos orientaciones |
| 3. Paso 3 de SPEC-0047 | VBUS, CC, control de alimentación, LIM_*, EN, BOOT, +3V3, +5V y GND de la zona del módulo | `estilo` 0; DRC sin errores |
| 4. Paso 4 | IN, OUT_DEN, señales de canal, I2C, expansión, BTN, UART, LED | 0 sin conectar salvo GND |
| 5. Paso 5 | Relleno de L3, vías de GND y cosido (antena, borde, L3), `rutado-senales.png` | Criterios de SPEC-0047, con las filas nuevas en lugar de las de 2 capas |

Unos 5 arranques, frente a los 5 que necesitó el paso 3 en 2 capas para 23 conexiones. Antes del primero: DEC con este plan y la spec de SPEC-0047 puesta al día (criterios de aceptación en 4 capas).
