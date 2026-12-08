# Guía de rutado

Versión 1.1 · 2026-12-08 · ing-diseno (SPEC-0048, paso 2) · DEC-0037 y DEC-0038 (placa de 4 capas, JLC04161H-7628; L2 = In1.Cu, plano de GND). La v1.1 cambia §1 (notas), §3.1, §3.2, §3.4, §3.5, §3b y §4. Fuente a la que se remite toda decisión de rutado que no fija una regla de `gestion/decisiones/VIGENTES.md`. Tiene dos partes:

- **Forma (§1):** reglas fijas, que comprueba `rutado.py estilo`.
- **Criterio (§2–§5):** cómo decidir, con su fuente. Quien lo aplica cita la sección en el parte («guía §3.2»), con el cálculo si lo hay.

Si un criterio de la guía choca con una regla de VIGENTES, manda VIGENTES. La discrepancia va a PENDIENTE con el argumento de la guía. Las fuentes están al final; [L] es el libro de EMC.

## 1. Forma (DEC-0033, DEC-0037)

W es el ancho de la pista. Todo vale en todas las capas, también en la potencia ya rutada.

| # | Regla | Por qué |
|---|---|---|
| F1 | Cada tramo va a 0°, 45°, 90° o 135° (rutado octilineal, como el router de KiCad). | Convención de CAD: legible, revisable y fabricable |
| F2 | Cada giro es de 45° (ángulo interior de 135°). Un cambio de 90° se hace con dos giros de 45° y un tramo a 45° entre ellos. No hay giros de 90° ni ángulos agudos. | DEC-0033; TI SPRAAR7 §3.11 |
| F3 | Cada tramo entre dos giros mide ≥ 1,5·W y ≥ 0,5 mm, sea recto o a 45°. Así no hay chaflanes que parezcan una esquina recortada ni escalones de décimas. | TI SPRAAR7 fig. 3-10 |
| F4 | Un cambio de carril es un solo tramo a 45° entre dos tramos rectos. Si el desplazamiento no da para cumplir F3 (menos de ≈ 0,35 mm), se elige otro carril desde el origen y no se hace un diente. | Sin escalones (DEC-0037) |
| F5 | La pista sale del centro del pad por su eje, perpendicular al lado por el que sale, y no gira hasta salir del pad. No entra por una esquina ni forma una cuña aguda con otro cobre (*acid trap*). | Fabricación; entrada simétrica en la soldadura |
| F6 | Cada vía está fuera de los pads, a ≥ 0,2 mm de borde a borde (separación de FAB-02) también de los de su red, y unida con una pista. Las vías de la huella (EPAD de U5) no cuentan. | Sin vía en el pad: la soldadura se iría por ella |
| F7 | Todo vértice que no sea el centro de un pad o de una vía cae en la rejilla de 0,025 mm. | Coordenadas repetibles (hoy hay vértices como 117,4075) |
| F8 | Las pistas que van juntas mantienen el paso y giran juntas, con giros concéntricos: la de dentro con el tramo a 45° más corto. | Paralelas limpias; par diferencial (§3) |
| F9 | El ancho es constante en cada tramo de una red. Solo se estrecha donde `restricciones.csv` da un `Tramo` o un cuello. | Cada cambio de ancho es un cambio de impedancia [L p. 48] |
| F10 | Una rama se une a otra pista a 90° o a 45°, nunca en ángulo agudo. | Ídem F2 |

Las pistas no se escriben vértice a vértice. El generador de `rutado.py` las dibuja a partir de los pads y los puntos de paso (DEC-0037).

**Cómo las mide `rutado.py estilo`** (v1.1):

- **F3:** Lmin = máx(1,5·W; 0,5 mm). Cuenta todo tramo entre dos giros, también los chaflanes.
- **F4:** un diente es un tramo único a 45° más corto que Lmin entre dos rectos paralelos. Un escalón es un cambio de carril de ≤ 1 mm hecho con varios tramos o con un giro de 90°.
- **F5:** un vértice dentro de un pad que no sea su centro, una salida fuera de los ejes del pad, una cuña de < 90° con el pad, o un eje de pista que cruza un pad de su red sin pasar por su centro y su eje.
- **F7:** también vale un vértice con el mismo resto de rejilla que el centro de un pad de su red y capa. Así se entra en recto a un pad cuyo centro no cae en la rejilla.
- **F8 en diagonal:** un par a paso p va a p·√2 redondeado a la rejilla y dividido por √2. Con 0,5 mm queda en 0,5127, para que los vértices caigan en la rejilla.
- **Excepción propuesta** (pendiente de decisión): la vuelta de 180° de D+ entre A6 y B6 de J2. Los carriles están a 1,0 mm y unos chaflanes de 0,5 piden 1,207 mm, así que se queda en dos chaflanes de 0,354 (`rutado-diagnostico.md` §7.4).

## 2. ¿Es una línea de transmisión? Criticidad de una red digital

**Criterio** [L pp. 41–46]. Una pista es crítica si es más larga que su longitud crítica:

> **Lc ≈ 3 · t_t**   (Lc en cm, t_t en ns)

- t_t es el menor de los tiempos de subida y bajada del *driver*, del 10 % al 90 %.
- Sale de f_codo ≈ 0,5 / t_t, Lc = λ_codo / 10 y t_pd ≈ 60 ps/cm [L p. 43]. Dicho de otro modo: es crítica si su retardo supera 1/5 del flanco.
- **Cuenta el flanco, no la frecuencia del bus.** Un bus lento con un *driver* rápido es una línea de transmisión [L p. 46, ejemplo de JTAG]. En un bus de colector abierto (I2C) cuenta la bajada, que da el *driver*; la subida la da el *pull-up*.
- **Longitud** es todo el recorrido, del *driver* al receptor más lejano, con las ramas.

**De dónde sale t_t,** por este orden:

1. Ficha o modelo IBIS del *driver*.
2. La norma del bus. USB *full speed*: de 4 a 20 ns.
3. Si no hay dato, CMOS actual de 3,3 V: de 1 a 2 ns ([L tabla 2.1]: LVC 1,8 ns, ALVC 1,1 ns). Da Lc ≈ 3–6 cm. Se anota que es una estimación.

**Ejemplos de esta placa** (se rehacen si cambia el dato):

- **Par USB.** A 12 Mb/s, con t_t ≥ 4 ns, Lc ≥ 12 cm. El par mide ≈ 37 mm, así que es corto: la impedancia no es crítica, como dice `restricciones.csv`. Se ruta como par (§3) por simetría y por EMC.
- **I2C, UART o EXP del ESP32-S3.** Sin dato del flanco, Lc ≈ 3–6 cm. Una pista de 8 cm es crítica aunque vaya a 100 kHz.

**Además de la longitud,** se trata como crítica toda red que sale de la placa por un conector a un cable (J2, J3, J10). Los cables de E/S son la principal antena a frecuencias medias, y también la principal entrada de interferencias [L p. 36].

Las analógicas (IS1–IS5, VIN_SENSE, LIM_IMON) no se clasifican con Lc. Las rige FAB-04: GND continuo debajo y margen de 0,75 mm (`rutado.py margen`).

## 3. Qué cambia en una red crítica

### 3.1 Camino de retorno [L pp. 38–40]

- Por encima de unos pocos kHz, la corriente de retorno va por el plano justo bajo la pista, con densidad J(x) ∝ 1 / (1 + (x/H)²) [L fig. 2.5]. La fracción que queda a menos de ±a del eje es (2/π)·atan(a/H).
- **En 4 capas** (DEC-0038), F.Cu tiene su referencia en L2 (In1.Cu, GND), a H ≈ 0,21 mm (prepreg 7628 de 0,2104 mm; pila JLC04161H-7628 de JLCPCB):
  - el 50 % del retorno va a menos de ± 0,21 mm del eje;
  - el 80 %, a menos de ± 0,65 mm;
  - el 94 %, a menos de ± 2,2 mm.
- **Consecuencia:**
  - el retorno va bajo la propia pista. Lo que importa es que L2 sea continuo bajo todo el recorrido (§3.2). Un relleno de GND en F.Cu ya no hace falta para el retorno, aunque sigue apantallando (§3.5);
  - lo que se rute en B.Cu tiene su referencia más cercana en L3 o en el GND de B.Cu. Su uso lo fija el plan de 4 capas (SPEC-0048, paso 3).
- **Impedancia** con H 0,21 mm (Hammerstad-Jensen, εr 4,4, 1 oz; orientativo [L p. 52]): una microstrip de 0,20 mm da ≈ 67 Ω; de 0,25 mm, ≈ 61 Ω; de 0,30 mm, ≈ 56 Ω. La impedancia ya se controla con el ancho (par USB: §3b).
- **En 2 capas** (v1, como referencia): H ≈ 1,5 mm, con el 50 % del retorno a ± 1,5 mm y Z0 ≈ 135 Ω para 0,25 mm.

### 3.2 Cortes del plano y puentes de B.Cu bajo una red

**En 4 capas, L2 no se corta** (DEC-0038: sin pistas ni cortes, salvo la zona libre de la antena). Una red que cruza otra cambia de capa (§4) y no abre ningún hueco en L2; solo pierde el plano lo que pase sobre la zona de la antena. Lo que sigue vale para los planos de GND de L3 y B.Cu que fije el plan de 4 capas, y para la v1 en 2 capas.

Por orden de preferencia:

1. Evitar el corte: reordenar en origen, con pines o piezas y DEC-0026 (§4).
2. Si no se puede evitar:
   - se cruza en perpendicular, nunca a lo largo;
   - el corte, lo más corto posible;
   - se cierra el retorno por F.Cu: GND de F.Cu a los dos lados de la red que cruza por encima, con vías de cosido a los dos lados del corte, a ≲ 5 mm del cruce (TI SPRAAR7 fig. 2-11, 200 mil). Entre dos planos distintos, un condensador de cosido de ≤ 1 µF junto al cruce (TI §2.4).
3. **Para comparar longitudes de corte**, se estima la reflexión que añade:
   - X ≈ 2π · f_codo · L_corte, con L_corte ≈ 1 nH por mm de corte. Es un orden de magnitud: si la decisión depende de ese valor, se simula.
   - ρ ≈ X / (2·Z0) [L p. 49, ρ = (Z_L − Z0)/(Z_L + Z0) con Z_L = Z0 + jX].
   - **Ejemplo:** USB FS con 4 mm de corte da f_codo = 125 MHz, X ≈ 3 Ω y ρ ≈ 2 %.
   - **Lectura:** en esta placa, con flancos de 1 ns o más lentos, un puente de 3 o de 5 mm cambia poco la reflexión. Lo que decide es el retorno (EMC) y no pasar bajo el recorrido de una analógica.

### 3.3 Ramas (*stubs*)

- Una red crítica va en cadena (*daisy chain*), sin T.
- Una rama se acepta si es más corta que Lc: el mismo criterio del §2, aplicado a la rama [L pp. 47–51].
- Si no se cumple, se ruta en cadena o se propone otro orden de las piezas.

### 3.4 Cambios de capa

- Cada vía es una discontinuidad (TI §3.6).
- En una red crítica, una vía de GND junto a cada vía de señal, para que el retorno cambie de capa con ella (Espressif USB: un par de vías de GND en cada transición).
- En un par, las dos pistas llevan el mismo número de vías, y simétricas (TI §3.9).
- **En 4 capas** (v1.1):
  - una vía de F.Cu a In2 o B.Cu pasa por L2 con un antipad, del diámetro de la vía + 2 × 0,2. Si hay muchas juntas, sus antipads parten L2: un racimo de vías bajo una pieza (por ejemplo, BUS_24V bajo los BTT) se revisa en la vista de In1.Cu;
  - una señal que pasa de F.Cu (referencia L2) a B.Cu (referencia L3 o GND de B.Cu) cambia de plano de retorno. La vía de GND junto a ella une los dos planos.

### 3.5 Ancho, separación y diafonía

- **Ancho constante** (F9).
- **Diafonía:** depende de la separación frente a H. Intel AN 958 pide S ≥ 3H, que en 4 capas, con H ≈ 0,21 mm, son **S ≥ 0,63 mm** de eje a eje entre una red crítica y una agresora: es alcanzable. En 2 capas (H ≈ 1,5 mm) no lo era, y separaba un GND de F.Cu cosido.
- **Agresoras:** el nodo SW del buck, las salidas conmutadas y los relojes. No se ruta una red crítica junto a ellas ni bajo el buck (TI §3.2).

### 3.6 Terminación

- Si una red crítica es larga frente a Lc, el *driver* (Zs ≈ 15 Ω) y la línea (Z0) forman las reflexiones del [L pp. 48–51].
- La solución habitual es una R serie junto al *driver*, con Zs + R ≈ Z0 (TI CC3135: 27–36 Ω para 50 Ω).
- Cambia el esquema: va a PENDIENTE con el cálculo.

## 3b. Par diferencial (USB)

- Simétrico y en paralelo, con la separación constante. Solo se separa al salir del encapsulado o del conector, y lo menos posible (TI §3.3).
- Giros de ≥ 135°, con tramos de ≥ 1,5·W y giros concéntricos (TI fig. 3-10; F8).
- **Igualación de longitud:**
  - se hace en el extremo donde nace la diferencia (en J2, donde se cruzan D+ y D−), con una serpentina pequeña de varias ondas (TI §2.3, fig. 2-5);
  - nunca con un desvío grande a mitad del recorrido;
  - separación entre ondas ≥ 3·W (Cadence);
  - se cumple en las **dos orientaciones** del USB-C (A6/A7 y B6/B7). Las dos difieren en dP − dM = (L_A6 − L_B6) − (L_A7 − L_B7), así que lo que se añada tiene que caer en una ventana de ancho 2 − |dP − dM|. En J2, la ventana es de 0,19 mm y cabe una sola onda (`rutado-diagnostico.md` §7.4);
  - las ondas cumplen F3: una onda achaflanada (patas ≥ Lmin y chaflán k ≥ Lmin/√2) añade 2h − 4k(2 − √2); una trapecial, 2h(√2 − 1). Se pone en un tramo no acoplado, si lo hay (entre J2 y U6).
- Las piezas en el par (R20, R21, U6) se colocan simétricas (TI §3.10, fig. 3-8).
- **Impedancia:** 90 Ω ± 10 % diferenciales (Espressif, DEC-0038). En F.Cu sobre L2, con W 0,30 y S 0,20 mm (paso 0,5), da:
  - 91,1 Ω por diferencias finitas 2D, con máscara y trapecio;
  - 89,9 Ω por Hammerstad-Jensen y Wheeler (Wadell §3.5) con el acoplamiento de IPC-2141A, Zdiff = 2·Z0·(1 − 0,48·e^(−0,96·S/H)).

  Las cifras y el método están en `rutado-diagnostico.md` §7.3. La calculadora de JLCPCB está pendiente. El ancho y la separación son constantes en todo el par; en diagonal, el paso es de 0,5127 mm (§1).
- **Sin vías ni cortes de L2 bajo el par,** y ≥ 0,5 mm a las demás redes (regla USB del `.kicad_dru`).
- Que el par sea corto frente a Lc (§2) sigue siendo cierto. La impedancia se controla porque en 4 capas es gratis y lo pide Espressif.

## 4. Cruces: cómo decidir

1. **Antes de cruzar:** intercambiar pines (DEC-0029) o piezas (DEC-0026), o cambiar el orden de la cadena, para que no haya cruce.
2. **Bajo el cuerpo de una pieza** (R20, R21, U6: DEC-0028).
3. **En 4 capas** (v1.1), se cruza cambiando de capa a L3 o a B.Cu, según el plan de 4 capas, sin tocar L2. Un cruce cuesta dos vías con sus antipads (§3.4). Para la red que cruza, el retorno cambia de plano. Las reglas 4–6 de abajo son las de 2 capas: valen hasta que el plan las sustituya.
4. **Si hay que cruzar con un puente de B.Cu, salta la red menos sensible:**
   - la de flancos más lentos, o la más corta frente a su Lc;
   - nunca una analógica en su recorrido, ni la red crítica si la otra no lo es.
5. **Coste de cada opción:**
   - el retorno de la red que pasa por encima (§3.2);
   - el cobre de disipación (`rutado.py cobre`);
   - las vías dentro de la banda de margen de las analógicas (`rutado.py margen`).
6. **Los límites de longitud de puente de VIGENTES** (filas FAB-04) siguen vigentes hasta que el usuario los cambie. Si un caso los supera, el parte da el cálculo del §3.2 y propone el cambio.

## 5. Comprobación

- `rutado.py estilo`: F1–F7 y F10 por red y capa; código 1 si falla alguna. Incluye lo de `rutado.py angulos`.
- `rutado.py margen` (analógicas) y `rutado.py cobre` (disipación).
- Checklist `gestion/checklists/layout.md`, sección «Señales» (los puntos `[juicio]` de §2–§4).

## Fuentes

- **[L]** *Aspectos prácticos de compatibilidad electromagnética e integridad de señal*, Día 2, «Pistas en circuitos impresos», pp. 35–53 (copia del usuario: `G:\Otros ordenadores\Mi PC\institut\MUISE\Diseño de circuitos impresos\Libro_EMC.pdf`). Retorno: pp. 38–40. Longitud crítica: pp. 41–46. Parámetros de línea y reflexiones: pp. 47–51. Microstrip y stripline: pp. 52–53.
- Texas Instruments, [SPRAAR7J, *High-Speed Interface Layout Guidelines*](https://www.ti.com/lit/pdf/spraar7) (rev. 2023): §2.3 igualación, §2.4 planos y cortes, §3.1–§3.11 pares diferenciales y giros.
- Espressif, [*ESP32-S3 Hardware Design Guidelines*, PCB layout design](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/): USB, UART, cristal y RF.
- Intel, [AN 958, *Board Design Guidelines*](https://www.intel.com/content/www/us/en/docs/programmable/683073/current/single-ended-trace-routing.html): diafonía (S ≥ 3H).
- JLCPCB, *Impedance calculator* y *PCB capabilities*: pila JLC04161H-7628 (prepreg 7628 de 0,2104 mm y εr 4,4; núcleo de 1,065 mm; máscara de εr 3,8).
- B. C. Wadell, *Transmission Line Design Handbook*, Artech House, 1991, §3.5 (microstrip, Hammerstad-Jensen y corrección de espesor). IPC-2141A, *Design Guide for High-Speed Controlled Impedance Circuit Boards* (microstrip acoplada).
- Cadence, [*Differential pair length matching guidelines*](https://resources.pcb.cadence.com/blog/2025-differential-pair-length-matching-guidelines): serpentinas.
- Altium, [*PCB routing angle myths: 45° vs 90°*](https://resources.altium.com/p/pcb-routing-angle-myths-45-degree-angle-versus-90-degree-angle): a estas velocidades el ángulo no cambia las emisiones medidas; la forma es convención y fabricación.
- TI, [CC3135, *layout*](https://ti.com/document-viewer/CC3135/datasheet/GUID-ABAF0510-ACDF-4320-A568-0D510C84F976): R serie de 27–36 Ω junto al *driver*.
