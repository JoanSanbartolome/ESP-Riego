---
id: DEC-0034
titulo: Abanico de J2, VBUS bajo el par, puentes de FB/EN del buck e intercambio de R2 y C4
fecha: 2026-12-07
estado: sustituida
modificada_por: [DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04, MCU-02, ALI-13]
---

# DEC-0034 · Abanico de J2, VBUS bajo el par, puentes de FB/EN del buck e intercambio de R2 y C4

## Contexto

En el paso 3 de SPEC-0047 (parte `03-ing-diseno.md`) quedan tres problemas sin resolver:

- **J2.** La regla «USB: 0,5 mm» del `.kicad_dru` exime solo a los pads. CC1 sale de A5 a 0,25 mm de la salida de D− en B7, porque el conector tiene un paso de 0,5 mm. Además, el puente de VBUS bajo el par, fuera de U6, mide al menos 3,35 mm, y DEC-0028 pide ≤ 3.
- **Buck.** EN_BUCK (U2-3) y U2_FB (U2-5) cruzan +5V_BUCK (y 119–120,6) para llegar a R7–R10 y C13. El §4 del plan no recogía este cruce.
- **U1.** U1_ILIM (pin 9 → C4, al este) y U1_DVDT (pin 10 → R2, al oeste) se cruzan.

## Decisión

El usuario elige, el 2026-12-07:

- **Abanico de J2.**
  - La excepción de la regla USB del `.kicad_dru` se amplía a las pistas que están dentro del patio de J2.
  - El puente de VBUS bajo el par USB puede medir ≤ 3,6 mm, igual que IN2–IN5 (DEC-0032).
- **Buck.**
  - EN_BUCK y U2_FB cruzan +5V_BUCK con un puente de B.Cu de ≈ 2 mm cada una, en el borde de la caja del buck (x ≈ 154 y 158,5).
  - Los puentes quedan fuera del lazo caliente (C8–U2–PGND) y del nodo SW/L1.
  - Llevan vías de GND junto a ellos.
- **U1.** R2 y C4 se intercambian (unos 3,6 mm), sin cambiar valores. No hace falta puente.

## Consecuencias

- Modifica DEC-0028, porque el puente de VBUS pasa a ≤ 3,6 mm.
- Modifica DEC-0022, con dos puentes en el borde de la caja del buck.
- Sale de DEC-0026, porque el movimiento es de más de 3 mm.
- El cambio del `.kicad_dru` se anota en `restricciones.csv` (fila del par USB) y en `mcu.md` §12.
- El §4 del plan recoge los tres cruces.
- La fila FAB-04 de VIGENTES cambia en consecuencia.
