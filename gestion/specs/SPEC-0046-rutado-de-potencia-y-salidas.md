---
id: SPEC-0046
titulo: Rutado de potencia y salidas
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0046-rutado-de-potencia-y-salidas
requisitos: [FAB-01, FAB-02, FAB-03, FAB-04, REL-05, ALI-12, MCU-02, AMB-02]
depende_de: []
creada: 2026-12-03
cerrada: 2026-12-04
validacion: VAL-0046-02
---

# SPEC-0046 · Rutado de potencia y salidas

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

La PCB de la v3.0 (`hardware/v2`, b5) con la potencia y las salidas rutadas según la tabla de restricciones y DEC-0022, con el cobre de disipación de 1 oz (D6) comprobado, y con la imagen del rutado aprobada por el usuario. El rutado de la parte analógica y de las señales queda para la spec siguiente.

## Alcance

- Incluye:
  - paso 1 (`ing-diseno`), antes de rutar:
    - ancho de las ramas de BUS_24V a D3 y C6, y de las de VIN_PROT a R9, R14, D1, TP1 e IN_SYS de U1, que ninguna tabla da (VAL-0042-01-02), con su cálculo o su fuente; filas nuevas en `docs/diseno/restricciones.csv`, y que `restricciones.py` y `disparo.py` las lean.
  - paso 2 (`ing-diseno`), rutado:
    - entrada y protección (J1, F1, Q1, D1, D2, U1, C1, C2, JP1) y el bus BUS_24V hasta los 5 BTT, con C45 y C46;
    - las 5 salidas: OUT_n a su borne, con R_OL, C_OUT y la rueda libre D12–D16, y el retorno GND de cada borne;
    - lazo de conmutación del buck (U2, L1, C7, C8, C11, C12, C22) y raíles +5V y +3V3 hasta los pines de entrada y salida de U3 y U4, con su desacoplo;
    - cara inferior según DEC-0022: plano GND y los polígonos BUS_24V bajo cada fila de BTT con las vías térmicas de su EP, el cobre de las pestañas de U4 y Q1, y el cosido de vías junto a J1, D2, U1, U2 y el retorno de cada borne;
    - en F.Cu, solo los rellenos de GND que necesiten estas redes; el relleno y el cosido de toda la placa van en la spec siguiente;
    - cobre de disipación medido sobre la PCB rutada: ≥ 300 mm² + 10 % en cada BTT6050, ≥ 4,4 cm² entre las dos caras en U4 (DEC-0025), y lo que piden `alimentacion.md` §5 y §8 para U1, Q1 y U2 (+5 % en U2). Si con 1 oz no se llega, se propone 2 oz con su coste (DEC-0019) y el paso se entrega `parcial`;
    - imagen del rutado (F.Cu, B.Cu y las dos juntas) en `docs/diseno/rutado-potencia.png`.
- Excluye:
  - señales analógicas (VIN_SENSE, LIM_IMON, IS1–IS5), I2C, USB, UART, GPIO y botones; las pistas de señal de los BTT (IN_n, DEN, IS_n);
  - mover piezas, salvo un ajuste de ≤ 1 mm que el rutado necesite o los de DEC-0026, citados en el parte con su motivo, y C3 (y C1 y C2 si cabe) junto a IN e IN_SYS de U1 (SLVSE94G p. 38; decisión del usuario del 2026-12-03); C9 en vertical junto a los pines 7–8 de U2 y L1 1 mm, para rutar BOOT y SW (decisión del usuario del 2026-12-03), con las piezas que estorben y la evaluación de `colocacion.py` sin fallos obligatorios;
  - cambiar reglas del `.kicad_dru` o clases de red, salvo un error que se encuentre, que va a PENDIENTE.

## Entradas

- `gestion/decisiones/VIGENTES.md` (filas de salidas, colocación y fabricación; FAB-04 por DEC-0022; cobre de 1 oz, provisional).
- `docs/02` v0.11: FAB-01 a FAB-04, REL-05, ALI-12, MCU-02 y AMB-02.
- `docs/diseno/restricciones.csv`; `salidas.md` §6 y §11; `alimentacion.md` §5 y §8; `mcu.md` §3 y §12 (zona de la antena); `sensores.md` §6.5 (isla, sin cobre hasta y = 146,5).
- `hardware/v2/esp-riego.kicad_dru` y las clases del `.kicad_pro`.
- `herramientas/kicad/README.md`: `restricciones.py`, `disparo.py`, `colocacion.py evaluar` (cobre de disipación) y `vista.py`.
- `gestion/checklists/layout.md`: «Potencia y cargas», «Masa» y «Fabricación y montaje».

## Entregables

- Paso 1: `restricciones.csv` con las filas nuevas; parte `01-ing-diseno.md`.
- Paso 2: `hardware/v2` rutada en lo que incluye el alcance; `rutado-potencia.png`; parte `02-ing-diseno.md`, con el cobre de cada fuente de calor y las redes que quedan sin rutar.

## Criterios de aceptación

- [ ] Las ramas de BUS_24V y VIN_PROT tienen ancho en `restricciones.csv`, con su origen.
- [ ] Las redes del alcance no tienen conexiones pendientes en el DRC, y ninguna pista ni zona del alcance entra en la zona de la antena ni en la isla del SHT40 y su puente.
- [ ] `restricciones.py` da 0 fallos en las redes del alcance, y `disparo.py` corre sin fallos.
- [ ] El cobre de disipación de cada BTT6050, U4, U1, Q1 y U2 llega a su cifra con el margen de VIGENTES, medido sobre la PCB rutada.
- [ ] B.Cu es GND salvo lo que permite DEC-0022, sin cortes bajo el buck.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 errores y paridad 0; los «sin conectar» son solo de redes fuera del alcance.
- [ ] El usuario aprueba `rutado-potencia.png` antes de la validación.

## Plan de validación

Nivel **completo** (layout de potencia, con márgenes térmicos justos; DEC-0005), al final del paso 2.

- Se reproduce de forma independiente: los anchos nuevos del paso 1; el cobre de disipación de los BTT6050 y de U4; que las redes del alcance no tienen pendientes; FAB-04 leído con DEC-0022.
- Por muestreo: vías por cambio de capa en las pistas de potencia; separaciones de la clase `Salidas` en dos bornes; cosido junto a J1 y U2.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-03 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-03 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-03 | ing-diseno | paso 1: anchos de las ramas de BUS_24V (D3 y C6 a 2,0 mm) y VIN_PROT (0,25 mm) | 01-ing-diseno | 212092 | 53 | 13 |
| 2026-12-03 | ing-diseno | paso 2 (parcial): rutado.py; U4 no llega a 440 mm² por cara con 1 oz | 02-ing-diseno | 121671 | 82 | 23 |
| 2026-12-03 | ing-diseno | paso 2: potencia y salidas rutadas; cobre de las 9 fuentes con 1 oz; C9/BOOT sin rutar | 03-ing-diseno | 327135 | 175 | 120 |
| 2026-12-03 | ing-diseno | paso 2b: BOOT y SW de C9 rutados; C9, L1 y C12 movidos (DEC-0026) | 04-ing-diseno | 47959 | 25 | 11 |
| 2026-12-03 | ing-validacion | VAL-0046-01 — RECHAZADO (1 A, 3 M, 4 B) | VAL-0046-01 | 310965 | 85 | 22 |
| 2026-12-04 | ing-diseno | paso 3: cosido de J1 y bornes, C2/C45/C46 a 2 mm, rutado.py cobre solo unido, 3×3 vías en U1, Q13 anotada, F SW | 05-ing-diseno | 198441 | 73 | 22 |
| 2026-12-04 | ing-validacion | VAL-0046-02 — APROBADO_CON_OBSERVACIONES | VAL-0046-02 |  | 20 | 5 |
| 2026-12-04 | coordinador | Cierra la spec | VAL-0046-02 (APROBADO_CON_OBSERVACIONES) |  |  |  |
