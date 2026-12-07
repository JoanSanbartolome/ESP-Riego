---
id: SPEC-0047
titulo: Rutado de señales, analógica y planos
fase: 4
estado: abierta
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0047-rutado-de-senales-analogica-y-planos
requisitos: [FAB-02, FAB-03, FAB-04, MCU-02, MCU-05, AMB-02]
depende_de: []
creada: 2026-12-04
cerrada:
validacion:
---

# SPEC-0047 · Rutado de señales, analógica y planos

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

Rutar del todo la PCB de la v3.0 (`hardware/v2`): señales analógicas, de control, de comunicación y de la isla del SHT40, con los rellenos de GND en F.Cu y el cosido de toda la placa. Se termina con el DRC sin conexiones pendientes, la potencia de SPEC-0046 sin degradar, y el plan y la imagen del rutado aprobados por el usuario. El cierre de la fase 4 (3D y revisión final) va en la spec siguiente (DEC-0019).

## Alcance

- Incluye (un paso por arranque de `ing-diseno`):
  - **paso 1, plan de rutado, sin rutar:** `docs/diseno/rutado-plan.md` y `rutado-plan.png`, con los pasillos y las capas de cada grupo dibujados sobre una copia (capas User.*, nunca en `hardware/v2`). El plan incluye:
    - cada cruce y cada pista de B.Cu, con su red, su longitud y su motivo;
    - el camino sobre GND de B.Cu de cada señal analógica hasta U5, con ≥ 0,75 mm de margen a cada lado;
    - la solución de los puntos de «Lo que ya se sabe»;
    - el cobre que pierden U4 y U7, si alguna pista pasa por sus zonas.
    
    El usuario aprueba la imagen antes del paso 2. **Hecho:** plan aprobado con D1–D5 (DEC-0029 y DEC-0030);
  - **paso 2, aplicar DEC-0029, sin rutar:**
    - esquema de `hardware/v2` con los GPIO nuevos de las analógicas y PCB sincronizada (ERC 0, paridad 0);
    - giro de U6, R20↔R21, movimientos y giros del §0 del plan, y contornos D3 de las dos zonas de B.Cu, con `rutado.py cobre` repetido;
    - `mcu.md` §5.2, §9 y §12; `restricciones.csv` (fila 54; VBUS 14 y 44 con `Tramo`; fila 43 con C2 y C6; filas de las analógicas con sus pines nuevos); `alimentacion.md` §8 (cuello de VBUS); YAML de ESPHome;
    - `rutado.py margen` en `herramientas/kicad/` (la medida del §3 del plan), con su entrada en el README;
    - con DEC-0031, los filtros de las analógicas en su origen (sin fallos nuevos de N01 ni N02) y el plan corregido: §0 y §2–§4, con los caminos nuevos de las analógicas, su margen medido con `rutado.py margen` y los puentes de IN4 e IN5 (≤ 3,5 mm; ≤ 3,6 para IN2–IN5 con DEC-0032);
    - imagen `docs/diseno/rutado-colocacion.png` con las piezas movidas, que el usuario aprueba antes del paso 3. **Hecho:** aprobada el 2026-12-07, con DEC-0032 y DEC-0033;
  - **paso 3, zona del módulo:** VIN_SENSE, LIM_IMON, IS1–IS5 y su filtro (R51–R55, C39–C43); USB (USB_DP/DM, USB_DP_C/DM_C, CC1, CC2; SH de J2 a GND con vías) y VBUS hasta U3; EN, BOOT, +3V3 y GND de U5 con su desacoplo; control de alimentación (U2_FB, EN_BUCK, U1_ILIM, U1_DVDT, U1_IMON, LIM_EN, LIM_FLT) y las ramas de +5V, +5V_BUCK y U3_PR1 que faltan;
  - **paso 4, resto de señales:** IN1–IN5, OUT_DEN, IN_HS, DEN_HS, IS_HS y LED_A de cada canal; I2C de la placa hasta U13 y U18; expansión (I2C_EXP_*, EXP_*, EXP_*_J, +3V3_EXP, +5V_EXP, ILIM_3V3, ILIM_5V); BTN1–BTN5 y BTN_INT; UART a J3; LED_STATUS; Net-(D4-A); las ramas de +3V3 y GND que queden;
  - **paso 5, planos y cierre:** rellenos de GND en F.Cu, con prioridad por debajo de las zonas de SPEC-0046 y sin islas sueltas; cosido de vías por toda la placa (alrededor de la zona de la antena, a lo largo del borde y en cada relleno de F.Cu; DEC-0022), sin entrar en la antena ni en la isla; las 21 esquinas de ≤ 90° de SPEC-0046 achaflanadas a 45° sin bajar anchos, separaciones ni cobre (DEC-0033); `rutado.py cobre` repetido; imagen `docs/diseno/rutado-senales.png` con F.Cu, B.Cu y las dos juntas.
- Pasos 3 a 5: esquinas a 45° (DEC-0033), comprobadas con `rutado.py angulos`, que se añade en el paso 3 a `herramientas/kicad/` (esquinas de ≤ 90° entre tramos consecutivos de una pista, por red y capa; código 1 si hay alguna). Se ruta según `docs/diseno/rutado-plan.md` (caminos del §3, cruces y B.Cu del §4, soluciones del §5). Una desviación del plan va al parte con su motivo; si toca un cruce, una pista de B.Cu o el margen de una analógica, se para y va a PENDIENTE.
- Paso 3, lo que queda (parte 05; DEC-0036):
  - **Hecho en los partes 04 y 05:** buck (FB, EN y R9.2), VBUS hasta C15 y U3-6, +5V rehecho, U1_IMON, LIM_EN hasta R5, BOOT y los pads de SW1 y SW2.
  - **VBUS de J2 a la columna:** cruza D-SO con un puente de B.Cu de 0,6 × ≈ 4,5 mm al sur de R18 y R19; el puente C5 mide ≤ 3,7 mm, con las vías fuera de la banda de 0,75 de IS4 y VIN_SENSE. Se conecta así la vía oeste de C5, que hoy da el aviso `via_dangling`.
  - **LIM_EN y LIM_FLT al norte:** primero, mover C1 o L1 ≤ 1 mm para abrir x 170,5 en F.Cu, sin tocar el lazo caliente del buck. Si no, la propuesta del parte 05 (B.Cu ≈ 13 mm bajo VIN_PROT, subida bajo U18 y dos puentes sobre IS3, C13).
  - Después: CC1, CC2 y VBUS en J2 (C26, U6-5); +3V3 de C5 a TP3; +5V de C18 a la expansión; EN por la autopista hasta SW1; tronco +3V3 (C5, C6).

- Lo que ya se sabe (de SPEC-0046 y de la revisión del coordinador; el plan lo resuelve en su §5):
  - **Cruce del par USB (DEC-0028):** el par cierra el paso a los pines 1–12 de U5, así que IS1–IS5, IN4, IN5, EN y +3V3 lo cruzan con un puente de B.Cu de ≤ 3 mm, en perpendicular, o bajo el cuerpo de R20, R21 o U6. El par va en F.Cu. La fila del par en `restricciones.csv` («plano de GND continuo debajo») y `mcu.md` §12 citan la excepción.
  - **Orden de D+ y D−:** se invierte dos veces. En J2, A6/B6 (D+) y A7/B7 (D−) se alternan. Entre U6 y U5, R20 (D+) está a la izquierda de R21 (D−), pero el pin 14 (D+) está a la derecha del 13 (D−). Antes que con vías, se resuelve bajo el cuerpo de J2 o entre los pads de R20/R21 (0,84 mm libres), o intercambiando R20 y R21 (DEC-0026). La vía es el último recurso y se anota en `mcu.md` §12 y en `restricciones.csv`.
  - **Pin 5 de U6 (VBUS):** queda entre las salidas de D+ y D−. Sale bajo el cuerpo de U6 o por el lado de J2.
  - **VBUS:** la tabla pide 0,6 mm sin tramo (filas 14 y 44), pero junto a U3-6 (pads de 0,3 mm a 0,5 de paso, entre +5V y +5V_BUCK) solo cabe un cuello de 0,25 mm. Si hace falta, las filas de VBUS se reescriben con `Tramo`, como las de BUS_24V, con el cálculo del cuello para 0,75 A en `alimentacion.md` §8.
  - **Franja de IS4:** la franja de GND de 1,15–1,3 mm entre «B +3V3 U4» y «B BUS abajo» admite una sola pista, centrada: la de IS4 (VAL-0046-01-07). IS5 y VIN_SENSE van por otro camino, o se ensancha la franja recortando «B +3V3 U4» si U4 sigue llegando a 440.
  - **Lado derecho de U5:** VIN_SENSE y LIM_IMON (pines 38 y 39, arriba) vienen del este. Lo previsible es que pasen entre el módulo y «B BUS arriba» (x ≈ 128,8–131,1), por donde también salen hacia el este IN1–IN3, LIM_* e I2C_EXP. En cada cruce, salta a B.Cu la otra red, nunca bajo el recorrido de una analógica; si no se puede, lo dice el plan.
  - **Salida del puente del SHT40:** bajo el puente quedan 1,8 mm entre el borde y U16 (x 100,5–102,3), hasta la separación de 0,8 mm de H4 (y ≈ 152). Caben las 4 pistas, pero no una vía junto a ellas. Bajo U16 hay un canal de ≈ 1,85 mm (y 150,15–152,0) hacia x ≥ 108. Las vías van fuera del área «Isla SHT40».
  - **Longitud de las 4 pistas del SHT40:** ≥ 20 mm (`restricciones.csv`, filas 57 y 58), medidos desde el pad de U13 hasta donde la pista entra en zona con plano en cualquier cara, es decir, la base del puente (y = 146,5). La isla y el puente dan ≈ 12 mm: el resto, en meandro dentro de la isla. B.Cu bajo la pista cuenta como plano. Si no cabe, se calcula f con `sensores.md` §5.2 y va a PENDIENTE.
  - **B.Cu (VIGENTES, FAB-04):** pocas pistas y cortas. Ninguna bajo el buck, bajo el recorrido en F.Cu de una analógica ni sobre las islas +3V3, VIN_F o BUS_24V. Una de más de 10 mm solo si el plan la justifica.
  - **Cobre justo:** U4 455/440 y U7 339/330 (cobre unido). Una pista que pasa por «F +3V3 U4 norte», por «B +3V3 U4» o por el polígono BUS de U7 (IN_HS, DEN_HS, IS_HS) se lo come.
- Excluye:
  - mover piezas, salvo lo que fijan DEC-0029 y DEC-0034 (R2↔C4), un ajuste de ≤ 1 mm que el rutado necesite o lo que permite DEC-0026, citado en el parte con su motivo;
  - tocar el rutado de potencia de SPEC-0046, salvo los contornos D3, los chaflanes de DEC-0033 y para pasar una señal sin bajar ningún ancho ni ningún cobre de su tabla;
  - cambiar valores o MPN, o asignar otros GPIO que los de DEC-0029;
  - cambiar reglas del `.kicad_dru` o clases de red, salvo la excepción del abanico de J2 (DEC-0034) o un error que se encuentre, que va a PENDIENTE;
  - el 3D, la serigrafía final y el paquete de fabricación.
- Forma de trabajo: `rutado.py aplicar` sobre una copia; el MCP solo para el esquema del paso 2, si hace falta. Los JSON de cada paso se guardan en `docs/diseno/rutado/` para poder retomarlos. Si un paso se acerca a su límite, se entrega `parcial` con lo rutado, el DRC limpio y la lista de lo que falta. Si `test_kicad.py` falla por la placa rutada, el parche va a PENDIENTE (`herramientas/pruebas/` es del coordinador).

## Entradas

- `gestion/decisiones/VIGENTES.md`: filas de colocación, fabricación y MCU (FAB-04 con DEC-0022, DEC-0027, DEC-0028, DEC-0030, DEC-0031, DEC-0032, DEC-0034, DEC-0035 y DEC-0036; GPIO con DEC-0029; filtros con DEC-0031; esquinas a 45° con DEC-0033; DEC-0025; DEC-0026).
- `docs/diseno/rutado-plan.md` v0.2, `rutado-colocacion.png` (aprobados) y `docs/diseno/rutado/plan-paso2.json` (vigente).
- `docs/02` v0.11: FAB-02, FAB-03, FAB-04, MCU-02, MCU-05 y AMB-02.
- `docs/diseno/restricciones.csv` (filas de señales, USB, VBUS, I2C, expansión, isla y antena); `mcu.md` §3, §9 y §12; `sensores.md` §5.2, §5.3 y §6; `alimentacion.md` §8; `salidas.md` §11.
- Partes 03 a 05 de SPEC-0046 y VAL-0046-01 (-07 y las propuestas para las checklists).
- `hardware/v2/esp-riego.kicad_dru` y las clases del `.kicad_pro`.
- `herramientas/kicad/README.md`: `rutado.py`, `restricciones.py`, `disparo.py`, `colocacion.py evaluar` y `vista.py`.
- `gestion/checklists/layout.md`: «Señales», «Masa», «Potencia y cargas» y «Fabricación y montaje».

## Entregables

- Paso 1: `rutado-plan.md` y `rutado-plan.png`; parte `01-ing-diseno.md`.
- Paso 2: `hardware/v2` (esquema y PCB) con DEC-0029 aplicada; documentos y YAML de DEC-0029; `rutado.py margen`; `rutado-colocacion.png`; parte `02`, con cada pieza movida y el cobre medido.
- Pasos 3 y 4: `hardware/v2` con las señales del paso; JSON en `docs/diseno/rutado/`; un parte por arranque (`03`, `04`…), con las redes pendientes y la lista de pistas de B.Cu (red, longitud, cruce del plan y base: DEC-0028, DEC-0030 o DEC-0032).
- Paso 5: `hardware/v2` con planos y cosido; `rutado-senales.png`; su parte, con el cobre medido de cada fuente de calor.

## Criterios de aceptación

- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 errores, 0 sin conectar y paridad 0.
- [ ] `restricciones.py` da 0 fallos; `disparo.py` corre sin fallos.
- [ ] Ninguna pista, vía ni relleno en la zona de la antena. En la isla del SHT40 y su puente, solo las 4 pistas de U13 y C47, con ≥ 20 mm hasta el plano o con f recalculada y aceptada.
- [ ] Las analógicas van en F.Cu sobre GND continuo de B.Cu hasta U5, con ≥ 0,75 mm de margen medido con `rutado.py margen`, salvo los puentes de DEC-0028 y DEC-0030, la salida de LIM_IMON bajo VIN_PROT (DEC-0030), los ramales de IS1 e IS2 sobre BUS_24V (DEC-0032) y el tramo inevitable de IS_HS junto al BTT. No cruzan las islas +3V3, VIN_F ni BUS_24V de B.Cu.
- [ ] Par USB en F.Cu, con su ancho, su separación y longitudes iguales (± 1 mm); vías solo si el plan las justifica.
- [ ] Pistas de B.Cu: las del plan, con los puentes de DEC-0028 y DEC-0030 de ≤ 3 mm (≤ 3,6 en IN2–IN5, DEC-0032, y en VBUS, DEC-0034), los dos del buck de DEC-0034, los tres de DEC-0035, los de DEC-0036 (D-SO ≤ 4,5 mm, C5 ≤ 3,7 mm) y solo las dos excepciones largas de DEC-0030 con sus condiciones; ninguna bajo el buck.
- [ ] GPIO de DEC-0029 coherentes en el esquema, la PCB, `mcu.md`, `restricciones.csv` y el YAML.
- [ ] `rutado.py cobre`: las 9 fuentes llegan con su margen después del relleno y el cosido.
- [ ] `rutado.py angulos`: 0 esquinas de ≤ 90° en toda la placa (DEC-0033).
- [ ] `colocacion.py evaluar` no da obligatorias nuevas (Q13 U1 ya está anotada).
- [x] El usuario aprueba `rutado-plan.png` antes del paso 2.
- [x] El usuario aprueba `rutado-colocacion.png` antes del paso 3.
- [ ] El usuario aprueba `rutado-senales.png` antes de la validación.

## Plan de validación

Nivel **completo** (layout con analógica, USB y márgenes térmicos justos; DEC-0005), al final del paso 5.

- Se reproduce de forma independiente:
  - que no quedan conexiones sin rutar;
  - el camino sobre GND de B.Cu de cada señal analógica (IS1–IS5, VIN_SENSE y LIM_IMON), con su margen;
  - cada pista de B.Cu frente al plan, DEC-0028, DEC-0030 y DEC-0032 (las condiciones de la autopista bajo U5 incluidas);
  - las esquinas de toda la placa con `rutado.py angulos` (DEC-0033);
  - la asignación de GPIO de DEC-0029 en el esquema, la PCB, `mcu.md` y el YAML, y GPIO3 solo como entrada;
  - el cobre de disipación de U4 y U7, contando solo el cobre unido;
  - la geometría del par USB (ancho, separación y longitudes) frente a `restricciones.csv`;
  - la longitud de las 4 pistas del SHT40 hasta el plano;
  - que la antena y la isla quedan limpias.
- Por muestreo:
  - vías de cosido en el borde, alrededor de la antena y junto a los conectores;
  - separaciones de `Power_In` en dos cruces de señal;
  - el cuello de VBUS junto a U3.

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
