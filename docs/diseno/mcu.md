# Bloque MCU: módulo, USB-C, arranque, UART, LED y tabla de GPIO (SPEC-0020)

**Estado:** **Rev. SPEC-0047 paso 2 (2026-12-04, DEC-0029 y DEC-0031: filtros del ADC en su origen, §9.2 y §12): analógicas en GPIO3–7, 9 y 10 (pines 4–7 y 15–18 del módulo); GPIO3 como entrada de IS3; quedan libres GPIO1, 2, 8, 17, 18 y 37; §0, §5.2, §9, §12 y Anexo B.** **Rev. SPEC-0044 (2026-12-02, DEC-0023): v3.0 con 5 canales; GPIO9 y GPIO17 (IS6 e IN6) quedan libres, §0 y §9.2. Paso 2 (DEC-0024): U5 con la antena a 2,5–3,0 mm del borde, §0, §3, §12, §13 y §14.** Propuesta para validación. **Autor:** ing-esquematicos · **Fecha:** 2026-11-05. **Rev. VAL-0020-01** (2026-11-06): referencias renumeradas (C23–C26), DEN común fijado por DEC-0007, observaciones 02–07. **Rev. SPEC-0022** (2026-11-07): esquema dibujado (`hardware/v2/mcu.kicad_sch`); huellas `esp-riego:` y stock de SPEC-0021; cambios de compra de DEC-0007 (C23 → C15849, D5 → KT-0603R; U6 se queda en ST, §4); IS de SPEC-0023 (§9.2, Anexo B). **Rev. VAL-0022-01** (2026-11-07): I_mín de D5 en el peor caso (§7) y ficha y polaridad del KT-0603R (§11, Anexo A). **Rev. SPEC-0031** (2026-11-15): EXP-01 retirado (DEC-0011; GPIO37 libre); GPIO36 pasa a EXP_EN, salida con *pull-down* (`viabilidad-expansion.md` §10.6); GPIO39 pasa a BTN_INT, INT del expansor de los pulsadores (DEC-0013); bus de la placa a 100 kHz.
**Requisitos:** MCU-01…MCU-07, ALI-07 (comprobación de U4: AP2114H-3.3TRG1 desde SPEC-0038; TLV1117LV hasta SPEC-0037), REL-04, REL-10 (pines de IS), AMB-01, EXP-02 y EXP-03 (pines).
**Precios y stock:** LCSC, consulta del 2026-11-05 (`wmsc.lcsc.com/.../product/detail?productCode=…`); C2913198 y los cambios de compra de DEC-0007 revisados el 2026-11-06. Tipo Basic/Extended y stock de JLCPCB: SPEC-0021 (2026-11-06) y API de JLCPCB (2026-11-07) para C2286, C15849 y C2687116.

> Datasheets (las páginas son las impresas en el documento):
> - **WROOM-1:** ESP32-S3-WROOM-1/1U Datasheet v1.8 (`hardware/componentes/datasheets/ESP32-S3-WROOM-1.pdf`).
> - **S3:** ESP32-S3 Series Datasheet v2.2 (espressif.com, descargado el 2026-11-05).
> - **HDG:** ESP32-S3 Hardware Design Guidelines, *release master* (docs.espressif.com, generado el 2026-11-05).
> - **AP:** AP2114 Rev. 2.2 (ene. 2013; `hardware/componentes/datasheets/AP2114H-3.3TRG1.pdf`), U4 desde SPEC-0038. **TLV:** TLV1117LV SBVS160C (ene. 2023), U4 hasta SPEC-0037. **LMR:** LMR36520 SNVSBF0C (nov. 2025). **TPS2116:** SLVSFG1A (may. 2021).
> - **BTT:** BTT6050-1ERA Rev. 1.00 (`hardware/componentes/datasheets/BTT6050-1ERA.pdf`).
> - **USBLC6:** USBLC6-2SC6 Rev 5 (ficha). **UMW:** UMW USBLC6-2SC6, nov. 2024 (PDF de LCSC, C2687116). **TYPE-C:** TYPE-C-31-M-12 (ficha).
> - **KT-0603R:** PDF de LCSC (C2286). **CL10A105KB8NNNC:** SimSurfing (curvas DC-bias y TCC; VAL-0021-01).


> **DEC-0040 (2026-12-14):** sin pulsadores manuales (EXP-03 retirado). GPIO39 (`BTN_INT`) queda libre y sin conectar (U5-32); el bus I²C de la placa solo lleva el SHT40 (sigue a 100 kHz). Las filas de los pulsadores, U18, R79 y `BTN_INT` de este documento quedan como historial.

## 0. Resumen

| Función | Pieza principal | Alternativa | Requisito |
|---|---|---|---|
| MCU | ESP32-S3-WROOM-1-**N8** (8 MB de flash, sin PSRAM, −40…85 °C), C2913198 | ESP32-S3-WROOM-1-N16 (C2913199) | MCU-01 |
| Antena | Antena del módulo en el borde lateral, en una esquina, con su extremo a **2,5–3,0 mm** del borde (DEC-0024; al ras con DEC-0016, fuera del borde en la propuesta original) y la franja hasta el borde sin cobre; se aparta de la HDG §1.4.7 (§3) | — | MCU-02 |
| USB-C | HRO TYPE-C-31-M-12 (C165948) + USBLC6-2SC6 de ST (C7519) + CC 2 × 5,1 kΩ + 2 × 22 Ω en serie | TYPE-C-31-M-12A (C5337088). El UMW (C2687116) no se acepta como alternativa (§4) | MCU-03, ALI-08 |
| RESET / EN | RC de 10 kΩ / 1 µF (C15849, Basic; DEC-0007) + pulsador XKB TS-1187A-B-A-B (C318884, Basic) | TS-1187A-C-E-B (C318887; 2,5 mm de alto y 260 gf) | MCU-04 |
| BOOT / GPIO0 | *Pull-up* de 10 kΩ + pulsador igual al de RESET | ídem | MCU-04 |
| UART | Tira de 4 pines a 2,54 mm (3V3 · TX · RX · GND), 470 Ω en TXD0 | tira de 40 pines cortada (C2337) | MCU-06 |
| LED de estado | KT-0603R (rojo, V_F 1,8–2,4 V, C2286, Basic; DEC-0007) + 1 kΩ en GPIO40 | KT-0603YG (verde-amarillo, C2289, Extended) | MCU-07 |
| Desacoplo | 22 µF X5R 0805 (C45783) + 100 nF (C14663, Basic; DEC-0007) en el pin 3V3 | — | ALI-07 |

Resultados clave:

- **GPIO (MCU-05):** caben las 7 entradas analógicas en ADC1 (VIN_SENSE, LIM_IMON e IS1–IS5) en GPIO3–7, 9 y 10, los pines 4–7 y 15–18 del módulo, del lado por el que llegan sus pistas (DEC-0029); GPIO3 solo como entrada (§5.2). Las salidas van solo en pines sin *pull-up* ni pulso alto en el arranque. Hay **un DEN común** a los 5 canales (§9.2, fijado por DEC-0007). Quedan **6 pines libres: GPIO1, 2, 8, 17, 18 y 37** (DEC-0029; GPIO9 y 17 eran IS6 e IN6 en la v2.0, DEC-0023); GPIO39 lleva el INT de los pulsadores (DEC-0013). La variante con un DEN por canal (§9.3) queda descartada: ocupa los 28 pines.
- **REL-04:** con el *chip* en reset, en el arranque y en el modo de descarga, los pines de IN, DEN y LIM_EN están en alta impedancia o a nivel bajo. Las resistencias de *pull-down* fijan el nivel bajo (≤ 5 mV frente a V_IN(L) ≤ 0,8 V). El OTA y los reinicios por software se cubren desde el firmware (§10).
- **EN:** con la rampa más lenta del raíl de 3,3 V (*soft-start* del buck de 6 ms y τ mínimo), EN está a ≤ 0,16·VDD (0,159 con C15849) cuando VDD llega a 3,0 V: el *chip* sigue en reset hasta que el raíl es estable (§5).
- **3,3 V (ALI-07):** 0,43 A de pico (0,45 A de diseño), con 1 A de capacidad. Con U4 AP2114H (SPEC-0038), la caída es ≤ 0,41 V, y el margen es de 1,13 V con el buck y de 0,66 V con USB a 4,40 V. T_J = 109 °C a 60 °C de ambiente. Pico de Wi-Fi: ≤ 50 mV de caída. Cumple (§8.3).
- **Piezas:** símbolos oficiales de KiCad 10; huellas propias `esp-riego:` para U5 (vías del EPAD a 0,3/0,6), SW1/SW2 (3D propio) y J2 (3D de respaldo), hechas en SPEC-0021 (§11).

## 1. Datos de partida

| Dato | Valor | Origen |
|---|---|---|
| Raíl de 3,3 V | U4 AP2114H desde +5V; 4,881–5,107 V por el buck y VBUS por el TPS2116 | `alimentacion.md` §3.8 y §3.9 |
| Precisión de +3V3 | Envolvente de diseño ± 2,7 % → 3,211–3,389 V; U4 AP2114H da ± 2,3 % → 3,224–3,376 V (SPEC-0038) | `alimentacion.md` §3.9 |
| Ambiente del módulo | 50 °C + 10 °C dentro de la caja = **60 °C** | §5 de `docs/02`, checklist de esquema |
| Pines que pide alimentación | VIN_SENSE, LIM_IMON (ADC1, 6 dB), LIM_EN (salida, R5 de 10 kΩ a GND), LIM_FLT (entrada, R6 de 10 kΩ a +3V3) | `alimentacion.md` §6 |
| Pines de las salidas | 5 × IN, DEN, 5 × IS a ADC1 con R_SENSE de 10 kΩ; R_IN = R_DEN = 10 kΩ | `estudio-salidas.md` S7, §11.5; BTT §6.4, p. 19 |
| Expansión | I²C, EXP_INT, EXP_EN, +3V3_EXP, +5V_EXP y GND en J10 | EXP-02; `viabilidad-expansion.md` §10 y `conectores.md` §2 |
| Pulsadores | 6 pulsadores leídos por un TCA9554 en el bus de la placa, INT en GPIO39 | EXP-03; DEC-0013 y `conectores.md` §3 |

## 2. Módulo (MCU-01)

- **ESP32-S3-WROOM-1-N8:** flash de 8 MB *quad*, sin PSRAM (WROOM-1 tabla 1-1, p. 3).
  - Temperatura: −40…85 °C. Las variantes R8/R16V solo llegan a 65 °C (p. 3): margen de 25 °C sobre los 60 °C de la caja, frente a 5 °C con ellas.
  - Sin PSRAM octal, GPIO35–37 quedan libres (tabla 3-1, nota b, p. 12): GPIO35 y 36 se usan y GPIO37 queda libre (§9). **La placa no admite variantes R8 ni R16V.**
  - 8 MB bastan para ESPHome con OTA (dos particiones de aplicación de ≤ 3 MB cada una).
- Alimentación: 3,0–3,6 V, con una fuente de ≥ 0,5 A (tabla 6-2, p. 27). El AP2114H da ≥ 1 A (§8.3).
- C2913198 (Extended): stock 2 776 en JLCPCB (2026-11-06). 4,93 $ (1–9 uds.) y 4,25 $ (10–29 uds.).
- Alternativa: N16 (C2913199, stock 2 297, 4,96 / 4,44 $), con la misma huella y los mismos pines. N4 (C2913197) no cumple MCU-01.
- Símbolo oficial `RF_Module:ESP32-S3-WROOM-1`; huella `esp-riego:ESP32-S3-WROOM-1` (SPEC-0021): la oficial con las 12 vías del EPAD a 0,3/0,6 mm (FAB-02). Conserva la zona de *keepout* de la antena en todas las capas de cobre (§3) y el modelo 3D oficial.
- EPAD (pin 41) a GND, con vías térmicas y poca pasta: el exceso levanta el módulo (WROOM-1 §9, p. 41).

## 3. Antena (MCU-02)

Fuente: HDG §1.4.7 (pp. 28-31, Fig. 24 y 26) y WROOM-1 §11.2 (p. 46).

- **Posición:** módulo en una esquina, con la antena **sobresaliendo del borde lateral** (posiciones 3 o 4 de la Fig. 24, p. 30). Los laterales están reservados para la antena (FAB-07).
  - El punto de alimentación de la antena (*feed point*) mira hacia la esquina de la placa.
  - Según la Fig. 24 («*antenna feed point on the right*»), es el lado derecho del módulo con la antena arriba. El layout lo confirma con el modelo 3D.
- **Colocación de la v3.0 (DEC-0016 y DEC-0024):** U5 con giro 90 en el borde izquierdo y el extremo de la antena (caja de F.Fab, y = −12,75 de la huella) a **2,7 mm** del borde (regla A01: 2,5–3,0 mm), para que JLCPCB lo monte sin rieles (§2.3 de sus condiciones de montaje: 2,5 mm del cuerpo al borde; `estudio-coste.md` §7). Es **un apartamiento de la HDG**: HDG §1.4.7, p. 30: «If the antenna cannot extend beyond the board edge, the feed point should still be placed as close to the board edge as possible». La franja entre la antena y el borde (2,7 × 48 mm) va sin cobre en las dos capas: zona de la huella y área de regla «Antena U5» de la PCB, de x = 87,75 a 108,75 mm, que salen del contorno. Riesgo en §14.
- **Si la antena no puede sobresalir:**
  - Zona libre de 6 mm (alto de la antena) × ≥ 15 mm hacia el lado contrario al punto de alimentación, recortando la placa (Fig. 26, p. 31).
  - Las cotas «Max 1» y «Max 2» de la Fig. 26 fijan la alineación del módulo con los bordes.
  - En la placa, nada de cobre, pistas, vías ni componentes dentro del *keepout* de la huella oficial (21 × 48 mm, en todas las capas).
- **Caja:** ≥ 15 mm libres alrededor de la antena en todas direcciones, dentro de la caja (HDG p. 30). Se comprueba con la decisión D5 (caja).
- **Lejos de:**
  - el buck (SW, L1), las salidas (*high-side*), el USB, la UART y el SHT4x: **objetivo del autor de ≥ 15 mm** del área de la antena. No es un requisito de la HDG: la HDG da 15 mm solo como zona libre dentro de la caja (p. 30), y para el USB y la UART pide «*as far away from the antenna as possible*» (§1.4.4, p. 28);
  - en la placa de 100 × 100 mm (DEC-0016) puede no ser realizable: el *floorplan* justifica una distancia menor si hace falta.
- **Tamaño:** si la antena sobresale, el módulo asoma ≈ 6 mm del contorno. Si FAB-08 (≤ 100 mm) cuenta lo que sobresale, el ancho de la placa baja a ≤ 94 mm. Lo decide el *floorplan*, con la decisión D5 (caja).
- Hay que poner abundante cobre de GND y vías de cosido junto a la antena, pero fuera de la zona libre (HDG p. 30).

## 4. USB-C (MCU-03, ALI-08)

```
J2 VBUS (A4/A9/B4/B9) ─┬─ U6 pin 5 (VBUS) ─┬─ C26 4,7 µF ── VBUS → U3 VIN2 (alimentación)
J2 CC1 (A5) ─ R18 5,1 kΩ ─ GND           │
J2 CC2 (B5) ─ R19 5,1 kΩ ─ GND           │
J2 D+ (A6+B6) ─ U6 I/O1 (1↔6) ─ R20 22 Ω ─ GPIO20 (USB_D+)
J2 D− (A7+B7) ─ U6 I/O2 (3↔4) ─ R21 22 Ω ─ GPIO19 (USB_D−)
J2 SBU1/SBU2 sin conectar · J2 SHIELD a GND · U6 pin 2 a GND
```

- **CC:** 5,1 kΩ al 1 % a GND en cada CC, como *sink* (MCU-03).
  - Con una fuente Type-C da como mínimo el perfil por defecto de USB.
  - Sin ellas, un cargador C-C no da VBUS.
- **ESD:** USBLC6-2SC6 junto al conector.
  - *Clamping* V_CL de 12 V a 1 A y de 17 V a 5 A (8/20 µs), y 3,5 pF máx. por línea (ficha, tabla 2, p. 2): apto para 12 Mb/s.
  - Las líneas de datos pasan por los pines de I/O, sin derivaciones.
  - El pin VBUS del USBLC6 va a VBUS: protege también la entrada VIN2 del TPS2116.
  - **Cambio de compra a UMW (C2687116), propuesto por SPEC-0021: no se aplica.** Comparación de datasheets:

| Parámetro | ST USBLC6-2SC6 (tabla 2, p. 2) | UMW USBLC6-2SC6 (§6, p. 3) | Valoración |
|---|---|---|---|
| Tensión de trabajo | I_RM ≤ 150 nA a **V_RM = 5,25 V** | **V_RWM = 5 V**; I_R ≤ 0,1 µA a 5 V; sin dato a 5,25 V | **Peor:** VBUS llega a 5,25 V (máximo de USB 2.0) y queda fuera del rango que garantiza el UMW |
| V_BR | ≥ 6 V a 1 mA (VBUS–GND) | 6–9 V a 1 mA, sin decir entre qué pines | Igual en el mínimo; sin la condición |
| V_CL (8/20 µs) | 12 V a 1 A · 17 V a 5 A, de cualquier I/O a GND | 10 V a 1 A · 15 V a 6 A, sin decir entre qué pines | Mejor en cifra, sin la condición |
| Capacidad | I/O–GND ≤ 3,5 pF; I/O–I/O ≤ 1,7 pF | I/O–GND ≤ 1 pF; I/O–I/O ≤ 0,4 pF | Mejor |
| Pinout | 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS | Mismo dibujo (p. 1), sin numeración ni esquema interno | No comprobable del todo |
| Coste y línea | Extended, 0,1624 $ | Extended, 0,0478 $ | −0,11 $/placa; no quita ningún cargo *extended* |

  - DEC-0007 solo autoriza cambios que no empeoren ninguna especificación: con V_RWM = 5 V < 5,25 V y un datasheet sin condiciones de medida ni esquema interno, la equivalencia no queda demostrada. U6 sigue siendo el de ST.
- **22 Ω en serie** junto al módulo: valor inicial de la HDG §1.3.13 (p. 18). Los condensadores a GND que la HDG deja «sin montar» no se ponen.
- **Condensador de VBUS:** C26 = 4,7 µF 16 V X5R 0603 (C19666). Con el C15 de 1 µF del TPS2116 (`alimentacion.md` §3.8) suman 5,7 µF, por debajo de los 10 µF que admite USB 2.0 en un dispositivo.
- **Corriente con solo USB:**
  - 3,3 V: 0,45 A, por debajo de los 0,5 A de un puerto USB 2.0.
  - El 5 V de la expansión (0,30 A) no cabe en un puerto USB 2.0. Con solo USB se programa sin la expansión o con poca carga en ella (ALI-08 solo exige la lógica).
- Unión al raíl de 5 V por el TPS2116, en modo prioridad del buck (`alimentacion.md` §3.8): VBUS no retroalimenta la entrada ni el PC.
- Con solo USB, VIN_SENSE ≈ 0 V: el firmware sabe que no hay 24 V sin usar el pin ST del TPS2116, que queda sin conectar.

## 5. EN, RESET y BOOT (MCU-04)

### 5.1 EN

- R16 = 10 kΩ de +3V3 a EN y C23 = 1 µF 50 V X5R ±10 % (Samsung CL10A105KB8NNNC, C15849, Basic) de EN a GND, junto al pin 3. SW1 (RESET) va en paralelo con C23.
  - Cambio de compra de DEC-0007 (propuesto en SPEC-0021): sustituye a C106248 (Yageo X7R 16 V, Extended) y quita una referencia *extended*. X5R basta: el módulo está a ≤ 60 °C (X5R hasta 85 °C) y 50 V ≫ 3,3 V.
  - Es el valor que recomienda Espressif (WROOM-1 §9, p. 41; HDG §1.3.3, p. 8).
- Umbrales: el reset es seguro con EN ≤ V_IL_nRST = 0,25·VDD y la liberación, con EN ≥ V_IH_nRST = 0,75·VDD (S tabla 5-4, p. 65). Además, t_STBL ≥ 50 µs desde que el raíl es estable y t_RST ≥ 50 µs de pulso (WROOM-1 tabla 4-6, p. 16).
- Simulación numérica de la red RC (paso de 1 µs; VDD = +5V − 0,3 V desde el UVLO del LDO, limitada a 3,3 V), con τ entre 7,16 ms y 11,1 ms. τ mín. = 10 kΩ × 0,99 × 1 µF × 0,90 (tolerancia ±10 %) × 0,816 (−18,4 % a 3,3 V DC) × 0,984 (−1,6 % a 60 °C) = **7,16 ms**, con las curvas de SimSurfing de CL10A105KB8NNNC (comprobadas en VAL-0021-01); τ máx. = 10 kΩ × 1,01 × 1 µF × 1,10 = 11,1 ms:

| Arranque del raíl de 3,3 V | VDD llega a 3,0 V en | EN/VDD en ese momento (τ mín. 7,16 ms) | EN ≥ 0,75·VDD en (τ 7,16–11,1 ms) |
|---|---|---|---|
| Escalón (USB ya presente, rearme) | 0 | 0 | 9,9–15,4 ms |
| VBUS por el TPS2116 (1,7 ms de subida, TPS2116 §8.2.2, p. 15) | 1,55 ms | ≈ 0,10 (escalado desde 0,10 con 7,35 ms) | ≈ 11–16 ms |
| Buck con t_SS = 3 / 6 ms (LMR p. 7) y el LDO desde 1,95 V (UVLO del TLV1117LV, U4 hasta SPEC-0037, p. 5; el AP2114H no publica UVLO y funciona desde 2,5 V, p. 7) | 1,98 / 3,96 ms | 0,084 / **0,159** | 11,3–18,3 ms |
| Cota pesimista: rampa lineal de 0 a 3,3 V en 6 ms | 5,46 ms | 0,300 | 13,1–18,5 ms |

- **Cumple:** en los casos reales, EN ≤ 0,159·VDD < 0,25·VDD cuando el raíl llega a 3,0 V (margen 0,091·VDD). Con C106248 (τ mín. 7,35 ms) era 0,155: el cambio a C15849 cuesta 0,004·VDD. El *chip* no sale de reset antes de que el raíl sea estable, y lo hace entre 10 y 18 ms después (≫ 50 µs).
  - Con el TPS2116, que solo conecta VIN1 por encima del umbral de PR1 (3,9–4,72 V) y con su *soft-start*, el caso del buck baja a 0,04–0,08: el de la tabla es conservador.
  - La cota pesimista no es física: el +5V no llega al LDO hasta que el TPS2116 conecta VIN1 (≥ 3,9 V) o VBUS (subida de 1,7 ms), así que el arranque de EN no depende del UVLO de U4. Con τ mín. supera el umbral (0,300), y no es caso de diseño.
  - Si el prototipo arranca mal con fuentes lentas, C23 se sube a 2,2 µF (≈ 0,08 en el caso del buck de 6 ms, estimado por escalado).
- **Reset con el pulsador:** cortocircuita C23. El pulso dura ≫ 50 µs. Al soltar, el *chip* arranca a los 10–15 ms.
- **Apagado y vuelta rápida:** si la tensión se corta y vuelve en menos de ≈ τ, EN puede no bajar del umbral. El detector de *brown-out* del ESP32-S3 resetea igualmente al caer VDD. La HDG pide un supervisor solo con arranques lentos, ciclos frecuentes o fuentes inestables (p. 9); la fuente LED no está en esos casos. No se añade supervisor: queda como prueba del prototipo (§14).

### 5.2 BOOT (GPIO0)

- R17 = 10 kΩ de GPIO0 a +3V3 y SW2 de GPIO0 a GND. **Sin condensador** en GPIO0 (HDG §1.3.9, p. 15: *pull-up* recomendado; un condensador grande puede dejar el *chip* en descarga).
- Descarga: mantener BOOT, pulsar y soltar RESET. GPIO0 se muestrea con t_H ≥ 3 ms (WROOM-1 tabla 4-2, p. 14) y GPIO46 está a 0 por su *pull-down* interno: arranque conjunto de descarga (tabla 4-3, p. 14).
- Por USB no hacen falta los pulsadores: el controlador USB-Serial/JTAG reinicia el *chip* en modo de descarga.
- **GPIO3, entrada analógica de IS3 (DEC-0029).** Como *strapping* solo elige la fuente del JTAG si se quema `EFUSE_STRAP_JTAG_SEL`; con los eFuse por defecto no tiene efecto (WROOM-1 tabla 4-5, p. 16). MCU-05 lo admite como entrada. Condiciones:
  - solo entrada (ADC1_CH2); no se usa como salida;
  - el firmware no quema `EFUSE_STRAP_JTAG_SEL` (Anexo B);
  - su nivel al arrancar no importa: con OUT_DEN bajo, IS3 está en alta impedancia y R_IS (R53, 820 Ω) deja el pin a GND (`salidas.md` §3).
- **GPIO45 y GPIO46, sin conectar:**
  - GPIO45 a 0 → VDD_SPI = 3,3 V, la tensión de la flash (tabla 4-4, p. 15). Si estuviera alto, la flash de 3,3 V recibiría 1,8 V y no arrancaría;
  - GPIO46 a 0 hace falta para la descarga.

## 6. UART de programación (MCU-06)

- J3, tira de 4 pines macho a 2,54 mm, vertical y THT: 1 = +3V3, 2 = TXD0 (GPIO43), 3 = RXD0 (GPIO44), 4 = GND. La serigrafía indica el sentido (TX del módulo).
- R22 = 470 Ω en serie con TXD0, junto al módulo. La HDG recomienda 499 Ω contra armónicos (§1.3.7, p. 13); se usa el valor más cercano de la serie E12 en la librería básica.
- **El pin de 3V3 es una referencia:** no sirve para alimentar la placa.
  - Si un adaptador lo alimenta, carga el raíl y, por el diodo de cuerpo del PMOS de paso de U4, el nodo de +5V (el AP2114 no limita ni especifica la corriente inversa, bloque funcional de la p. 3; el TPS2116 bloquea hacia VIN1).
  - Serigrafía: «3V3 OUT». Para programar sin fuente se usa el USB-C (ALI-08).
- Adaptador de 3,3 V: el ESP32-S3 no tolera 5 V (V_IH máx. = VDD + 0,3 V, S tabla 5-4, p. 65).
- No hay reinicio automático por DTR/RTS: con la UART se usan BOOT y RESET a mano. MCU-06 no lo pide.

## 7. LED de estado (MCU-07)

- GPIO40 → R23 = 1 kΩ → D5 KT-0603R (rojo, C2286, Basic) → GND, activo alto.
  - **Cambio de compra de DEC-0007** (propuesto en SPEC-0021, ordenado por el coordinador en SPEC-0022): sustituye al KT-0603YG (C2289, Extended). Quita una referencia *extended* y usa la misma línea que D4 y los LED de canal (`salidas.md` §7).
  - KT-0603R: V_F 1,8–2,4 V a 20 mA (PDF de LCSC C2286, p. 4); I_F ≤ 25 mA y P_d ≤ 40 mW (p. 3).
  - I_típ = (3,3 − 1,9)/1 k ≈ 1,4 mA.
  - I_máx ≤ (3,389 − 1,6)/1 k = 1,8 mA, con V_F ≥ 1,6 V a corriente baja (supuesto conservador, por debajo del mínimo de 1,8 V a 20 mA) ≪ 25 mA. R23: 1,8² mA × 1 kΩ = 3,2 mW ≪ 100 mW (0603).
  - I_mín (peor caso) ≥ (0,8 × 3,211 − 2,45)/(1 k × 1,01) = (2,569 − 2,45)/1,01 k ≈ **0,12 mA**, con V_OH ≥ 0,8·VDD (S tabla 5-4), VDD mín. 3,211 V (§1), V_F máx. a 20 mA más la tolerancia de ±0,05 V (2,45 V; p. 4) y R23 +1 % (VAL-0022-01-02). Cota pesimista: a corriente baja la V_F real es ≈ 1,85 V (curva de la p. 5), y con 1,90 V sale (2,569 − 1,90)/1,01 k ≈ 0,66 mA.
  - **Visibilidad:** el datasheet solo da la intensidad a 20 mA (p. 3), así que no garantiza el brillo a 0,12 mA; un LED rojo AlGaInP a esa corriente es tenue pero, en general, se ve en interior. No es un requisito (MCU-07 no fija brillo) y el LED no indica nada crítico: se acepta. Si en las pruebas se ve poco, R23 = 470 Ω (I_máx ≈ 3,8 mA ≪ 25 mA) sin cambiar huella.
- Excitación directa desde el GPIO: a diferencia del LED de canal, este no indica nada crítico y su brillo no tiene que estar garantizado. R23 no cambia.
- **Color:** con el cambio, D4 (alimentación), D5 (estado) y D6–D10 (canales) son rojos. El LED de estado se distingue por su posición y por la serigrafía «STATUS» (§12), no por el color. Si se quiere distinguir por color, la alternativa es el KT-0603YG (verde-amarillo, AlGaInP, V_F 2,0–2,2 V; C2289, Extended), con la misma huella y la misma R23. Descartado el KT-0603G (verde InGaN, V_F 3,1 V): no tiene margen con 3,3 V.
- Se usa GPIO40 porque en el modo de descarga USB-OTG la ROM lo pone a nivel alto (HDG tabla 12, p. 19). Ahí el LED encendido avisa de que el *chip* está en descarga, sin riesgo. No sirve para ninguna salida ni para el limitador.

## 8. Desacoplo y raíl de 3,3 V (ALI-07)

### 8.1 Desacoplo del módulo

- C24 = 22 µF 25 V X5R 0805 (C45783) y C25 = 100 nF 50 V X7R (Yageo CC0603KRX7R9BB104, C14663, Basic; cambio de compra de DEC-0007 en lugar de C1591), en el pin 2 (3V3), según la Fig. 9-1 de WROOM-1 (p. 41: C1 22 µF y C3 0,1 µF).
  - *Derating* de C24 (SimSurfing CL21A226MAQNNN): −32,3 % a 3,3 V y −3,5 % a 60 °C; tolerancia ±20 % (LCSC C45783). Efectivo: 22 × 0,677 × 0,965 × 0,8 = **11,5 µF** en el peor caso (14,4 µF típicos) ≥ 10 µF, que la HDG pide en VDD3P3 para los picos de transmisión (§1.3.2, p. 8) ✔.
- Con C19 (10 µF) y C21 (100 nF) a la salida del LDO (`alimentacion.md` §3.9): ≈ 25 µF efectivos en +3V3.

### 8.2 Presupuesto de +3V3

| Carga | Corriente | Fuente |
|---|---|---|
| Módulo, pico de TX 802.11b a 20,5 dBm, 100 % de ciclo | 355 mA | WROOM-1 tabla 6-4, p. 28 |
| SHT4x en medida (sin calentador) | 0,5 mA | ficha SHT4x, p. 9 |
| LED de estado (máx., KT-0603R) y LED de alimentación | 1,8 + 1,4 mA | §7; `alimentacion.md` §3.11 |
| *Pull-ups* de I²C a nivel bajo: placa 2 × 0,7 mA y expansión 2 × 1,5 mA | 4,4 mA | §11 |
| *Pull-ups* y *pull-downs* de control (R6, R5, IN y DEN) | ≈ 1,1 mA | §10.2 |
| LED de los canales, si se alimentan de +3V3 (REL-07, bloque de salidas) | ≤ 18 mA | reserva de 3 mA por canal para los 6 de la v2.0; con los 5 de la v3.0 quedan 3 mA de margen |
| 3,3 V del conector de expansión | ≤ 50 mA | `alimentacion.md` §4 |
| **Total** | **≈ 433 mA** (diseño: 0,45 A) | |

- El calentador del SHT4x (nivel de 200 mW) consume **60 mA típ. y 100 mA máx.** (Tabla 4, p. 9), durante ≤ 1 s y con un ciclo ≤ 10 % (Tabla 9, p. 13). No se usa (AMB-02). Si se usara, el total subiría a 433 + 100 = 533 mA, **0,55 A** con el valor de diseño (0,45 + 0,10 A): dentro de ≥ 1 A del AP2114H (1,8×; §8.3). En +5V serían 0,75 + 0,10 = 0,85 A durante el pulso, algo más que los 0,835 A que caben en los 4,8 W de ALI-12 (`alimentacion.md` §4); con el ciclo ≤ 10 %, 0,76 A de media. Si se llega a usar, hay que revisarlo en ALI-12.

### 8.3 Comprobación de U4 (AP2114H-3.3TRG1, SPEC-0038)

U4 pasa del TLV1117LV de TI (hasta SPEC-0037; stock 0) al AP2114H-3.3TRG1 (DEC-0018 P4). El cálculo completo está en `alimentacion.md` §3.9; aquí, lo que afecta al bloque MCU. V_DO ≤ 0,41 V a 0,45 A y 125 °C (750 mV máx. a 1 A y 25 °C, p. 12, con la deriva de la Fig. 32, p. 21).

| Comprobación | Cálculo | Resultado |
|---|---|---|
| Corriente | ≥ 1,0 A con VOUT de 3,25 a 3,35 V (AP2114 p. 12) frente a 0,45 A; el módulo pide una fuente de ≥ 0,5 A (WROOM-1 tabla 6-2) | ✔ (2,2×) |
| Caída con el buck | +5V mín. 4,881 V − 0,045 (TPS2116, 60 mΩ × 0,75 A) − 3,3 V − 0,41 V | Margen **1,13 V** ✔ |
| Caída con USB, puerto de 4,75 V | 4,75 − 0,03 (TPS2116, 60 mΩ × 0,5 A) − 3,3 − 0,41 | Margen 1,01 V ✔ |
| Caída con USB al mínimo de USB 2.0 en el dispositivo (4,40 V) | 4,40 − 0,03 − 3,3 − 0,41 | Margen **0,66 V** ✔ |
| Conmutación del TPS2116 (+5V hasta 3,9 V, `alimentacion.md` §3.8) | 3,9 − 0,045 = 3,855 V frente a 3,3 + 0,41 = 3,71 V | ✔ (transitorio, margen 0,145 V) |
| Disipación con el buck | (5,107 − 3,3) × 0,45 = 0,81 W; R_θJA ≤ 60 °C/W con ≥ 4 cm² (supuesta: el AP2114 solo publica 128 °C/W sin disipador, p. 7) → T_J = 60 + 49 = **109 °C** | ✔ (< 125 °C; apagado térmico a 160 °C, p. 12) |
| Disipación con USB a 5,25 V | (5,25 − 0,03 − 3,3) × 0,45 = 0,86 W → T_J = 112 °C | ✔ |
| Tensión del raíl | ± 2,3 % (`alimentacion.md` §3.9): 3,224–3,376 V. Los cálculos de la placa usan la envolvente de 3,211–3,389 V (± 2,7 %, la del TLV1117LV, U4 hasta SPEC-0037), que la contiene | ✔ |
| Pico de Wi-Fi (95 → 355 mA) | AP2114 Fig. 46 (p. 24): escalón de 0 a 1 A con C_OUT de 4,7 µF, caída ≤ 50 mV (1 división, típica). Aquí el escalón es de 0,26 A y hay ≈ 25 µF | VDD ≥ 3,224 − 0,05 = **3,17 V ≥ 3,0 V** ✔ (margen 0,17 V) |

**Conclusión:** el AP2114H cumple ALI-07 con este bloque. La caída transitoria del pico de Wi-Fi no cuenta en el ± 3 % de §6, que es la regulación en continua.

## 9. Tabla de GPIO de la placa (MCU-05)

### 9.1 Criterios

Datos: S tabla 2-1 (pp. 16-17), tabla 2-2 (pp. 18-19) y §4.2.2.1 (p. 59); HDG tablas 9-12 (pp. 15-19).

1. **Analógicas solo en ADC1, GPIO1–10.** ADC2 no funciona con el Wi-Fi activo (S §4.2.2.1, p. 59).
2. **Salidas (IN, DEN, LIM_EN):** solo en pines que, desde el reset hasta que arranca el firmware, estén en alta impedancia sin *pull-up* o en nivel bajo. Se excluyen:
   - los pines de arranque 0, 3, 45 y 46 (MCU-05);
   - **GPIO18**, con un pulso alto de 60 µs al arrancar (S tabla 2-2, p. 19);
   - **GPIO39** (MTCK), con *pull-up* débil tras el reset (S tabla 2-1, nota 7);
   - **GPIO40** (MTDO), que la ROM pone a nivel alto en el modo de descarga USB-OTG (HDG tabla 12, p. 19);
   - **GPIO43** (TXD0), activo en el arranque, y **GPIO44** (RXD0), con *pull-up*.
3. **GPIO1–17:** solo tienen pulsos **bajos** de 60 µs (S tabla 2-2), que no activan nada con lógica activa a nivel alto.
4. **GPIO19/20:** reservados al USB (MCU-03). GPIO35–37 están disponibles porque no hay PSRAM octal (§2).
5. **Pines restringidos (18, 39, 40):** solo como entradas, señales de drenador abierto con *pull-up* o el LED (§7).

Pines disponibles: hay 36 GPIO (0–21 y 35–48). Sin los 7 reservados (0, 19, 20, 43, 44, 45 y 46) y con GPIO3 solo como entrada (DEC-0029) quedan **29**. Se usan **23** (25 en la v2.0) y quedan 6 libres.

### 9.2 Asignación (variante A: DEN común, fijada por DEC-0007)

Estado: **Z** = alta impedancia, sin *pull* interno · **WPU/WPD** = *pull-up* o *pull-down* interno de ≈ 45 kΩ · **L↓** = pulso bajo de 60 µs al arrancar · **H↑** = pulso alto. «Flasheo» es el modo de descarga de la ROM, por USB-Serial/JTAG o por UART.

| GPIO | Pin del módulo | Señal | Bloque | Dir. | ADC1 | Reset (EN bajo) y arranque | Flasheo | Elemento externo |
|---|---|---|---|---|---|---|---|---|
| 0 | 27 | BOOT | MCU | E | — | WPU (arranque) | Bajo con BOOT pulsado | R17 10 kΩ a +3V3, SW2 a GND |
| 1 | 39 | — (libre; ADC1 de reserva; VIN_SENSE hasta SPEC-0047) | — | — | CH0 | Z, L↓ | Z | — |
| 2 | 38 | — (libre; ADC1 de reserva; LIM_IMON hasta SPEC-0047) | — | — | CH1 | Z, L↓ | Z | — |
| 3 | 15 | IS3 (solo entrada; *strapping* sin efecto con los eFuse por defecto, §5.2; DEC-0029) | Salidas | A | CH2 | Z | Z | R_SENSE 10 kΩ (salidas) + R_IS 820 Ω y C_IS 100 nF junto a R_SENSE, en su origen (DEC-0031); sin diodo (REL-10, `salidas.md` §3) |
| 4 | 4 | IS4 | Salidas | A | CH3 | Z, L↓ | Z | ídem |
| 5 | 5 | IS5 | Salidas | A | CH4 | Z, L↓ | Z | ídem |
| 6 | 6 | LIM_IMON | Alimentación | A | CH5 | Z, L↓ | Z | R4 10 kΩ, C5 100 nF |
| 7 | 7 | VIN_SENSE | Alimentación | A | CH6 | Z, L↓ | Z | R14/R15, C20 (`alimentacion.md` §3.10) |
| 8 | 12 | — (libre; ADC1 de reserva; IS5 hasta SPEC-0047) | — | — | CH7 | Z, L↓ | Z | — |
| 9 | 17 | IS2 | Salidas | A | CH8 | Z, L↓ | Z | ídem que IS3 |
| 10 | 18 | IS1 | Salidas | A | CH9 | Z, L↓ | Z | ídem que IS3 |
| 11 | 19 | IN1 | Salidas | S, activa alta | — | Z, L↓ | Z | R_IN 10 kΩ + **R_PD 100 kΩ** a GND + LED de canal (1 kΩ + KT-0603R, 1,5 mA; `salidas.md` §7) |
| 12 | 20 | IN2 | Salidas | S | — | Z, L↓ | Z | ídem |
| 13 | 21 | IN3 | Salidas | S | — | Z, L↓ | Z | ídem |
| 14 | 22 | LIM_FLT | Alimentación | E, activa baja (drenador abierto) | — | Z, L↓ | Z | R6 10 kΩ a +3V3 |
| 15 | 8 | IN4 | Salidas | S | — | Z, L↓ | Z | R_IN + R_PD + LED de canal |
| 16 | 9 | IN5 | Salidas | S | — | Z, L↓ | Z | ídem |
| 17 | 10 | — (libre; vale para salidas; IN6 hasta la v2.0) | — | — | — | Z, L↓ | Z | — |
| 18 | 11 | — (libre; solo entrada) | — | — | — | Z, L↓ y **H↑** | Z | — |
| 19 | 13 | USB_D− | MCU | E/S | — | Z, pulsos | USB activo | R21 22 Ω, U6 |
| 20 | 14 | USB_D+ | MCU | E/S | — | *pull-up* del USB, pulsos | USB activo | R20 22 Ω, U6 |
| 21 | 23 | LIM_EN | Alimentación | S, activa alta | — | Z | Entrada (RCV) | **R5 10 kΩ** a GND |
| 35 | 28 | EXP_INT | Conectores (EXP-02) | E, activa baja (drenador abierto) | — | Z | Z | R77 10 kΩ a +3V3 y FAULT de U14/U15 en el lado del MCU de R75 (470 Ω) → U17 → J10-9 (`conectores.md` §2) |
| 36 | 29 | EXP_EN | Conectores (EXP-02) | S, activa alta (habilita el limitador de los módulos) | — | Z | Z | **R78 100 kΩ** a GND en el lado del MCU de R76 (470 Ω) → U17 → J10-10 (REL-04, §10.2) |
| 37 | 30 | — (libre; vale para salidas) | — | — | — | Z | Z | — |
| 38 | 31 | OUT_DEN (común a los 5 canales) | Salidas | S, activa alta | — | Z | **Bajo** (VMO) | 5 × R_DEN 10 kΩ + **R_PD 100 kΩ** a GND |
| 39 | 32 | — (libre; BTN_INT hasta DEC-0040) | Conectores (EXP-03, retirado) | E, activa baja (INT de drenador abierto de U18) | — | Z → WPU | Bajo (VPO) | R79 10 kΩ a +3V3 (`conectores.md` §3; DEC-0013) |
| 40 | 33 | LED_STATUS | MCU | S | — | Z | **Alto** (OEN): LED encendido | R23 1 kΩ, D5 (rojo) |
| 41 | 34 | I2C_SDA (placa: SHT40 0x44 y TCA9554 0x20) | Sensores, Conectores | E/S (drenador abierto) | — | Z | Entrada | R24 4,7 kΩ a +3V3 |
| 42 | 35 | I2C_SCL (placa) | Sensores | S (drenador abierto) | — | Z | Entrada | R25 4,7 kΩ a +3V3 |
| 43 | 37 | UART_TX (TXD0) | MCU | S | — | WPU; mensajes de la ROM | TX activo | R22 470 Ω → J3-2 |
| 44 | 36 | UART_RX (RXD0) | MCU | E | — | WPU | RX activo | J3-3 |
| 45 | 26 | — (arranque VDD_SPI, sin conectar) | — | — | — | WPD | WPD | Ninguno; sin pistas |
| 46 | 16 | — (arranque, sin conectar) | — | — | — | WPD | WPD | Ninguno |
| 47 | 24 | I2C_EXP_SDA | Conectores | E/S (drenador abierto) | — | Z | Z | R73 100 Ω en serie; R71 2,2 kΩ a +3V3_EXP en el lado del conector; U16 → J10-5 |
| 48 | 25 | I2C_EXP_SCL | Conectores | S (drenador abierto) | — | Z | Z | R74 100 Ω; R72 2,2 kΩ a +3V3_EXP; U16 → J10-7 |

- Analógicas: 7 de los 10 canales de ADC1, en los pines 4–7 y 15–18 del módulo, del lado por el que llegan sus pistas (DEC-0029; `rutado-plan.md` §0). Quedan de reserva GPIO1, 2 y 8 (ADC1_CH0, CH1 y CH7).
- Libres: GPIO1, 2 y 8 (cualquier uso; ADC1_CH0, CH1 y CH7), GPIO17 (cualquier uso, también salida), GPIO18 (solo entrada) y GPIO37 (cualquier uso, también salida). GPIO1, 2, 8 y 17 quedan sin conectar en el esquema (U5-39, 38, 12 y 10). GPIO39 lleva BTN_INT (DEC-0013).
- Atenuación del ADC: VIN_SENSE y LIM_IMON a 6 dB (`alimentacion.md`). IS1–IS5 también a 6 dB (`salidas.md` §3.2): V_ADC ≤ 2,32 V a 30 V en fallo (≤ 3,1 V, REL-10), acotado por el divisor R_SENSE/R_IS sin diodo; a 6 dB el fallo satura la lectura (4095). Máximo del pin: VDD + 0,3 V (S tabla 5-4).
- **Dos buses I²C** (el ESP32-S3 tiene dos controladores):
  - un fallo, un corto o la capacidad del cable de expansión no bloquea el SHT4x (AMB-01);
  - cada bus lleva sus propias resistencias de *pull-up*;
  - los dos van a **100 kHz**: el de la placa porque el TCA9554 de los pulsadores alarga la pista hasta el centro (t_r ≈ 0,28 µs con ≈ 70 pF, `conectores.md` §3.3; DEC-0013) y el de expansión por el cable (`viabilidad-expansion.md` §10.4).
- **Los números de GPIO de esta tabla son fijos para el esquema y para el YAML.** Si el layout pide permutarlos, se cambia antes este documento (así lo hizo DEC-0029 en SPEC-0047).

**Por qué un DEN común (DEC-0007 cambia el «IN, DEN e IS por canal» de la spec por «IN e IS por canal, DEN común»):**

- Con un IS por canal en su propio ADC1, el DEN por canal no aporta diagnóstico. El BTT6050 deja IS en alta impedancia con DEN bajo y da la corriente del canal o I_IS(FAULT) con DEN alto (BTT §7.2, tabla 8, p. 24). Con todos los DEN altos, cada ADC lee su canal sin interferencias.
- La carga abierta en OFF (con R_OL y el bus habilitado) se lee igual canal a canal.
- El reinicio tras un enclavamiento térmico lo hace IN, no DEN (BTT §6.5.2, p. 21: «*Only the IN pin signal toggling can re-activate the power stage*»).
- Ahorra 5 GPIO: con ellos caben EXP-02 en sus 4 pines (35, 36, 47 y 48) y el INT de los pulsadores (39), y quedaban 3 libres (10, 18 y 37) con 6 canales; con los 5 de la v3.0, 5 (9, 10, 17, 18 y 37). Con un DEN por canal y 6 canales no quedaba ninguno (§9.3).
- Carga del GPIO38: 5 × I_DEN(H) ≤ 25 µA (BTT tabla 10, p. 34) + 33 µA de R_PD = 158 µA. La caída de V_OH es despreciable (I_OH típ. 40 mA con V_OH ≥ 2,64 V). V_DEN ≥ 2,64 − 25 µA × 10 kΩ = 2,39 V ≥ V_DEN(H) mín. 2,0 V ✔.
- Con la segunda fuente BTT6030-2ERA (DEN por *chip*, DSEL e IS compartidos por pareja; `estudio-salidas.md` §11.4), el DEN común sigue valiendo. Basta un **DSEL común** a los 3 *chips* (1 GPIO) y quedan 3 ADC1 libres (`salidas.md` §10); es otro *routing* (otra spec).

### 9.3 Variante B (un DEN por canal; descartada por DEC-0007)

Cumple REL-04 (ningún pin tiene WPU ni pulso alto) y cabe, pero ocupa 28 de 28 pines y limita la expansión:

| Cambio respecto a la variante A | GPIO |
|---|---|
| DEN1–DEN6 | 38, 10, 35, 36, 47 y 48 |
| Un solo bus I²C para el SHT4x y la expansión | 41 y 42 |
| EXP_INT (drenador abierto) | 39 |
| EXP_IO2, **solo entrada** (pulso alto al arrancar) | 18 |
| Libres | Ninguno (GPIO3, solo como entrada, sin usar) |

Coste: 5 × R_PD y 5 × R_DEN más, el bus I²C de la placa expuesto al cable de expansión y ningún pin para lo que pida SPEC-0006. **Descartada.**

## 10. Estado seguro durante el arranque, el reset y el flasheo (REL-04)

### 10.1 Pines de control

| Fase | Estado de IN1–5, OUT_DEN, LIM_EN y EXP_EN | Fuente |
|---|---|---|
| Sin 3,3 V, o 3,3 V subiendo con EN bajo | *Chip* apagado; pines sin excitar. Los fija la R_PD | §5.1 |
| Reset (EN bajo, pulsador o RC) | Z sin *pull* (columna «*At Reset*») | S tabla 2-1, pp. 16-17 |
| Encendido | GPIO11–17: pulso **bajo** de 60 µs; GPIO21, 36 y 38: sin pulsos | S tabla 2-2, pp. 18-19 |
| ROM y muestreo de los pines de arranque (t_H 3 ms) | Z («*After Reset*»: solo IE) | S tabla 2-1 |
| Flasheo (descarga por USB o UART) | La ROM no configura estos pines. Con USB-OTG: GPIO38 **bajo**, GPIO21 entrada | HDG tabla 12, p. 19 |
| *Bootloader* y arranque de ESPHome | Z hasta que ESPHome los configura con `restore_mode: ALWAYS_OFF` | Anexo B |
| *Brown-out*, *watchdog* de sistema, reset por USB | Reset del sistema → como «Reset» | — |
| OTA y `esp_restart()` (reset de CPU) | **Los registros de GPIO pueden conservar el nivel hasta que la aplicación los reconfigura.** Lo cubre el firmware: todo a bajo en `ota: on_begin` y en `on_shutdown` (Anexo B) | Interpretación del autor; se comprueba en el prototipo |

Hay dos barreras independientes. Con LIM_EN bajo, el bus de las salidas está apagado aunque un IN subiera. Con JP1 cerrado (sin limitador, DEC-0006) solo queda la R_PD de cada IN (`alimentacion.md` §3.13.9).

**EXP_EN (GPIO36) es la barrera de los módulos de expansión** (`viabilidad-expansion.md` §10.6): con EXP_EN bajo, el limitador de cada módulo está apagado aunque su TCA9535 tuviera alguna salida alta. GPIO36 está en Z en el reset y el flasheo, sin pulsos altos (S tablas 2-1 y 2-2), y R78 lo fija a nivel bajo. En OTA y `esp_restart()` lo cubre el firmware (Anexo B).

### 10.2 *Pull-downs* que exige REL-04

Van en el bloque que corresponde. Aquí se fijan el valor y la condición.

| Red | Resistencia | Bloque | Cálculo |
|---|---|---|---|
| IN1…IN5 | R_PD = 100 kΩ 1 % (C25803) del GPIO a GND, en el lado del GPIO de R_IN (10 kΩ) | Salidas | Pin en Z: fuga del GPIO ≤ 50 nA (S tabla 5-4) × 100 kΩ = **5 mV** ≪ V_IN(L) 0,8 V (BTT tabla 10, p. 34). El BTT añade una corriente interna a GND de ≥ 1 µA. Con el GPIO alto: V_IN ≥ 2,64 − 25 µA × 10 kΩ = **2,39 V** ≥ V_IN(H) 2,0 V (margen 0,39 V; con VDD = 3,211 V: 2,32 V) |
| OUT_DEN | R_PD = 100 kΩ, una sola | Salidas | ídem; 2,39 V con 6 entradas DEN (§9.2) |
| LIM_EN | R5 = 10 kΩ (existente) | Alimentación | 0,1 V con los 10 µA de SHDN < 0,8 V (`alimentacion.md` §3.13.5) |
| EXP_EN | R78 = 100 kΩ 1 % (C25803) del GPIO a GND, en el lado del MCU de R76 (470 Ω) | Conectores | Pin en Z: 50 nA × 100 kΩ = 5 mV < 0,8 V. Con el GPIO alto y 4 módulos de ≥ 22 kΩ a GND: 2,43 V en el módulo ≥ 2,0 V (`viabilidad-expansion.md` §10.2) |

- Ninguna de estas redes va a un pin con *pull-up* interno ni con pulso alto (§9.1). Con el WPU de 45 kΩ de GPIO39 y 100 kΩ a GND quedarían 2,28 V > 2,0 V: por eso se excluye GPIO39.

## 11. Lista de piezas

Referencias definitivas, las de la hoja `hardware/v2/mcu.kicad_sch` (SPEC-0022); siguen a las de `alimentacion.md` sin chocar con ellas (allí las mayores son C22, R15, D4, J1, U4, JP1, TP5, L1, Q1 y F1). En este documento «D5» es el LED de estado; la decisión de la caja se escribe «decisión D5». Símbolos oficiales de KiCad 10; huellas oficiales salvo las tres `esp-riego:` de SPEC-0021. Tipo y stock: JLCPCB, 2026-11-06 (log 01 de SPEC-0021), y 2026-11-07 para C2286 y C15849.

| Ref. | Valor / función | Encapsulado | MPN principal | LCSC · tipo · stock | Alternativa (LCSC) | Símbolo / huella |
|---|---|---|---|---|---|---|
| U5 | Módulo ESP32-S3, 8 MB | SMD 18 × 25,5 | Espressif ESP32-S3-WROOM-1-N8 | C2913198 · Extended · 2 776 | ESP32-S3-WROOM-1-N16 (C2913199 · 2 297) | `RF_Module:ESP32-S3-WROOM-1` / `esp-riego:ESP32-S3-WROOM-1` (oficial con vías del EPAD de 0,3/0,6 y el *keepout*) |
| C24 | 22 µF 25 V X5R | 0805 | Samsung CL21A226MAQNNNE | C45783 · Basic · 3,44 M | — | `Device:C` / `Capacitor_SMD:C_0805_2012Metric` |
| C25 | 100 nF 50 V X7R | 0603 | Yageo CC0603KRX7R9BB104 | C14663 · Basic · 34,7 M (DEC-0007) | Samsung CL10B104KB8NNNC (C1591 · Extended) | `Device:C` / `C_0603_1608Metric` |
| R16 | EN, 10 kΩ 1 % | 0603 | UNI-ROYAL 0603WAF1002T5E | C25804 · Basic · 42,7 M | Yageo RC0603FR-0710KL (C98220) | `Device:R` / `R_0603_1608Metric` |
| C23 | EN, 1 µF 50 V X5R ±10 % | 0603 | Samsung CL10A105KB8NNNC | C15849 · Basic · 13,0 M (DEC-0007, §5.1) | Yageo CC0603KRX7R7BB105 (C106248 · Extended · 581 082) | `Device:C` / `C_0603_1608Metric` |
| SW1, SW2 | RESET y BOOT, pulsador SPST 5,1 × 5,1, 160 gf, 1,5 mm de alto | SMD-4P | XKB TS-1187A-B-A-B | C318884 · **Basic** · 969 468 | XKB TS-1187A-C-E-B (C318887 · Extended · 81 180; misma huella, pero **2,5 mm de alto y 260 gf**: 1 mm más alto, revisar con la caja) | `Switch:SW_Push` / `esp-riego:SW_Push_1P1T_XKB_TS-1187A` (oficial con 3D propio, SPEC-0021) |
| R17 | *Pull-up* de GPIO0, 10 kΩ | 0603 | 0603WAF1002T5E | C25804 · Basic | — | `R_0603` |
| J2 | USB-C 2.0, 16 pines | SMD | HRO TYPE-C-31-M-12 | C165948 · Extended · 324 114 | TYPE-C-31-M-12A (C5337088 · 2 393; confirmar la huella) | `Connector:USB_C_Receptacle_USB2.0_16P` / `esp-riego:USB_C_Receptacle_HRO_TYPE-C-31-M-12` (oficial con 3D de respaldo) |
| U6 | ESD del USB | SOT-23-6 | ST USBLC6-2SC6 | C7519 · Extended · 28 729 | UMW USBLC6-2SC6 (C2687116): **no equivalente demostrado** (V_RWM 5 V < 5,25 V; §4) | `Power_Protection:USBLC6-2SC6` / `Package_TO_SOT_SMD:SOT-23-6` |
| R18, R19 | CC, 5,1 kΩ 1 % | 0603 | 0603WAF5101T5E | C23186 · Basic · 20,4 M | — | `R_0603` |
| R20, R21 | Serie en D+/D−, 22 Ω 1 % | 0603 | 0603WAF220JT5E | C23345 · Basic · 6,05 M | — | `R_0603` |
| C26 | VBUS, 4,7 µF 16 V X5R | 0603 | Samsung CL10A475KO8NNNC | C19666 · Basic · 3,89 M | — | `C_0603` |
| J3 | UART, tira 1 × 4 a 2,54 mm (THT) | THT | Ckmtw B-2100S04P-A110 | C124378 · Extended · 105 049 | BOOMELE 2.54-1*40P cortada (C2337 · Extended) | `Connector_Generic:Conn_01x04` / `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` |
| R22 | Serie en TXD0, 470 Ω 1 % | 0603 | 0603WAF4700T5E | C23179 · Basic · 4,15 M | — | `R_0603` |
| D5 | LED de estado, rojo | 0603 | Hubei KENTO KT-0603R | C2286 · Basic · 6,63 M (línea de D4; DEC-0007, §7) | KT-0603YG verde-amarillo (C2289 · Extended · 39 870) | `Device:LED` / `LED_SMD:LED_0603_1608Metric` |
| R23 | LED, 1 kΩ 1 % | 0603 | 0603WAF1001T5E | C21190 · Basic · 27,5 M | — | `R_0603` |
| R24, R25 | *Pull-ups* del I²C de la placa, 4,7 kΩ 1 % | 0603 | 0603WAF4701T5E | C23162 · Basic · 16,1 M | — | `R_0603` |

- **Campos de la hoja:** `Value`, `Footprint`, `Datasheet`, `Description`, `MPN`, `LCSC Part#` y `Fabricante` según la «Tabla de campos por referencia» del log 01 de SPEC-0021 (columna `Datasheet` corregida en su log 03), con C23 y D5 cambiados por DEC-0007.
- **Referencias *extended* del bloque:** U5, J2, U6 y J3 (4; eran 6 antes de pasar C23 y D5 a Basic).
- **Fuera de esta hoja, pero fijadas aquí:**
  - R_PD de 100 kΩ (C25803) en IN1…5 y OUT_DEN: bloque de salidas (§10.2);
  - *pull-ups* del I²C de expansión (R71/R72 2,2 kΩ, C4190), ESD (U16, U17), *pull-up* de EXP_INT (R77), *pull-down* de EXP_EN (R78) y *pull-up* de BTN_INT (R79): bloque de conectores (`conectores.md`, SPEC-0031).
- **Cálculo de los *pull-ups* del I²C de la placa:**
  - R ≥ (3,3 − 0,4 V)/3 mA = 0,97 kΩ;
  - con C_bus ≤ 50 pF (pista hasta el borde del SHT4x), t_r = 0,8473 × 4,7 k × 50 pF = 0,20 µs ≤ 0,3 µs (I²C rápido, 400 kHz) ✔;
  - con el TCA9554 de los pulsadores (DEC-0013), C_bus ≈ 70 pF y t_r ≈ 0,28 µs: el bus se configura a 100 kHz (≤ 1 µs, margen 3,6×; `conectores.md` §3.3).
- **Expansión:** 2,2 kΩ (definitivos, `viabilidad-expansion.md` §10.4) admiten hasta C ≤ 1 µs/(0,8473 × 2,2 k) = 536 pF a 100 kHz, con I_OL = 1,5 mA ≤ 3 mA ✔.
- **Piezas nuevas:** ninguna pendiente. SPEC-0021 hizo las huellas `esp-riego:` de U5, SW1/SW2 y J2, el 3D del TS-1187A y las fichas TS-1187A-B-A-B, KT-0603YG y B-2100S04P-A110 (y actualizó ESP32-S3-WROOM-1 y TYPE-C-31-M-12). El KT-0603R (D4, D5 y D6–D10) tiene ficha propia en `hardware/componentes/KT-0603R.md` (V_F, I_F, P_d y polaridad; jr-conformidad, VAL-0022-01-01). **Polaridad:** la numeración del datasheet es la inversa de la de KiCad: ② del datasheet = cátodo («−», marca verde en la vista superior) = pad 1 de `LED_0603_1608Metric`; ① = ánodo = pad 2 (PDF de LCSC C2286, p. 2). No se aplica la regla de la «T» del KT-0603YG.
- **Coste orientativo** (primer tramo de JLCPCB del 2026-11-06/07, sin los cargos de montaje de piezas *extended*):
  - **5,62 $ por placa con 5 placas** (módulo 4,93 $);
  - **4,94 $ con 10 placas** (módulo 4,25 $).
  - C23 y D5 ahorran 0,004 $ por placa; el ahorro real es de 2 cargos de pieza *extended*.
  - El mínimo de compra de los pasivos lo ajusta jr-conformidad.

## 12. Restricciones de layout

| Red | Corriente | Ancho mín. | Separación | Ubicación / keepout | Notas |
|---|---|---|---|---|---|
| Antena de U5 | — | — | Zona libre en **todas las capas** (*keepout* de la huella oficial, 21 × 48 mm, o placa recortada). v3.0: área de regla «Antena U5» que se mueve con el módulo y llega hasta el borde, sin cobre en las dos capas (DEC-0024) | U5 en una esquina, con la antena sobresaliendo del borde **lateral** y el punto de alimentación hacia la esquina (HDG Fig. 24/26, pp. 30-31). Objetivo del autor (no es requisito de la HDG): ≥ 15 mm entre el área de la antena y el buck (SW, L1), los *high-side* y sus pistas, el USB, la UART y el SHT4x; el *floorplan* puede justificar menos | MCU-02. Cosido de GND junto a la antena, fuera de la zona. ≥ 15 mm libres en la caja (HDG p. 30; decisión D5). Si sobresale ≈ 6 mm, se revisa FAB-08 en el *floorplan* |
| +3V3 → U5 pin 2 | 0,45 A (pico 0,5 A) | 0,5 mm | 0,2 mm | C24 y C25 a ≤ 3 mm del pin 2, con la vía de GND junto a ellos | — |
| GND de U5 (pines 1, 40 y EPAD 41) | 0,45 A | Plano | — | EPAD con las 12 vías de 0,3/0,6 de `esp-riego:ESP32-S3-WROOM-1` al plano | Poca pasta en el EPAD (WROOM-1 p. 41). Las vías quedan abiertas por arriba y a 0,10 mm de la pasta: aceptar o pedir vías tapadas en fabricación (VAL-0021-01-03) |
| EN (U5-3, R16, C23, SW1) | µA | 0,25 mm | 0,2 mm | C23 y R16 junto al pin 3; pista de EN lo más corta posible (HDG p. 8) | Lejos de SW del buck y de la antena |
| GPIO0 (R17, SW2) | µA | 0,25 mm | 0,2 mm | R17 junto al módulo | Sin condensadores en GPIO0 |
| USB_D+ / USB_D− (J2 → U6 → R20/R21 → GPIO20/19) | mA | Par diferencial de 90 Ω ± 10 % si es viable en 2 capas; si no, 0,25–0,3 mm, en paralelo y con la misma longitud (± 1 mm) | 0,2 mm dentro del par; ≥ 0,5 mm a otras señales | U6 a ≤ 5 mm de J2; R20/R21 junto a U5; recorrido corto (≤ 40 mm), sin vías y con plano de GND continuo debajo (HDG §1.4.8, p. 30), salvo los puentes de B.Cu de ≤ 3 mm que lo cruzan (DEC-0028; `rutado-plan.md` §4: C1 analógicas, C2 VBUS y CC1, C3 IN4/IN5, de ≤ 3,5 mm por DEC-0031, C6 bajo el cuerpo de U6). U6 girado 180° y R20 (D+) al este de R21 (D−): el par llega a los pines 14 y 13 sin cruzarse (DEC-0029) | 12 Mb/s: la impedancia no es crítica con ese recorrido. Lejos de la antena |
| VBUS (J2 → U6-5 → C26 → U3 VIN2) | 0,75 A (0,5 A solo con la lógica; 0,75 A con la expansión) | 0,6 mm (`Power`); cuello de 0,25 × ≤ 3 mm de C15 a U3-6 (0,88 A ≥ 0,75 A) | 0,2 mm | C26 junto a J2; VBUS hasta el TPS2116 (hoja de alimentación). U6-5 llega al tronco por un puente de B.Cu de ≤ 3 mm bajo D+ (C2, DEC-0028) | Misma restricción y cálculo del cuello en `alimentacion.md` §8 |
| CC1, CC2 (R18, R19) | µA | 0,25 mm | 0,2 mm | Junto a J2 | — |
| SHIELD de J2 | ESD | Pestañas a GND con vías | — | J2 en el borde lateral, accesible desde fuera (FAB-07) | Lejos de la antena |
| UART (TXD0/RXD0 → J3) | mA | 0,25 mm | 0,2 mm | R22 junto al módulo; J3 lejos de la antena (HDG p. 28) | Rodeadas de GND con vías (HDG §1.4.6) |
| VIN_SENSE, LIM_IMON, IS1–IS5 | µA | 0,25 mm | 0,2 mm (≥ 0,6 mm en el lado de 24 V de los divisores) | Filtros del ADC en su origen (DEC-0031): R_IS/C_IS junto a cada R_SENSE (R45–R49), C20 junto a R15 y C5 junto a R4; la pista larga a U5-7, 6, 18, 17, 15, 4 y 5 (DEC-0029) sale filtrada, con baja impedancia | Lejos de SW, L1 y las salidas; sin cortes del plano debajo (FAB-04). Excepciones: puentes de ≤ 3 mm bajo el par USB (DEC-0028) y cruces D4 (DEC-0030). LIM_IMON va en B.Cu ≈ 9 mm a la salida de U1, bajo F VIN_PROT, que es continua y le sirve de referencia (DEC-0030, D5) |
| IN1–IN5, OUT_DEN, LIM_EN | µA | 0,25 mm | 0,2 mm | R_PD en el lado del GPIO; R_IN y R_DEN junto al *high-side* (BTT §6.4, p. 19) | Sin restricciones de impedancia |
| I2C_SDA/SCL (placa) | mA | 0,25 mm | 0,2 mm | R24/R25 junto al módulo; pista hasta el SHT4x por el puente entre las ranuras de AMB-02 y rama hasta U18, en el centro (`conectores.md` §5) | Pistas estrechas por el puente térmico (AMB-02); C_bus ≤ 70 pF |
| I2C_EXP_SDA/SCL, EXP_INT, EXP_EN | mA | 0,25 mm | 0,2 mm | Hasta J10, en el borde inferior (FAB-07); R73–R76 junto a la ESD (U16, U17), a ≤ 5 mm de J10 (`conectores.md` §5) | — |
| BTN_INT | µA | 0,25 mm | 0,2 mm | R79 junto a U18 o al módulo | — |
| LED_STATUS (R23, D5) | ≤ 1,8 mA | 0,25 mm | 0,2 mm | D5 visible desde la cara superior | Serigrafía «STATUS» junto a D5: es rojo como D4 y los LED de canal (§7) |
| GPIO45 y 46 | — | — | — | Sin pistas ni piezas | Pines de arranque sin conectar (§5.2). GPIO3 lleva IS3 (fila de las analógicas; DEC-0029) |

**Fila USB en `restricciones.csv` (SPEC-0041, VAL-0041-01-04).** Hay dos diferencias con esta tabla:

- En «Ancho mín.» va primero la cifra de 0,25–0,3 mm y después el par de 90 Ω, porque `restricciones.py` toma como ancho el primer número de la celda. Se mantiene la preferencia por el par, que queda escrita en la celda.
- El ≥ 0,5 mm a otras señales no se aplica frente a los pads de J2, U6 y U5, cuyo paso (0,5, 0,95 y 1,27 mm) no deja 0,5 mm. Es una excepción del autor de la regla del `.kicad_dru`, no de esta tabla. Tampoco entre pistas y vías que tocan el patio de J2, en el abanico de sus pads, donde rige 0,2 mm; y el puente de VBUS bajo el par puede medir ≤ 3,6 mm (DEC-0034).

## 13. Trazabilidad

| Requisito | Pieza o cálculo | Sección |
|---|---|---|
| MCU-01 | U5 ESP32-S3-WROOM-1-N8, −40…85 °C, sin PSRAM (WROOM-1 tabla 1-1, p. 3) | §2 |
| MCU-02 | Antena en el borde lateral, en una esquina, con su extremo a 2,5–3,0 mm del borde (DEC-0024; apartamiento de la HDG §1.4.7, §3); zona libre de la HDG Fig. 26 hasta el borde; objetivo de ≥ 15 mm del buck y de las salidas (no es requisito de la HDG) | §3, §12 |
| MCU-03 | J2 + U6 USBLC6-2SC6 + R18/R19 5,1 kΩ; GPIO19/20 | §4 |
| MCU-04 | SW1 + R16/C23 (10 kΩ / 1 µF C15849; EN ≤ 0,159·VDD con el raíl a 3,0 V); SW2 + R17 en GPIO0 | §5 |
| MCU-05 | Tabla de GPIO: 7 analógicas en ADC1, GPIO3 solo como entrada (IS3, DEC-0029); ninguna salida en los pines de arranque, en GPIO18/39/40/43/44 ni en GPIO19/20; GPIO35–36 en uso porque no hay PSRAM octal; GPIO39 solo como entrada (BTN_INT) | §9 |
| MCU-06 | J3 (3V3, TX, RX, GND) + R22 | §6 |
| MCU-07 | D5 (KT-0603R, rojo) + R23 en GPIO40; serigrafía «STATUS» | §7, §12 |
| ALI-07 | U4 AP2114H: 0,45 A / ≥ 1 A; margen de caída ≥ 0,66 V (0,145 V en el cambio de U3); T_J 109 °C; caída del pico de Wi-Fi ≤ 50 mV | §8.3; `alimentacion.md` §3.9 |
| REL-04 | Pines de control en Z o a nivel bajo en todas las fases; R_PD de 100 kΩ (≤ 5 mV), también en EXP_EN (R78); OTA y reinicios por firmware | §10 |
| REL-10 (pines) | IS1–IS5 en ADC1_CH9, CH8, CH2, CH3 y CH4 (GPIO10, 9, 3, 4 y 5; DEC-0029) con DEN común | §9.2 |
| AMB-01, EXP-02, EXP-03 (pines) | I²C de la placa (41/42, a 100 kHz); I²C de expansión (47/48), EXP_INT (35), EXP_EN (36); BTN_INT (39) | §9.2 |

## 14. Riesgos y puntos abiertos

1. **DEN común:** cerrado por DEC-0007 (§9.2). La variante B (§9.3) queda descartada.
2. **EXP-02: cerrado** (SPEC-0031). SPEC-0006 fijó el conector con los cuatro pines reservados (`viabilidad-expansion.md` §10): EXP_IO2 pasa a EXP_EN, salida con R78 de 100 kΩ a GND; los *pull-ups* (2,2 kΩ) y la ESD (U16, U17) son definitivos (`conectores.md` §2). Los pulsadores de EXP-03 toman GPIO39 (DEC-0013) y quedan libres GPIO10, 18 y 37.
3. **GPIO tras `esp_restart()` y OTA:** pueden conservar su nivel hasta que la aplicación los reconfigura. Se cubre en el firmware (Anexo B) y se prueba en §6 («Salidas… desactivados durante el reset y el flasheo»), haciendo también un OTA con un canal activo.
4. **Arranque con alimentación lenta o con cortes rápidos (§5.1):** sin supervisor. Prueba en el prototipo: cortar y reponer la fuente en < 50 ms, 20 veces; la placa tiene que arrancar siempre. Si falla, C23 = 2,2 µF o un supervisor de 2,9–3,0 V.
5. **Antena:** el lado del punto de alimentación y las cotas «Max 1/Max 2» se confirman con el modelo 3D y la Fig. 26. El módulo puede asomar ≈ 6 mm frente a FAB-08 (decisión D5, caja).
6. **Antena a 2,5–3,0 mm del borde (DEC-0024):** se aparta de la HDG §1.4.7 (p. 30), que pide el punto de alimentación lo más cerca posible del borde; se acepta para el montaje de JLCPCB sin rieles. La franja hasta el borde va sin cobre. Comprobar en el prototipo el RSSI y el alcance del Wi-Fi frente a un ESP32-S3-DevKitC (o a la v1) en el mismo sitio.
7. **Solo USB:** el 5 V de la expansión (0,30 A) supera lo que da un puerto USB 2.0 (§4).
8. Cerrado: SPEC-0018 pasó C10 a C28323 (Basic). C23 (EN) pasa a C15849 (Basic, 13,0 M en JLCPCB el 2026-11-07; DEC-0007, §5.1).

## Anexo A. Datos para las fichas nuevas (`hardware/componentes/`, fuera de la zona de ing-esquematicos)

**Hecho en SPEC-0021** (fichas creadas o actualizadas por jr-conformidad; VAL-0021-01). La tabla queda como registro, con las huellas y el 3D finales.

| Ficha | MPN · fabricante | LCSC | Datasheet | Pinout | Símbolo / huella / 3D |
|---|---|---|---|---|---|
| TS-1187A-B-A-B | TS-1187A-B-A-B · XKB Connection | C318884 (alt. C318887) | PDF de LCSC (C318884) | 4 pines: 1-2 y 3-4 unidos de dos en dos; SPST, 12 V, 50 mA, 160 gf, altura 1,5 mm | `Switch:SW_Push` / `esp-riego:SW_Push_1P1T_XKB_TS-1187A` / 3D propio (`../libraries/3d/`, SPEC-0021). Alternativa C318887: 2,5 mm de alto y 260 gf |
| KT-0603YG | KT-0603YG · Hubei KENTO | C2289 (alt. C2287) | PDF de LCSC (C2289) | Cátodo en el lado de la barra ancha de la «T» (pad 1); V_F 2,0–2,2 V | `Device:LED` / `LED_0603_1608Metric` / oficial. Desde SPEC-0022 es la **alternativa** de D5 (la principal es KT-0603R, ficha en `hardware/componentes/KT-0603R.md`) |
| B-2100S04P-A110 | B-2100S04P-A110 · Ckmtw | C124378 (alt. C2337) | PDF de LCSC (C124378) | 4 pines a 2,54 mm | `Conn_01x04` / `PinHeader_1x04_P2.54mm_Vertical` / oficial |
| ESP32-S3-WROOM-1 (actualizada) | Variante **N8** fija (C2913198); stock 2 776 a 2026-11-06 | — | WROOM-1 v1.8 | — | Antena según §3; GPIO35–36 en uso (no admite R8/R16V); huella `esp-riego:ESP32-S3-WROOM-1` |

## Anexo B. Notas para el firmware (FW-01…FW-04)

- Pines: tabla de §9.2. Cuando la hoja exista, el YAML se deriva del esquema (FW-02).
- **REL-04:**
  - IN1–5, OUT_DEN, LIM_EN y EXP_EN (GPIO36) como `output` con `restore_mode: ALWAYS_OFF`;
  - `on_boot` con prioridad alta que los fije a bajo;
  - `ota: on_begin` y `on_shutdown`: apagar IN1–5, OUT_DEN y LIM_EN; escribir 0 en las salidas del TCA9535 de cada módulo y después bajar EXP_EN;
  - al arrancar, escribir 0 en los expansores de los módulos antes de subir EXP_EN: con EXP_EN alto tras un reset de CPU, el TCA9535 conservaría sus salidas y el limitador del módulo seguiría habilitado (`viabilidad-expansion.md` §10.6).
- **ADC:**
  - VIN_SENSE (GPIO7) y LIM_IMON (GPIO6) a 6 dB (`alimentacion.md` Anexo B);
  - IS1–IS5 (GPIO10, 9, 3, 4 y 5; DEC-0029) a 6 dB, media de ≥ 16 muestras: I_L = V_ADC / 820 Ω × 1500 (k_ILIS; 1600 por debajo de 0,1 A). Leer con OUT_DEN alto (≥ 1 ms). Umbrales y secuencias en `salidas.md` §12;
  - todos en ADC1, válidos con el Wi-Fi activo;
  - IS3 en GPIO3, pin de *strapping*: ESPHome avisa al compilar; se pone `ignore_strapping_warning: true` en su `pin:` y el firmware no quema `EFUSE_STRAP_JTAG_SEL` (§5.2).
- **I²C:** `i2c` con dos buses: `bus_placa` (SDA 41, SCL 42, **100 kHz**) para el SHT40 (0x44) y el TCA9554 de los pulsadores (0x20), y `bus_exp` (SDA 47, SCL 48, 100 kHz). Calentador del SHT4x apagado.
- **Pulsadores (EXP-03, DEC-0013):** componente `pca9554` en `bus_placa` con `address: 0x20` e `interrupt_pin: GPIO39` (BTN_INT); un `binary_sensor` por pulsador (P0–P4 = salidas 1–5, `inverted: true`, antirrebote) que conmuta el *switch* de su canal, con el tiempo máximo de FW-04 (`conectores.md` §3.4).
- **EXP_INT** (GPIO35): `binary_sensor` activo bajo o interrupción del expansor del módulo; ignorarlo el primer segundo (filtro de FAULT de U14/U15, `viabilidad-expansion.md` §10.3).
- `status_led` en GPIO40 (LED rojo, activo alto).
- Con VIN_SENSE < 5 V, la placa está alimentada solo por USB: avisar y no accionar salidas (ALI-08).

## Anexo C. Etiquetas jerárquicas de la hoja MCU (para SPEC-0022)

| Etiqueta | Dirección (vista desde la hoja MCU) | Hoja de destino |
|---|---|---|
| VBUS | Salida | Alimentación (U3 VIN2) |
| VIN_SENSE, LIM_IMON, LIM_FLT | Entrada | Alimentación |
| LIM_EN | Salida | Alimentación |
| IN1…IN5, OUT_DEN | Salida | Salidas |
| IS1…IS5 | Entrada | Salidas |
| I2C_SDA, I2C_SCL | Bidireccional | Sensores y Conectores (U18) |
| I2C_EXP_SDA, I2C_EXP_SCL | Bidireccional | Conectores |
| EXP_INT, BTN_INT | Entrada | Conectores |
| EXP_EN | Salida | Conectores |
| +3V3, GND | Símbolos de alimentación | Global |

Implementación (SPEC-0022, cambiada en SPEC-0031):
- En la hoja: una etiqueta jerárquica por red en el pin del módulo (VBUS en U6-5). Formas: `input` para VIN_SENSE, LIM_IMON, LIM_FLT, IS1–IS5, EXP_INT y BTN_INT; `output` para VBUS, LIM_EN, IN1–IN5, OUT_DEN y EXP_EN; `bidirectional` para I2C_SDA/SCL e I2C_EXP_SDA/SCL. GPIO37 queda sin conectar.
- En la raíz: la hoja MCU tiene 23 pines (25 hasta la v2.0, con IN6 e IS6), todos unidos por etiquetas locales con los de Alimentacion, Salidas, Sensores y Conectores; ya no queda ninguna no conexión provisional.
