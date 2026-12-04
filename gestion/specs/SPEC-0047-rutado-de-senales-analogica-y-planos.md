---
id: SPEC-0047
titulo: Rutado de señales, analógica y planos
fase: 4
estado: abierta
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0047-rutado-de-senales-analogica-y-planos
requisitos: [FAB-02, FAB-04, MCU-02, AMB-02]
depende_de: []
creada: 2026-12-04
cerrada:
validacion:
---

# SPEC-0047 · Rutado de señales, analógica y planos

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

La PCB de la v3.0 (`hardware/v2`) rutada del todo: señales analógicas, de control, de comunicación y de la isla del SHT40, con los rellenos de GND en F.Cu y el cosido de toda la placa. DRC sin conexiones pendientes, la potencia de SPEC-0046 sin degradar y la imagen del rutado aprobada por el usuario. El cierre de la fase 4 (3D y revisión final) queda para la spec siguiente (DEC-0019).

## Alcance

- Incluye:
  - paso 1 (`ing-diseno`), señales:
    - analógicas: VIN_SENSE, LIM_IMON e IS1–IS5 con su filtro junto al pin del módulo, sobre GND continuo de B.Cu (FAB-04, DEC-0022, DEC-0027). IS4 va por el centro de la franja de GND entre «B +3V3 U4» y «B BUS abajo» (VAL-0046-01-07), y VIN_SENSE no cruza la isla +3V3 de B.Cu;
    - control de alimentación: FB, EN, ILIM, dVdT, IMON, LIM_EN, LIM_FLT y EN_BUCK;
    - control de las salidas: IN1–IN5, OUT_DEN y LED de canal;
    - MCU: EN, GPIO0 y pulsadores, LED_STATUS, UART a J3, y +3V3 y GND de U5 con su desacoplo;
    - USB (par diferencial con U6, CC1, CC2 y SHIELD) y VBUS hasta U3. VBUS sale entre +5V y +5V_BUCK con un puente corto en B.Cu (parte 03 de SPEC-0046);
    - I2C de la placa y de la expansión (J10, TCA9554, EXP_INT, EXP_EN, BTN_INT) y GPIO libres según `mcu.md`;
    - isla del SHT40: 4 pistas por el puente entre U16 y H4 (1,8 mm), con la transición a B.Cu justo debajo de y = 146,5 (VAL-0040-01-05; `sensores.md` §6.5);
    - las ramas de +3V3, +5V y GND que quedan a sus consumidores.
  - paso 2 (`ing-diseno`), planos y cierre del rutado:
    - rellenos de GND en F.Cu y cosido de vías en toda la placa, sin entrar en la antena ni en la isla;
    - repetir la medida del cobre de disipación con `rutado.py cobre`, porque U4 (455/440) y U7 (339/330) van justos;
    - imagen del rutado (F.Cu, B.Cu y las dos juntas) en `docs/diseno/rutado-senales.png`.
- Excluye:
  - mover piezas, salvo un ajuste de ≤ 1 mm que el rutado necesite o los de DEC-0026, citados en el parte con su motivo;
  - tocar el rutado de potencia de SPEC-0046, salvo para pasar una señal sin bajar ningún ancho ni ningún cobre de su tabla;
  - cambiar reglas del `.kicad_dru` o clases de red, salvo un error que se encuentre, que va a PENDIENTE;
  - el 3D, la serigrafía final y el paquete de fabricación.

## Entradas

- `gestion/decisiones/VIGENTES.md`: filas de colocación y fabricación; FAB-04 (DEC-0022 y DEC-0027); DEC-0025 y DEC-0026.
- `docs/02` v0.11: FAB-02, FAB-04, MCU-02 y AMB-02.
- `docs/diseno/restricciones.csv` (todas las filas de señales, USB, I2C, isla y antena); `mcu.md` §3 y §12; `sensores.md` §6; `alimentacion.md` §8; `salidas.md` §11.
- Partes 03 a 05 de SPEC-0046 (lo que quedaba sin rutar) y VAL-0046-02 (aviso -07).
- `hardware/v2/esp-riego.kicad_dru` y las clases del `.kicad_pro`.
- `herramientas/kicad/README.md`: `rutado.py`, `restricciones.py`, `disparo.py`, `colocacion.py evaluar` y `vista.py`.
- `gestion/checklists/layout.md`: «Señales», «Masa», «Potencia y cargas» y «Fabricación y montaje».

## Entregables

- Paso 1: `hardware/v2` con las señales rutadas; parte `01-ing-diseno.md`, con las redes que queden pendientes.
- Paso 2: `hardware/v2` con planos y cosido; `rutado-senales.png`; parte `02-ing-diseno.md`, con el cobre medido de cada fuente de calor.

## Criterios de aceptación

- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 errores, 0 sin conectar y paridad 0.
- [ ] `restricciones.py` da 0 fallos; `disparo.py` corre sin fallos.
- [ ] Ninguna pista, vía ni relleno en la zona de la antena; en la isla del SHT40 y su puente, solo las 4 pistas de U13 y C47.
- [ ] Las señales analógicas tienen camino sobre GND continuo de B.Cu hasta U5 y no cruzan las islas +3V3, VIN_F ni BUS_24V de B.Cu, salvo el tramo inevitable de IS_HS junto al BTT.
- [ ] `rutado.py cobre`: las 9 fuentes llegan con su margen después del relleno y el cosido.
- [ ] `colocacion.py evaluar` no da obligatorias nuevas (Q13 U1 ya está anotada).
- [ ] El usuario aprueba `rutado-senales.png` antes de la validación.

## Plan de validación

Nivel **completo** (layout con analógica, USB y márgenes térmicos justos; DEC-0005), al final del paso 2.

- Se reproduce de forma independiente:
  - que no quedan conexiones sin rutar;
  - el camino sobre GND de B.Cu de cada señal analógica (IS1–IS5, VIN_SENSE y LIM_IMON);
  - el cobre de disipación de U4 y U7, contando solo el cobre unido;
  - la geometría del par USB (ancho, separación y longitudes) frente a `restricciones.csv`;
  - que la antena y la isla quedan limpias.
- Por muestreo:
  - vías de cosido en el borde y junto a los conectores;
  - separaciones de `Power_In` en dos cruces de señal;
  - las 4 pistas del puente del SHT40.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-04 | coordinador | Crea la spec (abierta) | | | | |
| 2026-12-04 | coordinador | Abre la spec |  |  |  |  |
