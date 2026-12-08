---
id: DEC-0038
titulo: Placa de 4 capas con plano de GND interno, y par USB a 90 Ω
fecha: 2026-12-08
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0047, SPEC-0048]
requisitos: [FAB-01, FAB-02, FAB-04, MCU-03]
---

# DEC-0038 · Placa de 4 capas con plano de GND interno, y par USB a 90 Ω

## Contexto

**Rutado en 2 capas.** El diagnóstico del paso 1 de SPEC-0048 (`docs/diseno/rutado-diagnostico.md`) encuentra 9 pasillos con saldo negativo y 11 cuellos de botella. Casi todos son cruces de las analógicas, del par USB o de los rellenos de SPEC-0046, que en 2 capas solo se pasan con puentes de B.Cu que cortan el plano de GND. Así salió la cadena de límites por puente de FAB-04: ≤ 3; 3,5; 3,6; 3,7 mm, y ahora 4,2. Con Freerouting:

- B.Cu reservada al GND: 69 de las 174 conexiones quedan sin rutar;
- B.Cu libre: quedan 14, con 1134 mm de B.Cu nuevo, lo que rompe FAB-04.

En SPEC-0047 se rutaron 23 conexiones en 5 arranques.

**Par USB.** El usuario lo revisa y lo ve mal hecho. El coordinador lo mide el 2026-12-08:

- **acoplamiento:** de 37 mm de D+, solo 15,4 van a 0,2 mm de D−;
- **igualación:** se hace con un desvío en S de D− a mitad del recorrido. Cumple en una orientación del USB-C (Δ ≈ 0,02 mm) y no en la otra (Δ ≈ 2,2 mm frente a ± 1 mm), porque la unión A6–B6 de D+ mide ≈ 3 mm y la B7–A7 de D− ≈ 1,3 mm;
- **plano:** un hueco de GND en B.Cu de ≈ 3,5 × 3,2 mm, que forman 4 puentes;
- **piezas:** R20 y R21, desalineadas con U5-13/14;
- **impedancia:** ≈ 150 Ω, frente a los 90 Ω ± 10 % de Espressif.

En 2 capas, los 90 Ω pedían GND coplanar junto al par, en pasillos que ya van justos.

**Fuentes:**

- Espressif ESP32-S3 HDG, «PCB Layout Design», USB: 90 Ω ± 10 %, plano continuo y GND alrededor;
- TI SPRAAR7 §2.3: igualar donde nace la diferencia;
- TI HD3SS460: talón de D+/D− ≤ 3,5 mm;
- JLCPCB, *Capabilities* y *Impedance Calculator*: pila JLC04161H-7628, cobre interior de 0,5 oz y montaje Economic en 2, 4 y 6 capas.

## Opciones consideradas

- Seguir en 2 capas: resolver cada cuello con su DEC (D4, banda de 0,75, rellenos, recolocar) y el USB como guía coplanar.
- **Pasar a 4 capas (elegida).**

## Decisión

El usuario decide, el 2026-12-08:

1. **Capas.** La placa pasa a 4 capas con la pila estándar de JLCPCB (JLC04161H-7628, 1,6 mm): cobre exterior de 1 oz e interior de 0,5 oz. Se mantienen el tamaño de 100 × 100 mm y el montaje Economic a una cara.
2. **L2 (In1.Cu)** es un plano de GND continuo, sin pistas ni cortes, salvo la zona libre de la antena (MCU-02). Es la referencia de F.Cu, a ≈ 0,21 mm.
3. **L3 (In2.Cu) y B.Cu:** su uso lo fija el plan de 4 capas (SPEC-0048, paso 3), que aprueba el usuario. Las capas interiores, de 0,5 oz, no llevan las redes `Power_In` ni `Salidas`.
4. **Par USB:**
   - va en F.Cu sobre L2, a 90 Ω ± 10 % diferenciales, con el ancho y la separación de la calculadora de JLCPCB para esa pila (y un segundo método con su fuente), constantes en todo el recorrido;
   - D+ y D− van juntos todo el recorrido y se separan solo para entrar en los pads de J2, U6, R20/R21 y U5;
   - las uniones A6–B6 y A7–B7 son cortas e iguales, con un talón ≤ 3,5 mm cada una, y la igualación de ± 1 mm se cumple en las dos orientaciones del conector;
   - se iguala solo donde nace la diferencia, con una serpentina pequeña (guía §3b), nunca con un desvío a mitad;
   - sin vías y sin cortes de L2 debajo;
   - ≥ 0,5 mm a las demás redes.

## Consecuencias

- **docs/02, FAB-01:** 4 capas (v0.12).
- **Reglas de 2 capas en VIGENTES:**
  - la fila de reglas de JLCPCB de DEC-0016 pasa a 4 capas;
  - la fila de FAB-04 (puentes de B.Cu, D4, banda de 0,75 y B.Cu de más de 10 mm; DEC-0022, DEC-0027, DEC-0028, DEC-0030, DEC-0031 y DEC-0034–DEC-0036) solo vale hasta que el usuario apruebe el plan de 4 capas, que la sustituye con su DEC. No se aplica a trabajo nuevo.
- **SPEC-0048:**
  - el paso 2 hace la muestra (par USB e IS1) sobre una copia pasada a 4 capas;
  - el paso 3 pasa a ser el plan de 4 capas: uso de cada capa, reglas que sustituyen a las de 2 capas, `restricciones.csv` y `.kicad_dru` propuestos, cambios en las herramientas, coste y arranques para terminar el rutado;
  - quedan sin objeto las alternativas en 2 capas y el coste de 4 capas «solo como referencia».
- **SPEC-0047:** al reanudarse, aplica a `hardware/v2` la pila, el plan y el par rehecho.
- **Se conservan:** la colocación (SPEC-0044 y SPEC-0045) y la potencia de SPEC-0046 en las capas exteriores. El rutado de señales de SPEC-0047 se rehace donde lo pida el plan. Ya se iba a rehacer en gran parte por DEC-0037.
- **Coste:**
  - JLCPCB anuncia «desde 2 $» para placas de 1 a 4 capas de 100 × 100 mm y 5 uds, sin precio separado. Se estima ≤ 1,2 $/placa más con 5 uds, frente a 42,34 $;
  - el presupuesto real (5 y 50 uds) y si el control de impedancia tiene cargo van a PENDIENTE del paso 3 y a `estudio-coste.md`.
- **Térmico:** el plano interior reparte el calor, así que las cifras de R_θJA en 2 capas de `alimentacion.md` y `salidas.md` quedan del lado seguro.

Tras SPEC-0048, paso 2 (2026-12-08), el usuario aprueba la muestra (`docs/diseno/rutado-estilo.png`, `rutado-diagnostico.md` §7) y decide:

- **Punto 4, uniones de J2.** «Cortas e iguales» se sustituye por: talón de cada unión ≤ 3,5 mm e igualación de ± 1 mm en las dos orientaciones del conector. Con el orden B7-A6-A7-B6 de J2 no caben uniones iguales: D+ mide 3,0 mm y el camino A7–B7 de D−, 5,78.
- **Forma en J2.** La vuelta de D+ por detrás de A6–B6 queda exenta de F3, con 2 chaflanes de 0,354 mm. Una vuelta de 180° entre carriles a 1,0 mm no admite chaflanes de 0,5.
- **Isla del SHT40.** L2 también se corta bajo la isla, como F.Cu y B.Cu, para no llevarle calor (AMB-02).
- **Geometría del par:** 0,30 / 0,20 mm (91,1 y 89,9 Ω por dos métodos, §7.3). Falta comprobarla en la calculadora de JLCPCB, que no tiene API; la comprueba el usuario y se acepta si da un ancho de 0,28–0,32 mm.
