---
spec: SPEC-0046
agente: ing-diseno
n: 04
fecha: 2026-12-03
estado: completado
---

# SPEC-0046 · 04 · ing-diseno

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: BOOT rutado (U2-7 → C9-1, 0,25 mm, fila 11) y C9-2 en el polígono SW (U2-8 → C9-2 → L1-1, fila 10). La rama de VIN_PROT a C2 pasa a x 171,3 (0,6 mm a L1-2). `docs/diseno/rutado-potencia.png` rehecha.

## Decisiones y desviaciones

- Huellas que cambian frente a `main`: C9, L1, C12. C9 de (157,8; 106,2) g0 a (160,8; 109,7) g90, entre los pines 7–8 de U2 y L1 (ec78a64).
- L1 +1,2 mm en x: 1,0 aprobado (ec78a64) + 0,2 por DEC-0026, porque con +1,0 el patio de C9 pisaba el de U2 (0,12 mm).
- C12 −1,0 mm en x (DEC-0026): con L1 +1,2 la obligatoria W08 (lazo SW–L1–C12–PGND) daba 35,3 > 35. Referencias de C9 (g90, encima: T06 y T12 justos), C12 y L1.

## Verificación

- `verificar.py`: ERC 0, DRC 0 (255 sin conectar, fuera del alcance), paridad 0. `restricciones.py`: 0 fallos. `rutado.py cobre`: 9/9.
- `evaluar`: sin solapes ni fallos de serigrafía; queda Q13 U1 326/330, la de antes. Q13 estima el cobre libre solo en F.Cu, con el anillo √A/2 menos patios, y C3 (junto a IN_SYS) ocupa parte del anillo. El cobre medido en F + B es 441/330. Corregirla obliga a alejar C3, R2–R5 o C4 de sus pines.
- `disparo.py hardware/v2`: PCB de partida limpia, 73 casos, 0 fallan.
