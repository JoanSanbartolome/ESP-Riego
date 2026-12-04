---
id: SPEC-0047
titulo: Rutado de señales, analógica y planos
fase: 4
estado: abierta
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0047-rutado-de-senales-analogica-y-planos
requisitos: [FAB-02, FAB-03, FAB-04, MCU-02, AMB-02]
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
    
    El usuario aprueba la imagen antes del paso 2;
  - **paso 2, zona del módulo:** VIN_SENSE, LIM_IMON, IS1–IS5 y su filtro (R51–R55, C39–C43); USB (USB_DP/DM, USB_DP_C/DM_C, CC1, CC2; SH de J2 a GND con vías) y VBUS hasta U3; EN, BOOT, +3V3 y GND de U5 con su desacoplo; control de alimentación (U2_FB, EN_BUCK, U1_ILIM, U1_DVDT, U1_IMON, LIM_EN, LIM_FLT) y las ramas de +5V, +5V_BUCK y U3_PR1 que faltan;
  - **paso 3, resto de señales:** IN1–IN5, OUT_DEN, IN_HS, DEN_HS, IS_HS y LED_A de cada canal; I2C de la placa hasta U13 y U18; expansión (I2C_EXP_*, EXP_*, EXP_*_J, +3V3_EXP, +5V_EXP, ILIM_3V3, ILIM_5V); BTN1–BTN5 y BTN_INT; UART a J3; LED_STATUS; Net-(D4-A); las ramas de +3V3 y GND que queden;
  - **paso 4, planos y cierre:** rellenos de GND en F.Cu, con prioridad por debajo de las zonas de SPEC-0046 y sin islas sueltas; cosido de vías por toda la placa (alrededor de la zona de la antena, a lo largo del borde y en cada relleno de F.Cu; DEC-0022), sin entrar en la antena ni en la isla; `rutado.py cobre` repetido; imagen `docs/diseno/rutado-senales.png` con F.Cu, B.Cu y las dos juntas.
- Lo que ya se sabe (de SPEC-0046 y de la revisión del coordinador). El plan lo resuelve o propone otra cosa:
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
  - mover piezas, salvo un ajuste de ≤ 1 mm que el rutado necesite o lo que permite DEC-0026, citado en el parte con su motivo;
  - tocar el rutado de potencia de SPEC-0046, salvo para pasar una señal sin bajar ningún ancho ni ningún cobre de su tabla;
  - cambiar reglas del `.kicad_dru` o clases de red, salvo un error que se encuentre, que va a PENDIENTE;
  - el 3D, la serigrafía final y el paquete de fabricación.
- Forma de trabajo: `rutado.py aplicar` sobre una copia; el MCP no hace falta. Los JSON de cada paso se guardan en `docs/diseno/rutado/` para poder retomarlos. Si un paso se acerca a su límite, se entrega `parcial` con lo rutado, el DRC limpio y la lista de lo que falta. Si `test_kicad.py` falla por la placa rutada, el parche va a PENDIENTE (`herramientas/pruebas/` es del coordinador).

## Entradas

- `gestion/decisiones/VIGENTES.md`: filas de colocación y fabricación (FAB-04 con DEC-0022, DEC-0027 y DEC-0028; DEC-0025; DEC-0026).
- `docs/02` v0.11: FAB-02, FAB-03, FAB-04, MCU-02 y AMB-02.
- `docs/diseno/restricciones.csv` (filas de señales, USB, VBUS, I2C, expansión, isla y antena); `mcu.md` §3, §9 y §12; `sensores.md` §5.2, §5.3 y §6; `alimentacion.md` §8; `salidas.md` §11.
- Partes 03 a 05 de SPEC-0046 y VAL-0046-01 (-07 y las propuestas para las checklists).
- `hardware/v2/esp-riego.kicad_dru` y las clases del `.kicad_pro`.
- `herramientas/kicad/README.md`: `rutado.py`, `restricciones.py`, `disparo.py`, `colocacion.py evaluar` y `vista.py`.
- `gestion/checklists/layout.md`: «Señales», «Masa», «Potencia y cargas» y «Fabricación y montaje».

## Entregables

- Paso 1: `rutado-plan.md` y `rutado-plan.png`; parte `01-ing-diseno.md`.
- Pasos 2 y 3: `hardware/v2` con las señales del paso; JSON en `docs/diseno/rutado/`; partes `02` y `03`, con las redes pendientes y la lista de pistas de B.Cu (red, longitud y motivo).
- Paso 4: `hardware/v2` con planos y cosido; `rutado-senales.png`; parte `04`, con el cobre medido de cada fuente de calor.

## Criterios de aceptación

- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 errores, 0 sin conectar y paridad 0.
- [ ] `restricciones.py` da 0 fallos; `disparo.py` corre sin fallos.
- [ ] Ninguna pista, vía ni relleno en la zona de la antena. En la isla del SHT40 y su puente, solo las 4 pistas de U13 y C47, con ≥ 20 mm hasta el plano o con f recalculada y aceptada.
- [ ] Las analógicas van en F.Cu sobre GND continuo de B.Cu hasta U5, con ≥ 0,75 mm de margen, salvo IS4 centrada en su franja, los puentes de DEC-0028 y el tramo inevitable de IS_HS junto al BTT. No cruzan las islas +3V3, VIN_F ni BUS_24V de B.Cu.
- [ ] Par USB en F.Cu, con su ancho, su separación y longitudes iguales (± 1 mm); vías solo si el plan las justifica.
- [ ] Pistas de B.Cu: las del plan y las de DEC-0028 (≤ 3 mm), ninguna bajo el buck.
- [ ] `rutado.py cobre`: las 9 fuentes llegan con su margen después del relleno y el cosido.
- [ ] `colocacion.py evaluar` no da obligatorias nuevas (Q13 U1 ya está anotada).
- [ ] El usuario aprueba `rutado-plan.png` antes del paso 2 y `rutado-senales.png` antes de la validación.

## Plan de validación

Nivel **completo** (layout con analógica, USB y márgenes térmicos justos; DEC-0005), al final del paso 4.

- Se reproduce de forma independiente:
  - que no quedan conexiones sin rutar;
  - el camino sobre GND de B.Cu de cada señal analógica (IS1–IS5, VIN_SENSE y LIM_IMON), con su margen;
  - cada pista de B.Cu frente al plan y a DEC-0028;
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
