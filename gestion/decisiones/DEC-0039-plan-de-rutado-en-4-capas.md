---
id: DEC-0039
titulo: Plan de rutado en 4 capas: L3 de señal, B.Cu sin pistas y reglas que sustituyen a los puentes de 2 capas
fecha: 2026-12-09
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0047, SPEC-0048]
requisitos: [FAB-01, FAB-04, MCU-03, MCU-05]
---

# DEC-0039 · Plan de rutado en 4 capas: L3 de señal, B.Cu sin pistas y reglas que sustituyen a los puentes de 2 capas

## Contexto

DEC-0038 pasa la placa a 4 capas con L2 de GND continuo y deja el uso de L3 y B.Cu al plan del paso 3 de SPEC-0048. El plan está en `docs/diseno/rutado-diagnostico.md` §8 (v0.3) y en `docs/diseno/rutado-plan4.png`. Hasta ahora regía la fila FAB-04 de 2 capas de VIGENTES: B.Cu como GND con puentes de ≤ 3–3,7 mm para cada cruce (DEC-0022, DEC-0027, DEC-0028, DEC-0030–DEC-0032, DEC-0034–DEC-0036).

Medido en la copia de 4 capas: los 17 cortes del diagnóstico, pasados a L3, no dan ningún saldo negativo; Freerouting, con F.Cu y L3 rutables y B.Cu intacto, deja 6 de 185 conexiones sin rutar, 5 de ellas en la isla del SHT40 (en 2 capas: 69, o 14 rompiendo FAB-04).

## Opciones consideradas

- **L3 de señal y B.Cu sin pistas (elegida).** B.Cu tiene 2 450 mm² de islas de disipación medidas (BUS_24V, +3V3 de U4, VIN_F; DEC-0025, DEC-0027); L3 está libre y queda entre L2 y el GND de B.Cu (*stripline*). Inconveniente: L3 tiene 0,5 oz, y VBUS y +5V necesitan más ancho (§8.1).
- **B.Cu de señal y L3 de GND.** 1 oz en las pistas, pero vuelve a los cuellos de 2 capas alrededor de las islas de B.Cu, o quita cobre de disipación.

## Decisión

El usuario aprueba el 2026-12-09 el plan del §8 entero:

1. **Capas** (§8.1, §8.2): F.Cu, piezas, potencia de SPEC-0046, analógicas, par USB y señal local, sin relleno general de GND; L2, GND; L3, cruces y recorridos largos con relleno de GND, sin `Power_In`, `Salidas`, +5V_BUCK, U2_SW, U2_BOOT ni el par; B.Cu, GND y las islas de SPEC-0046, sin pistas de señal. Anchos en L3: 0,25 mm; +5V y +5V_EXP 0,6; VBUS 1,2.
2. **Reglas** (§8.3): sustituyen a la fila FAB-04 de 2 capas. Los cruces pasan por L3 sin límite de longitud; las vías de otras redes, a ≥ 0,95 mm de borde a borde de una analógica (1,35 si son `Power_In`).
3. **Clases y `.kicad_dru`** (§8.4): clases `USB` y `Analogica` y las reglas «4 capas», cada una con su caso de disparo.
4. **Movimientos** (§8.6): R20 a (127,130; 103,720), R21 a (125,105; 103,700), C39 a (151,600; 87,950) y R33 a (134,050; 93,250) a 0°, con su referencia recolocada para no pisar la de R26.

## Consecuencias

- VIGENTES: la fila FAB-04 de 2 capas se sustituye por tres filas de este DEC. DEC-0022, DEC-0028, DEC-0030, DEC-0032, DEC-0034, DEC-0035 y DEC-0036 pasan a `sustituida`; DEC-0027 (la isla VIN_F sigue) y DEC-0031 (los filtros en su origen siguen), a `modificada`.
- SPEC-0047 se pone al día según §8.12 (5 arranques; el primero aplica la pila, las reglas, las herramientas del §8.10 y los movimientos, y quita lo rutado en `paso3*.json`).
- Checklist `layout.md` (l. 40, 43 y 47) y pruebas de `herramientas/pruebas/` que dan por hecho 2 capas: las pone al día el coordinador.
- Pendiente del usuario: presupuesto de JLCPCB (§8.11) y la calculadora de impedancia de JLCPCB (DEC-0038).

## Tras VAL-0048-01 (2026-12-09)

La validación señala que FAB-04 decía «plano de GND continuo en ambas caras», en contra de este plan (M02). El usuario aprueba la redacción nueva, en `docs/02` v0.13: «Plano de GND continuo en la capa 2, sin pistas ni cortes salvo la zona libre de la antena y la isla del SHT40, y GND en B.Cu bajo las señales de la capa 3, salvo las islas de disipación; sin cortes bajo el buck ni bajo las señales analógicas; cosido de vías.»

## Tras SPEC-0047, paso 3 (2026-12-09)

Con R33 en (134,050; 93,250), `colocacion.py evaluar` da tres obligatorias nuevas. El usuario las acepta como excepciones, anotadas en `colocacion-reglas.csv`:

- N01: R33 a 0,20–0,25 mm de R26, SW3 y R32, frente a 1 mm entre bloques; en 4 capas, las redes que pasarían entre ellas cruzan por L3.
- T12: la referencia de R26 no tiene sitio sin ambigüedad junto a R33 y R38; se resuelve en la serigrafía final.
- Q13 de U7: 328/330 en `evaluar` y 338/330 medido con `rutado.py cobre`; manda el cobre medido, como en U1.

## Tras SPEC-0047, paso 4 (2026-12-09)

Las vías térmicas del pad expuesto de U1 (9 de GND) y las del borde del drenador de Q1 (5 de VIN_F, en x 191,7) dan F6 en `rutado.py estilo`, porque están en el pad o a menos de 0,2 mm de él. Son vías de disipación a propósito. El usuario elige una excepción de estilo frente a meterlas en la huella; se anotan en `docs/diseno/rutado/excepciones-estilo.json`.
