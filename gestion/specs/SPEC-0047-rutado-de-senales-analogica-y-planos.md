---
id: SPEC-0047
titulo: Rutado de señales, analógica y planos
fase: 4
estado: abierta
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0047-rutado-de-senales-analogica-y-planos
requisitos: [FAB-01, FAB-02, FAB-03, FAB-04, MCU-02, MCU-03, MCU-05, AMB-02]
depende_de: [SPEC-0048]
creada: 2026-12-04
cerrada:
validacion:
---

# SPEC-0047 · Rutado de señales, analógica y planos

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

Rutar del todo la PCB de la v3.0 (`hardware/v2`) en 4 capas (DEC-0038, DEC-0039): señales analógicas, de control, de comunicación y de la isla del SHT40, con L2 de GND continuo, L3 de señal con su relleno de GND y el cosido de toda la placa, y la forma de la guía de rutado (DEC-0037). Se termina con el DRC sin conexiones pendientes, la potencia de SPEC-0046 sin degradar y la imagen del rutado aprobada por el usuario. El cierre de la fase 4 (3D y revisión final) va en la spec siguiente (DEC-0019).

## Alcance

- Hecho en 2 capas: **paso 1**, plan de rutado (`rutado-plan.md` v0.2, DEC-0029, DEC-0030); **paso 2**, GPIO de DEC-0029, U6, R20↔R21, filtros en su origen (DEC-0031) y colocación aprobada (DEC-0032, DEC-0033); **paso 3**, a medias (partes 03–06), en pausa técnica. SPEC-0048 diagnostica el atasco y deja el plan de 4 capas (`docs/diseno/rutado-diagnostico.md` §8), que el usuario aprueba el 2026-12-09 (DEC-0039). Lo rutado en el paso 3 se quita y se rehace.
- Incluye, tras SPEC-0048 (un paso por arranque de `ing-diseno`, orden del §8.12):
  - **paso 3, pila, reglas y herramientas:** cambios de herramientas del §8.10, cada uno con su caso en la batería (la prueba la escribe el coordinador; el parte dice qué casos); `rutado.py capas4` en `hardware/v2` (L2 y L3 de GND, isla del SHT40 sin pistas en In1, In2 y B.Cu); clases `USB` y `Analogica` y reglas «4 capas» del `.kicad_dru` (§8.4) con sus casos en `reglas-disparo.json`; fila «Capas (4 capas)» de `restricciones.csv` y las filas que la citan; movimientos del §8.6 con la referencia de R33 recolocada; se quita lo rutado en `paso3*.json` (`rutado.py aplicar` con `quitar`); de VAL-0048-01: `rutado.py factible` versionado, con el bloqueo, el DSN con planos y la importación del SES escritos en el README (M04); `estilo --excepciones` con la vuelta de D+ en J2 (M03); casos de disparo de las 8 reglas del §8.4, también «USB: sin vías» y «Vías de Power_In a 1,35» (B07); VBUS en L3 con ΔT ≤ 10 °C, porque 1,2 mm da 10,2 °C (B06); el tercer cálculo de impedancia (BetterSPICE, registro de SPEC-0048) en `rutado-diagnostico.md` §7.3 (B05);
  - **paso 4, forma y par:** par USB (con CC1, CC2 y SH de J2) y analógicas con su filtro, con `generar` (§8.7, filas 1 y 2; talones de `rutado/plan4-r20r21.gen.json`); corrección de forma de lo de SPEC-0046 (§8.8) sin bajar anchos ni cobre; con R20 y R21 movidas, la igualación del par se recalcula y se mide en las dos orientaciones: el lado de U5 cambia Δ en +0,876 mm y la holgura era de 0,09 (VAL-0048-01, M01);
  - **paso 5, zona del módulo:** VBUS hasta U3, control de alimentación (U2_FB, EN_BUCK, U1_ILIM, U1_DVDT, U1_IMON, LIM_EN, LIM_FLT), EN, BOOT, +3V3 y GND de U5 con su desacoplo, y las ramas de +5V, +5V_BUCK y U3_PR1 que faltan;
  - **paso 6, resto de señales:** IN1–IN5, OUT_DEN, IN_HS, DEN_HS, IS_HS y LED_A de cada canal; I2C hasta U13; expansión (I2C_EXP_*, EXP_*, EXP_*_J, +3V3_EXP, +5V_EXP, ILIM_3V3, ILIM_5V); UART a J3; LED_STATUS; Net-(D4-A); ramas de +3V3 y GND que queden;
  - **sin pulsadores (DEC-0040, 2026-12-14, lo hace el coordinador por excepción del usuario):** EXP-03 retirado (`docs/02` v0.14); fuera del esquema el bloque «Pulsadores manuales» de la hoja de conectores y `BTN_INT` (U5.32, GPIO39, queda sin conectar); fuera de la PCB las huellas, las pistas de BTN* y los cabos de +3V3 de U18, C52 y R79 (el +3V3 de R13 se queda). Huellas que cambian frente a `main`: SW3–SW7, U18, R79 y C52 (borradas).
  - **paso 6, grupo 4a (2026-12-14, coordinador, colocación aprobada por el usuario con imagen):** R34 junto a R28 (vía sobre IN3 de L3), R35 y R36 al este de U5 (y 100,6), para rutar IN3, IN4, IN5 y OUT_DEN-S sin cruces bajo U5 (`docs/diseno/rutado/paso6d-g4a.gen.json`). Huellas que cambian frente a `main`: R34, R35 y R36 (movidas).
  - **paso 7, planos y cierre:** relleno de GND de L3, una vía a L2 junto a cada pad de GND, cosido (antena, borde y L3) sin entrar en la antena ni en la isla, `rutado.py cobre` repetido e imagen `docs/diseno/rutado-senales.png` (F.Cu, L3 y B.Cu, y juntas).
- Cada red, en la capa del §8.7, dibujada con `rutado.py generar` (no vértice a vértice) y con `rutado.py estilo` a 0 al terminar cada paso, salvo las excepciones de VIGENTES (vuelta de D+ en J2). Una desviación del plan va al parte con su motivo; si toca un cruce de una analógica, el par USB, B.Cu o un cobre de disipación, se para y va a PENDIENTE.
- Lo que ya se sabe (sigue valiendo en 4 capas):
  - **Isla del SHT40 (C9):** las 4 pistas de U13 y C47 van en F.Cu por el puente; bajo él quedan 1,8 mm entre el borde y U16 (VAL-0040-01-05). Bajan a L3 al salir del puente (y 146,5). ≥ 20 mm hasta el plano (filas 57 y 58), contando L2 o L3 como plano; si no caben, f con `sensores.md` §5.2, a PENDIENTE.
  - **VBUS junto a U3-6:** solo cabe un cuello de 0,25 mm entre +5V y +5V_BUCK; las filas de VBUS llevan `Tramo` (`alimentacion.md` §8).
  - **Cobre justo:** U4 455/440 y U7 339/330 (cobre unido). Cada vía de señal en «F/B +3V3 U4» le quita ≈ 0,8 mm² por cara (caben ≈ 9); una pista por el polígono BUS de U7 se lo come.
- Excluye:
  - mover piezas, salvo las del §8.6 (DEC-0039), un ajuste de ≤ 1 mm que el rutado necesite o lo que permite DEC-0026, citado en el parte con su motivo;
  - tocar el rutado de potencia de SPEC-0046, salvo la corrección de forma del §8.8 y para pasar una señal, sin bajar ningún ancho ni ningún cobre de su tabla;
  - cambiar valores o MPN, o asignar otros GPIO que los de DEC-0029;
  - cambiar reglas del `.kicad_dru` o clases de red distintas de las del §8.4; un error que se encuentre va a PENDIENTE;
  - el 3D, la serigrafía final y el paquete de fabricación.
- Forma de trabajo: `rutado.py generar` y `aplicar` sobre una copia; el MCP no hace falta. Los JSON de cada paso se guardan en `docs/diseno/rutado/` para poder retomarlos. Si un paso se acerca a su límite, se entrega `parcial` con lo rutado, el DRC limpio y la lista de lo que falta. Si `test_kicad.py` falla por la placa, el parche va a PENDIENTE (`herramientas/pruebas/` es del coordinador).

## Entradas

- `gestion/decisiones/VIGENTES.md`: filas de colocación, MCU y fabricación (4 capas y par USB con DEC-0038; uso de capas, cruces y clases con DEC-0039; forma y generador con DEC-0037; GPIO con DEC-0029; filtros con DEC-0031; DEC-0025; DEC-0026).
- `gestion/informes/VAL-0048-01.md` (M01, M03, M04, B05–B07).
- `docs/diseno/rutado-diagnostico.md` §7 y §8 (v0.3) y `rutado-plan4.png`; `docs/diseno/guia-rutado.md` v1.1; `docs/diseno/rutado/plan4-r20r21.gen.json` y `muestra-estilo.gen.json`. `rutado-plan.md` v0.2 solo como referencia de caminos en F.Cu.
- `docs/02` v0.14: FAB-01, FAB-02, FAB-03, FAB-04, MCU-02, MCU-03, MCU-05 y AMB-02.
- `docs/diseno/restricciones.csv`; `mcu.md` §3, §9 y §12; `sensores.md` §5.2, §5.3 y §6; `alimentacion.md` §8; `salidas.md` §11.
- `hardware/v2/esp-riego.kicad_dru` y las clases del `.kicad_pro`.
- `herramientas/kicad/README.md`: `rutado.py` (`capas4`, `generar`, `aplicar`, `estilo`, `margen`, `pasillos`, `longitud`, `cobre`), `restricciones.py`, `disparo.py`, `colocacion.py evaluar` y `vista.py`.
- `gestion/checklists/layout.md` v13: «Señales», «Masa», «Potencia y cargas» y «Fabricación y montaje».

## Entregables

- Paso 3: `hardware/v2` con la pila, las reglas, las clases y los movimientos, y sin lo rutado en el paso 3; herramientas del §8.10 con su entrada en el README; `restricciones.csv` y `reglas-disparo.json`; parte, con los casos de prueba que pide.
- Pasos 4 a 6: `hardware/v2` con las redes del paso; JSON de `generar` en `docs/diseno/rutado/`; un parte por arranque, con las redes pendientes y las vías de cada analógica.
- Paso 7: `hardware/v2` con planos y cosido; `rutado-senales.png`; su parte, con el cobre medido de cada fuente de calor.

## Criterios de aceptación

- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 errores, 0 sin conectar y paridad 0; `comprobar.py layout.capas` correcto.
- [ ] `restricciones.py` da 0 fallos; `disparo.py` corre sin fallos, con los casos de las reglas «4 capas».
- [ ] `rutado.py estilo`: 0 fallos en toda la placa, salvo las excepciones de VIGENTES.
- [ ] Ninguna pista, vía ni relleno en la zona de la antena. En la isla del SHT40 y su puente, solo las 4 pistas de U13 y C47 en F.Cu, con ≥ 20 mm hasta el plano o con f recalculada y aceptada.
- [ ] Analógicas en F.Cu con ≥ 0,75 mm de margen sobre L2 (`rutado.py margen --plano In1`); en L3, solo los tramos de DEC-0039, con su margen sobre B.Cu (`--pistas In2 --plano B`) y una vía de GND junto a cada vía.
- [ ] Par USB según VIGENTES: 0,30 / 0,20 mm, talones ≤ 3,5 mm, ± 1 mm en las dos orientaciones de J2 (`rutado.py longitud`), sin vías y a ≥ 0,5 mm de otras redes.
- [ ] B.Cu sin pistas de señal; L2 sin pistas; L3 sin `Power_In`, `Salidas` ni el lazo del buck.
- [ ] `rutado.py cobre`: las 9 fuentes llegan con su margen después del relleno y el cosido.
- [ ] GPIO de DEC-0029 coherentes en el esquema, la PCB, `mcu.md`, `restricciones.csv` y el YAML.
- [ ] `colocacion.py evaluar` no da obligatorias nuevas (Q13 U1 ya está anotada).
- [x] El usuario aprueba `rutado-plan.png` antes del paso 2 y `rutado-colocacion.png` antes del paso 3.
- [x] El usuario aprueba el plan de 4 capas y sus movimientos (SPEC-0048, DEC-0039).
- [ ] El usuario aprueba `rutado-senales.png` antes de la validación.

## Plan de validación

Nivel **completo** (layout con analógica, USB y márgenes térmicos justos; DEC-0005), al final del paso 7.

- Se reproduce de forma independiente:
  - que no quedan conexiones sin rutar;
  - la pila (4 capas, JLC04161H-7628), L2 sin pistas ni cortes salvo las dos áreas y B.Cu sin pistas de señal;
  - el camino de cada señal analógica (IS1–IS5, VIN_SENSE y LIM_IMON) con su margen sobre L2, y sus tramos de L3 frente a DEC-0039;
  - la forma de toda la placa con `rutado.py estilo`;
  - la asignación de GPIO de DEC-0029 en el esquema, la PCB, `mcu.md` y el YAML, y GPIO3 solo como entrada;
  - el cobre de disipación de U4 y U7, contando solo el cobre unido;
  - el par USB (ancho, separación, talones y longitudes en las dos orientaciones) frente a VIGENTES;
  - la longitud de las 4 pistas del SHT40 hasta el plano;
  - que la antena y la isla quedan limpias.
- Por muestreo:
  - vías de cosido en el borde, alrededor de la antena y junto a los conectores;
  - separaciones de `Power_In` en dos cruces por L3 y las vías junto a una analógica;
  - el cuello de VBUS junto a U3 y el ancho de VBUS y +5V en L3.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-04 | coordinador | Crea la spec (abierta) | | | | |
| 2026-12-04 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-04 | coordinador | Rehace el alcance antes de encargar: plan de rutado y 4 pasos, con lo que ya se sabe (DEC-0028) |  |  |  |  |
| 2026-12-04 | ing-diseno | plan de rutado (paso 1): F1–F3 y propuesta D1–D5 | 01-ing-diseno | 254843 | 93 | 67 |
| 2026-12-04 | coordinador | El usuario aprueba el plan con D1–D5 (DEC-0029, DEC-0030); se añade el paso 2 para aplicar DEC-0029 y los pasos de rutado pasan a 3–5 |  |  |  |  |
| 2026-12-04 | ing-diseno | paso 2: GPIO de DEC-0029, U6, R20↔R21, SW3–SW7 y contornos D3; filtros pendientes de N01 | 02-ing-diseno | 196530 | 152 | 105 |
| 2026-12-04 | coordinador | El usuario decide los filtros en su origen y puentes de IN4/IN5 de ≤ 3,5 mm (DEC-0031); el paso 2 sigue con la misma instancia |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 2 (cont.): filtros en su origen (DEC-0031), plan v0.2 y rutado.py margen corregido | 02-ing-diseno | 221964 | 140 | 48 |
| 2026-12-07 | coordinador | El usuario decide puentes de IN2–IN5 de ≤ 3,6 mm y ramales de IS1/IS2 sobre BUS_24V (DEC-0032), aprueba la colocación y pide esquinas a 45° (DEC-0033) |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 3 (1.ª parte): analógicas, par USB y GND/+3V3/EN de U5; rutado.py angulos | 03-ing-diseno | 272392 | 75 | 21 |
| 2026-12-07 | coordinador | El usuario decide el abanico de J2 con VBUS ≤ 3,6 mm, los puentes de EN_BUCK/U2_FB y el intercambio de R2 y C4 (DEC-0034); el paso 3 sigue con la misma instancia |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 3 (cont.): abanico de J2 en el .kicad_dru, R2↔C4 y U1_ILIM/U1_DVDT; VBUS y FB del buck pendientes | 03-ing-diseno | 67454 | 23 | 12 |
| 2026-12-07 | coordinador | Resto del paso 3: FB/EN del buck y VBUS rehaciendo U2_VCC y la rama de +5V de SPEC-0046 (sin B.Cu nuevo); nuevo arranque |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 3 (cont.): FB y EN del buck con puentes de DEC-0034, U3_PR1 y +5V_BUCK; rutado.py quitar | 04-ing-diseno | 305905 | 48 | 28 |
| 2026-12-07 | coordinador | El usuario decide los puentes de VBUS sobre el cobre de U4 y de EN_BUCK hasta R9 (DEC-0035); prueba de rutado.py quitar; nuevo arranque |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 3 (cont.): puentes de DEC-0035, +5V rehecho, U1_IMON, LIM_EN, BOOT y SW1/SW2; D-SO, C5 y LIM_FLT pendientes | 05-ing-diseno | 358878 | 60 | 29 |
| 2026-12-07 | coordinador | El usuario decide el puente de VBUS bajo D-SO, C5 de ≤ 3,7 mm y la salida de LIM_EN/LIM_FLT moviendo C1 o L1 (DEC-0036); nuevo arranque |  |  |  |  |
| 2026-12-07 | ing-diseno | paso 3 (cont.): puente C5 de VBUS (3,7 mm) y EN por la autopista; D-SO, IN4/IN5 y LIM en U5 pendientes | 06-ing-diseno | 68246 | 52 | 44 |
| 2026-12-07 | coordinador | Pausa técnica a petición del usuario (paso 3 a medias, 174 sin conectar): los fallos y las decisiones se recogen en SPEC-0048 |  |  |  |  |
| 2026-12-09 | coordinador | Spec puesta al día para 4 capas (DEC-0038, DEC-0039; `rutado-diagnostico.md` §8.12): pasos 3–7 nuevos, criterios y plan de validación en 4 capas; lo rutado en el paso 3 se rehace |  |  |  |  |
| 2026-12-09 | coordinador | Hallazgos de VAL-0048-01 que tocan a esta spec, en los pasos 3 (M03, M04, B05–B07) y 4 (M01) |  |  |  |  |
| 2026-12-09 | ing-diseno | paso 3: 4 capas en hardware/v2, clases y reglas, movimientos de DEC-0039 y herramientas | 07-ing-diseno | 141507 | 164 | 38 |
| 2026-12-09 | coordinador | Pruebas en 4 capas (f2e6a34) y checklist v14. El usuario acepta como excepciones las obligatorias de R33 (N01 con R26, SW3 y R32; T12 de R26; Q13 de U7), en DEC-0039 «Tras SPEC-0047, paso 3» |  |  |  |  |
| 2026-12-09 | ing-diseno | paso 4: par USB con CC y VBUS, analógicas con su filtro y vías de GND; restricciones mide fuera de los pads propios | 08-ing-diseno | 129615 | 106 | 47 |
| 2026-12-09 | ing-diseno | paso 4, 2.a parte: forma de la potencia de SPEC-0046 rehecha con generar (estilo 0), relleno F GND U1 | 09-ing-diseno | 291348 | 63 | 23 |
| 2026-12-10 | ing-diseno | paso 5: zona del módulo (VBUS a U3, control de alimentación, EN, BOOT, +3V3 y GND de U5, ramas de +5V); falta VBUS entre los grupos de J2 | 10-ing-diseno | 160315 | 132 | 69 |
| 2026-12-10 | ing-diseno | paso 6, 1.a parte: VBUS de J2 por L3, canales 1-3 y 5, pulsadores y LED; el resto pide replanificar | 11-ing-diseno | 297327 | 69 | 31 |
| 2026-12-10 | ing-diseno | paso 6: plan del resto (rutado-plan6), sin rutar; decisiones P1-P6 para el usuario | 12-ing-diseno | 493918 | 61 | 56 |
| 2026-12-10 | ing-diseno | paso 6, resto: grupos 1-3 (J2, VBUS-B y +5V, norte de U5, bus D-N); 138 sin conectar | 13-ing-diseno | 210896 | 107 | 57 |
| 2026-12-14 | ing-diseno | paso 6, resto: canales 4-5 (P3), U18 y BTN (P1, P5, P6), OUT_DEN-S; grupo 4 parado en N2; 122 sin conectar | 14-ing-diseno | 260326 | 112 | 68 |
