# Guía de rutado

Versión 1 · 2026-12-07 · coordinador · DEC-0037. Fuente a la que se remite toda decisión de rutado que no fija una regla de `gestion/decisiones/VIGENTES.md`. Tiene dos partes:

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
- En esta placa (2 capas de 1,6 mm), H ≈ 1,5 mm:
  - el 50 % del retorno va a menos de ±1,5 mm del eje;
  - el 80 %, a menos de ±4,5 mm;
  - el 94 %, a menos de ±15 mm.
- **Consecuencia:**
  - un corte en el GND de B.Cu a menos de ≈ H de una pista crítica, y paralelo a ella, le quita la mitad del retorno;
  - un relleno de GND en F.Cu a menos de H de la pista, cosido a B.Cu, le da un retorno más cercano que el propio plano (guía coplanar). De ahí el «rodeada de GND» de Espressif para USB y UART.
- Con H ≈ 1,5 mm, una microstrip de 0,25 mm tiene Z0 ≈ 135 Ω (Hammerstad, orientativo; el libro avisa de que muchas calculadoras fallan [L p. 52]). Para 50 Ω harían falta ≈ 2,9 mm: en esta placa la impedancia no se controla con el ancho.

### 3.2 Cortes del plano y puentes de B.Cu bajo una red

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

### 3.5 Ancho, separación y diafonía

- **Ancho constante** (F9).
- **Diafonía:** depende de la separación frente a H (Intel AN 958 pide S ≥ 3H, inalcanzable con H ≈ 1,5 mm). En 2 capas, lo que separa es un GND de F.Cu cosido entre la red crítica y la agresora, más que la distancia.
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
  - separación entre ondas ≥ 3·W (Cadence).
- Las piezas en el par (R20, R21, U6) se colocan simétricas (TI §3.10, fig. 3-8).
- **Impedancia:** 90 Ω ± 10 % (Espressif), si es viable. En esta placa no lo es (§3.1) y no hace falta (§2). Mandan la simetría, la igualación de ± 1 mm (`restricciones.csv`) y el GND alrededor.

## 4. Cruces: cómo decidir

1. **Antes de cruzar:** intercambiar pines (DEC-0029) o piezas (DEC-0026), o cambiar el orden de la cadena, para que no haya cruce.
2. **Bajo el cuerpo de una pieza** (R20, R21, U6: DEC-0028).
3. **Si hay que cruzar con un puente de B.Cu, salta la red menos sensible:**
   - la de flancos más lentos, o la más corta frente a su Lc;
   - nunca una analógica en su recorrido, ni la red crítica si la otra no lo es.
4. **Coste de cada opción:**
   - el retorno de la red que pasa por encima (§3.2);
   - el cobre de disipación (`rutado.py cobre`);
   - las vías dentro de la banda de margen de las analógicas (`rutado.py margen`).
5. **Los límites de longitud de puente de VIGENTES** (filas FAB-04) siguen vigentes hasta que el usuario los cambie. Si un caso los supera, el parte da el cálculo del §3.2 y propone el cambio.

## 5. Comprobación

- `rutado.py estilo`: F1–F7 y F10 por red y capa; código 1 si falla alguna. Incluye lo de `rutado.py angulos`.
- `rutado.py margen` (analógicas) y `rutado.py cobre` (disipación).
- Checklist `gestion/checklists/layout.md`, sección «Señales» (los puntos `[juicio]` de §2–§4).

## Fuentes

- **[L]** *Aspectos prácticos de compatibilidad electromagnética e integridad de señal*, Día 2, «Pistas en circuitos impresos», pp. 35–53 (copia del usuario: `G:\Otros ordenadores\Mi PC\institut\MUISE\Diseño de circuitos impresos\Libro_EMC.pdf`). Retorno: pp. 38–40. Longitud crítica: pp. 41–46. Parámetros de línea y reflexiones: pp. 47–51. Microstrip y stripline: pp. 52–53.
- Texas Instruments, [SPRAAR7J, *High-Speed Interface Layout Guidelines*](https://www.ti.com/lit/pdf/spraar7) (rev. 2023): §2.3 igualación, §2.4 planos y cortes, §3.1–§3.11 pares diferenciales y giros.
- Espressif, [*ESP32-S3 Hardware Design Guidelines*, PCB layout design](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/): USB, UART, cristal y RF.
- Intel, [AN 958, *Board Design Guidelines*](https://www.intel.com/content/www/us/en/docs/programmable/683073/current/single-ended-trace-routing.html): diafonía (S ≥ 3H).
- Cadence, [*Differential pair length matching guidelines*](https://resources.pcb.cadence.com/blog/2025-differential-pair-length-matching-guidelines): serpentinas.
- Altium, [*PCB routing angle myths: 45° vs 90°*](https://resources.altium.com/p/pcb-routing-angle-myths-45-degree-angle-versus-90-degree-angle): a estas velocidades el ángulo no cambia las emisiones medidas; la forma es convención y fabricación.
- TI, [CC3135, *layout*](https://ti.com/document-viewer/CC3135/datasheet/GUID-ABAF0510-ACDF-4320-A568-0D510C84F976): R serie de 27–36 Ω junto al *driver*.
