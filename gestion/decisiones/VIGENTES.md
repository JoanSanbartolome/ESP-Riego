# Decisiones vigentes

Una regla por fila, sacada del texto de un DEC o de sus secciones «Tras …», sin otra posterior que la contradiga (SPEC-0039). Los agentes leen esta tabla y no los DEC sueltos, salvo que la spec los cite. Los DEC no se reescriben: su frontmatter dice `aceptada`, `modificada` (con `modificada_por`) o `sustituida`. La comprueba `python herramientas/gestion.py comprobar`.

| tema | regla vigente | DEC | requisitos |
|---|---|---|---|
| orquestación | Un coordinador y agentes en estrella: los agentes no se comunican entre sí y toda orden y entrega pasa por el coordinador y por archivos del repositorio. | DEC-0001 | — |
| orquestación | Una rama por spec (`spec/SPEC-NNNN-<slug>`), integrada en `main` con `merge --no-ff` solo con `APROBADO` o `APROBADO_CON_OBSERVACIONES`. | DEC-0001 | — |
| orquestación | El usuario aprueba el desglose de cada fase, las etiquetas de hito y los push a GitHub (nota 1). | DEC-0001 | — |
| orquestación | Los commits llevan los trailers del proyecto (`Spec`, `Agente`, `Requisitos`, `Log`, `Validacion`), que valida el hook `commit-msg`. | DEC-0001 | — |
| orquestación | Revisión independiente: quien diseña no valida, y validación revisa los artefactos con checklists versionadas. | DEC-0001, DEC-0009 | — |
| orquestación | Una spec por bloque o por hito de layout, con pasos internos, comprobaciones automáticas entre pasos y una sola validación al final. | DEC-0009 | — |
| orquestación | Validación por niveles: `ligero` para texto, documentación, proceso y correcciones; `completo` para piezas, esquema, layout y fabricación; ante la duda, completo. | DEC-0005 | — |
| orquestación | El coordinador repasa la spec con su checklist antes de encargarla, y el autor repasa la de su trabajo antes de entregar. | DEC-0005 | — |
| orquestación | Las M que afectan a la spec siguiente se corrigen antes del merge; las B y las M que no bloquean van a la spec de mantenimiento de la fase. | DEC-0005 | — |
| orquestación | Las ediciones del coordinador en su zona se hacen sin agente ni validación propia, salvo que cambien `docs/02`, que pasa por una spec con validación ligera. | DEC-0005 | — |
| orquestación | Las correcciones y revalidaciones continúan la misma instancia del agente (`SendMessage`); un paso nuevo arranca otra. | DEC-0009 | — |
| orquestación | Cada hecho se registra en el parte (40 líneas como máximo), el informe y el commit; `ESTADO.md` sustituye al diario y validación no escribe parte. | DEC-0009 | — |
| orquestación | El trámite del coordinador va por `gestion.py` (`abrir`, `revisar`, `integrar`, `cerrar`), con tokens, acciones y minutos de cada arranque en el registro de la spec. | DEC-0009 | — |
| orquestación | Los agentes responden solo con el contrato de salida; el coordinador responde de forma concisa y, al cerrar cada spec, recuerda abrir sesión nueva o compactar. | DEC-0005 | — |
| orquestación | Las herramientas de diseño están versionadas en `herramientas/kicad/` y las usan igual autores y validación. | DEC-0009 | — |
| orquestación | Un solo agente carga un proyecto en el MCP a la vez; las escrituras por script sobre archivos y `kicad-cli` sobre copias no cuentan. | DEC-0009 | — |
| orquestación | La guarda mantiene el TFG de solo lectura, git solo para el coordinador y las escrituras fuera de zona bloqueadas; la carpeta temporal siempre se puede escribir y el código en línea que no toca el TFG pasa. | DEC-0009 | — |
| orquestación | La guarda lee los scripts de `python` y `node` que se ejecutan y bloquea los que escriben en una ruta literal fuera de la zona del agente. | DEC-0020 | — |
| orquestación | El `.kicad_pro` se versiona cuando cambia. | DEC-0011 | KIC-01 |
| agentes | Tres agentes: `ing-diseno` (esquema, layout y piezas), `jr-conformidad` (tipo y stock, fichas, campos, BOM, CPL y paquete de fabricación) e `ing-validacion`. | DEC-0009 | — |
| agentes | `ing-diseno` e `ing-validacion` llevan `model: opus`, y `jr-conformidad` y la validación ligera, Sonnet; ningún agente se lanza con Fable 5.2 ni se continúa una instancia que arrancó con él. | DEC-0010 | — |
| requisitos | 5 salidas en la placa (v3.0: se quita el canal 6), ampliables con un módulo de expansión. | DEC-0002, DEC-0023 | REL-01, EXP-04 |
| requisitos | Salidas repartidas en dos bordes: canales 1–3 en el borde superior y 4–5 en el inferior. | DEC-0002, DEC-0023 | REL-09, FAB-07 |
| requisitos | Sensor de temperatura y humedad en la placa, que mide el aire de la caseta, con corrección calibrada en el firmware. | DEC-0002 | AMB-01, AMB-02, AMB-03 |
| requisitos | Sin sensor de nivel. | DEC-0002 | — |
| requisitos | Instalación en interior, en una caja ventilada colgada en la pared. | DEC-0002 | FAB-10 |
| requisitos | Las 5 salidas pueden estar activas a la vez. | DEC-0002, DEC-0023 | ALI-12, REL-05 |
| requisitos | Ante un corte de la fuente basta con que Home Assistant vea la placa «no disponible»: sin reserva de energía. | DEC-0002 | ALI-09, FW-03 |
| requisitos | Sin entrada de pulsos ni de lluvia. | DEC-0011 | — |
| requisitos | 5 pulsadores manuales en la placa, uno por salida, en fila en el centro, que lee el firmware con antirrebote sin actuar directamente sobre la salida. | DEC-0011, DEC-0023 | EXP-03 |
| requisitos | El diseño no se hace a medida de una válvula: la placa publica sus límites de uso en una tabla, como un manual. | DEC-0014 | REL-11 |
| requisitos | El módulo de expansión lleva su propia entrada de 24 V y su propio limitador, y EXP-02 no lleva 24 V. | DEC-0012, DEC-0014 | EXP-05 |
| requisitos | Esquema legible: subhoja «Canal» repetida 5 veces (DEC-0023), un recuadro por bloque con nombre, referencias y requisitos, cables dentro del bloque, etiquetas solo para lo que sale y rejilla de 1,27 mm. | DEC-0015, DEC-0023 | KIC-02, KIC-06 |
| alimentación | Fuente LED de 24 V DC y 5 A de tensión constante, en su ajuste de fábrica de 24 V; la placa funciona entre 18 y 30 V. | DEC-0004 | ALI-01 |
| alimentación | La polaridad inversa se rechaza con Q1, D1 y R1 (el N-MOSFET externo de U1). | DEC-0018 | ALI-03 |
| alimentación | TVS SMBJ33A, con su ruptura mínima (36,7 V) por encima de la OVP máxima supuesta (33,6 V); limitador y nodo de entrada de ≥ 60 V. | DEC-0004 | ALI-04, ALI-05 |
| alimentación | Limitador común TPS26632RGER entre las protecciones de entrada y los *high-side*; el buck se alimenta antes del limitador. | DEC-0003, DEC-0006 | ALI-13, REL-08 |
| alimentación | Banda del limitador de 3,5–4,9 A: no actúa con la carga instalada máxima y, con la lógica, queda por debajo de los 5,14 A de la fuente. | DEC-0004 | ALI-12, ALI-13 |
| alimentación | Puente de soldadura de `VIN_PROT` a `BUS_24V` para 4,9 A, abierto por defecto con U1 montado. | DEC-0006 | ALI-13 |
| alimentación | UVLO con divisor de 100 kΩ / 10 kΩ: arranque a 13,5 V nominales (12,50–14,56 V). | DEC-0006 | ALI-06 |
| alimentación | Consumo de la lógica ≤ 4,8 W en la entrada (≤ 0,2 A a 24 V), con el 5 V de la expansión incluido. | DEC-0004 | ALI-12 |
| alimentación | Fusible y `Power_In` para 5,1 A continuos a 50 °C sin actuar. | DEC-0004 | ALI-12, FAB-03 |
| alimentación | Avisos de VIN a 17 V y 31 V con la medida a ± 3 %; R15 sigue en 4,87 kΩ al 0,1 %. | DEC-0004, DEC-0018 | ALI-09 |
| alimentación | U4 es Diodes AP2114H-3.3TRG1 (C150716), con el patillaje de SOT-223. | DEC-0018 | ALI-07, ALI-08 |
| alimentación | C3 y C8 se quedan en 220 nF 100 V X7R (C513710). | DEC-0018 | ALI-05 |
| salidas | *High-side* Infineon BTT6050-1ERA (C534868) en cada canal, con su protección y su diagnóstico; segunda fuente BTT6030-2ERA y reserva BSP752R. | DEC-0003 | REL-01, REL-03, REL-10 |
| salidas | Solo salida alimentada, sin contacto libre de potencial. | DEC-0003 | REL-02, REL-08 |
| salidas | Una válvula (una carga) por salida, con 1 A continuo por salida como límite de uso en la serigrafía. | DEC-0014 | REL-05, FAB-09 |
| salidas | La suma de las salidas activas a la vez es ≤ 3,5 A, la carga instalada máxima. | DEC-0014 | ALI-12, ALI-13 |
| salidas | Sin protección por canal: la pista, el borne y el retorno de cada salida soportan 4,9 A con ΔT ≤ 40 °C (≈ 1,2 mm con 1 oz). | DEC-0004 | REL-05, FAB-03 |
| salidas | Ante un corto, el firmware identifica el canal (IS, DEN y fallo del limitador), lo deja apagado y rearma los demás en ≤ 5 s. | DEC-0003 | REL-08 |
| salidas | El bus de las salidas se habilita mientras riega algún canal y durante la comprobación de carga abierta. | DEC-0004 | REL-10, ALI-13 |
| salidas | Rueda libre D12–D16 (M7, C95872) montada en las cinco salidas. | DEC-0014, DEC-0023 | REL-03 |
| salidas | DEN común (OUT_DEN, GPIO38) a los 5 BTT6050, con R_DEN de 10 kΩ por canal y R_PD de 100 kΩ; cada IS en su canal de ADC1. | DEC-0007, DEC-0023 | REL-10, MCU-05 |
| salidas | Separación de 0,6 mm en la clase `Salidas` cuando un objeto es un pad de U7–U11, R57–R61 o C33–C37 o está en su patio, y 1 mm en el resto, escrita en las reglas de diseño. | DEC-0008, DEC-0023 | FAB-03 |
| salidas | C27–C31 y C33–C37 son de 100 nF 100 V Basic (C28233). | DEC-0018, DEC-0023 | REL-10 |
| MCU | LED de estado D5 rojo (KT-0603R, C2286), con la serigrafía «STATUS». | DEC-0008 | MCU-07 |
| MCU | GPIO39 es `BTN_INT`. Analógicas en ADC1: IS1 GPIO10, IS2 GPIO9, IS3 GPIO3 (solo entrada), IS4 GPIO4, IS5 GPIO5, LIM_IMON GPIO6 y VIN_SENSE GPIO7. GPIO1, 2, 8, 17, 18 y 37 quedan libres. | DEC-0013, DEC-0023, DEC-0029 | MCU-05 |
| MCU | Los filtros RC de las analógicas van en su origen: cada uno de IS junto a su resistencia de medida (R45–R49) y C20 y C5 junto a su divisor, dentro de su bloque. | DEC-0031 | MCU-05, FAB-04 |
| sensores | El SHT40 (0x44) y el TCA9554 (0x20) comparten el bus I²C de la placa a 100 kHz, con el riesgo de bloqueo aceptado. | DEC-0013 | AMB-01 |
| conectores | Bornes de salida de 2 polos (OUT_n y GND). | DEC-0003 | FAB-07 |
| conectores | Expansión por I²C con TCA9535 y ADS1115 en el módulo, cuyo diseño queda fuera de la v2. | DEC-0012 | EXP-02, EXP-04 |
| conectores | J10 es una cabecera IDC 2 × 5 de 2,54 mm polarizada BH254R-10P (C492448), horizontal y al ras del borde inferior, con el pinout de `viabilidad-expansion.md` §10. | DEC-0012, DEC-0017 | EXP-02, FAB-07 |
| conectores | En EXP-02, 5 V y 3,3 V por sendos TPS2553, ESD con dos USBLC6-2SC6 y *pull-ups* de 2,2 kΩ en el lado del conector. | DEC-0012 | EXP-02 |
| conectores | Pulsadores leídos por un TCA9554PWR (C477924) en 0x20, a GND con sus *pull-ups* internos de 100 kΩ e INT en GPIO39 con 10 kΩ a +3V3; respaldo PCA9554PWR (C2873588). | DEC-0013 | EXP-03, FW-04 |
| colocación | Criterios por orden: fabricación de la clase más barata de JLCPCB, serigrafía legible, diseño térmico en la distribución y tamaño como variable. | DEC-0016 | FAB-02, FAB-05, FAB-09, AMB-02, MCU-02 |
| colocación | Placa de 100 × 100 mm, que no crece; la caja (D5) se diseña cuando la PCB esté terminada. | DEC-0016, DEC-0019 | FAB-08 |
| colocación | Cuerpo de cada pieza a ≥ 2,5 mm del borde, salvo J2 y J10, al ras; U5, con la antena, a 2,5–3,0 mm del borde lateral. | DEC-0016, DEC-0017, DEC-0024 | FAB-07, MCU-02 |
| colocación | La antena de U5 va completamente dentro de la placa, en el borde lateral, con su zona libre de cobre en todas las capas hasta el borde. | DEC-0016, DEC-0024 | MCU-02 |
| colocación | Cobre de disipación con +10 % de margen (U1, U4, Q1 y BTT6050) y +5 % en U2. En U4, ≥ 4,4 cm² sumando F.Cu y B.Cu unidos por vías, con 1 oz; su T_J se mide en el prototipo. | DEC-0016, DEC-0025 | AMB-02, ALI-07 |
| colocación | El TCA9554 va junto a la fila de pulsadores, en el centro de la placa. | DEC-0013 | EXP-03 |
| colocación | Sin consultar al usuario: desplazar o girar hasta 3 mm un pasivo de desacoplo, *bootstrap*, filtro o realimentación hacia su pin, o la pieza vecina que estorbe, para cumplir el datasheet, las restricciones o una regla de colocación; con cada pieza en el parte, sin obligatorias nuevas en `colocacion.py evaluar` y visible en la imagen del rutado. CI, conectores, elementos de fabricación y piezas del *floorplan* (más de 1 mm), más de 3 mm o lo que cambie coste, requisitos o decisiones se siguen consultando. | DEC-0026 | FAB-02 |
| colocación | Resto de la fase 4, por orden: aplicar b4 a la PCB con la imagen aprobada; clases de red y `.kicad_dru`; rutado (potencia y salidas, analógica, señales y planos); cierre con DRC 0, paridad 0 y 3D. | DEC-0019 | FAB-02, FAB-03, FAB-08, KIC-04 |
| coste | Cambios de pieza sin consulta si hacen la placa más fácil o más barata de fabricar sin empeorar ninguna especificación; se anotan en el documento del bloque. | DEC-0007 | — |
| coste | Se aplican P1 (D1–D3 de hongjiacheng), P2 (THT a mano), P3 (C27–C31 y C33–C37 a 100 nF) y P4 (U4 AP2114H); P5 se retira. | DEC-0018, DEC-0023 | ALI-03, ALI-04, ALI-07, FAB-06 |
| coste | Coste aceptado del bloque del limitador: ≈ 8,9 $ por placa en tandas de 5. | DEC-0006 | ALI-13 |
| fabricación | Reglas de la clase estándar de 4 capas de JLCPCB, con su página y fecha; si FAB-02 es más estricto, manda FAB-02. | DEC-0016, DEC-0038 | FAB-02 |
| fabricación | 4 capas, pila estándar de JLCPCB (JLC04161H-7628, 1,6 mm; 1 oz fuera, 0,5 oz dentro), 100 × 100 mm y montaje Economic a una cara. L2 (In1.Cu) es GND continuo, sin pistas ni cortes salvo la zona libre de la antena y la isla del SHT40. El uso de L3 y B.Cu lo fija el plan de 4 capas (SPEC-0048, paso 3) que aprueba el usuario; las capas interiores no llevan `Power_In` ni `Salidas`. | DEC-0038 | FAB-01, FAB-04 |
| fabricación | Par USB en F.Cu sobre L2, a 90 Ω ± 10 % diferenciales, con 0,30 / 0,20 mm (dos métodos; pendiente la calculadora de JLCPCB: vale con 0,28–0,32), geometría constante; D+ y D− juntos todo el recorrido, separados solo al entrar en los pads de J2, U6, R20/R21 y U5; uniones A6–B6 y A7–B7 cortas, con talón ≤ 3,5 mm cada una, e igualación de ± 1 mm en las dos orientaciones del conector; igualación solo donde nace la diferencia, con serpentina pequeña; sin vías ni cortes de L2 debajo; ≥ 0,5 mm a otras redes. | DEC-0038 | MCU-03, FAB-04 |
| fabricación | Cobre de 1 oz, provisional: el rutado hace el diseño térmico y propone 2 oz, con su coste, si no basta. | DEC-0019 | FAB-01 |
| fabricación | Hasta que el usuario apruebe el plan de 4 capas (DEC-0038), que la sustituye, y sin aplicarse a trabajo nuevo: FAB-04 se lee como plano de GND continuo bajo el buck y las señales analógicas: B.Cu es GND, con pocas pistas y cortas, salvo los polígonos BUS_24V bajo los BTT y el cobre de U4 y de Q1 (VIN_F), lejos del buck y de las señales analógicas; F.Cu lleva el rutado y rellenos de GND cosidos. El par USB va en F.Cu, y las redes que lo cruzan pasan bajo él con un puente de B.Cu de ≤ 3 mm, en perpendicular (≤ 3,6 mm para IN2–IN5 y VBUS), o bajo el cuerpo de R20, R21 o U6. Una red que cruza una analógica fuera del par salta a B.Cu en perpendicular, en ≤ 3 mm y con vías fuera de su banda de margen, solo en los cruces del plan de rutado; IN2–IN5 con ≤ 3,6 mm. Los ramales de IS1 e IS2 hasta su filtro (≈ 8 mm) van sobre BUS_24V de B.Cu. B.Cu de más de 10 mm solo en la salida de U1 (LIM_*, bajo VIN_PROT) y en la autopista bajo U5 (≤ 8 pistas, fuera de la antena y del pad de GND de U5, cosida a ambos lados). EN_BUCK y U2_FB cruzan +5V_BUCK con puentes de B.Cu de ≈ 2 mm en el borde de la caja del buck, fuera del lazo caliente y del nodo SW; EN_BUCK llega a R9.2 con un puente de ≈ 2,4 mm bajo la VIN_PROT de R9 y R14. VBUS cruza las ramas de +5V con dos puentes de 0,6 × ≈ 2 mm sobre el cobre de U4, que sigue en ≥ 440 mm². VBUS cruza la banda D-SO con un puente de 0,6 × ≈ 4,5 mm al sur de R18 y R19, y bajo IS4 y VIN_SENSE (C5) con ≤ 3,7 mm y las vías fuera de su banda de 0,75. LIM_EN y LIM_FLT salen al norte en F.Cu moviendo C1 o L1 ≤ 1 mm; si no se puede, por B.Cu bajo VIN_PROT (≈ 13 mm) y dos puentes sobre IS3. | DEC-0022, DEC-0027, DEC-0028, DEC-0030, DEC-0031, DEC-0032, DEC-0034, DEC-0035, DEC-0036, DEC-0038 | FAB-04 |
| fabricación | Forma del rutado (`docs/diseno/guia-rutado.md` §1), en todas las capas: tramos a 0°, 45°, 90° o 135°; giros de 45°, sin esquinas de 90° ni ángulos agudos entre tramos consecutivos; cada tramo entre dos giros mide ≥ 1,5·W y ≥ 0,5 mm; salida por el eje del pad; vías fuera de los pads; vértices en la rejilla de 0,025 mm; ancho constante por tramo. Lo comprueba `rutado.py estilo`. Excepción de F3: la vuelta de D+ por detrás de A6–B6 de J2 (2 chaflanes de 0,354 mm). | DEC-0033, DEC-0037, DEC-0038 | FAB-02 |
| fabricación | Las pistas las dibuja el generador de `rutado.py` a partir de los pads y los puntos de paso, no vértice a vértice. Lo rutado en SPEC-0046 y SPEC-0047 que no pase `rutado.py estilo` se corrige, y el par USB se rehace entero. | DEC-0037 | FAB-02 |
| fabricación | Lo que no fija una regla de esta tabla se decide con el criterio de `docs/diseno/guia-rutado.md` (longitud crítica Lc ≈ 3·t_t, camino de retorno, ramas, cambios de capa y cruces), citando la sección en el parte; no hay lista cerrada de redes críticas. | DEC-0037 | FAB-04 |
| fabricación | Los THT (J1, J3, J4–J8 y J10) quedan fuera del montaje de JLCPCB: los compra y los suelda el usuario. | DEC-0018, DEC-0023 | FAB-06 |
| fabricación | Sin rieles: ninguna pieza que monta JLCPCB queda a menos de 2,5 mm del borde. | DEC-0019, DEC-0021, DEC-0024 | FAB-02 |
| fabricación | J2 (USB-C) queda fuera del montaje de JLCPCB: lo suelda el usuario. | DEC-0021 | FAB-06 |

**Nota 1.** El push de `main` tras cada merge está autorizado por el manual (`gestion/README.md`, paso 8, desde SPEC-0026) sin un DEC que lo recoja; el usuario no lo considera necesario (2026-11-24).
