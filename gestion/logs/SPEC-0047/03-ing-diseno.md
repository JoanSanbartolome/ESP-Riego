---
spec: SPEC-0047
agente: ing-diseno
n: 03
fecha: 2026-12-07
estado: parcial
---

# SPEC-0047 · 03 · ing-diseno

## Hecho

- **`rutado.py angulos`** (y su fila en el README): esquinas de ≤ 90° entre dos tramos consecutivos (misma red y capa); uniones de 3 o más tramos aparte. `--help`: 25 líneas. Recuento de partida: 21 (las de DEC-0033).
- **`docs/diseno/rutado/paso3.json`**, aplicado a `hardware/v2`:
  - analógicas IS1–IS5, VIN_SENSE y LIM_IMON, con sus ramales a R51–R55/C39–C43, C20 y C5 (§3 del plan); la banda norte pasa entre los pads de R32–R34 (y 94,4, 96,4 y 98,4) y entre los SW (y 96,2, 96,65 y 97,1);
  - par USB de J2 a U5: D− unida delante, D+ con lazo bajo J2 y trombón en D− (x 118,25; D− 36,93 mm, D+ 36,97 mm);
  - en U5: GND de los pines 1 y 40, de U6-2 y de J2; +3V3 de 0,5 mm del pin 2 a C24, C25 y R16.1; EN del pin 3 a C23 y R16; vías de GND de filtros, C20, R15.2 y C23.
- **Pistas de B.Cu:** C1, 4 × 0,25 × 2,775 mm (VIN_SENSE, LIM_IMON, IS5 e IS4; DEC-0028); C11, LIM_IMON de 9,0 mm bajo VIN_PROT (DEC-0030).

## Decisiones y desviaciones

- **Vías de GND de R54/C42 y R55/C43:** al norte de C42.2 y C43.2 (y 128,35); en la bahía quedaban a 0,07 mm de R48.2 y R49.2.
- **GND de C25:** vía en (112,45; 103,1). Para eso EN baja por x 113,3, a 0,5 mm de IS4.

## Verificación

- **`verificar.py hardware/v2`:** ERC 0, DRC 0 (199 sin conectar), paridad 0 y [auto] 25/25. `restricciones.py`: 0 fallos. `rutado.py cobre`: llegan las 9 (U7 338, U10 339, U4 451).
- **`angulos`:** 21, todas de SPEC-0046 (paso 5); el rutado nuevo, 0.
- **`margen --excluir-vias 1.4`:** 0,744 en la franja (como el plan) y LIM_IMON 0,77; ramales de IS1 e IS2 sobre BUS_24V (DEC-0032); 0,43 dentro de los pads de R45.2 y R47.2.

## Pendiente

- **Coordinador o usuario, J2 (C2 del plan):** sin rutar CC1, CC2, VBUS ni el tronco +3V3 (C5 y C6). Lo impide la regla «USB: 0,5 mm»:
  - CC1 sale de A5 a 0,25 mm de la salida de D− en B7 (paso de 0,5); la excepción del `.kicad_dru` solo cubre pads;
  - el puente de VBUS bajo el par, fuera de U6, mide 3,35 mm como mínimo (DEC-0028 pide ≤ 3).
  - Opciones: (a) ampliar la excepción a las pistas de CC1 dentro de los pads de J2; (b) VBUS en cruz de B.Cu bajo el cuerpo de U6 (≈ 3,9 mm; DEC-0028), que choca con CC2 (y 123,75) y con C6, así que habría que replanificar C2 y C6; (c) CC1 por B.Cu ≈ 9 mm hasta R18 (contra FAB-04).
- **Usuario, cruce que falta en el §4 del plan:** EN_BUCK (U2-3) y U2_FB (U2-5) cruzan +5V_BUCK (y 119–120,6) para llegar a R7–R10/C13. Propuesta: puentes de B.Cu de ≈ 2 mm en x ≈ 154 y ≈ 158,5, en el borde de la caja del buck.
- **Usuario, U1_ILIM y U1_DVDT se cruzan:** pin 9 → C4 (este) y pin 10 → R2 (oeste). Propuesta: intercambiar R2 y C4 (3,6 mm, sin cambiar valores; fuera de DEC-0026) o un puente de B.Cu de ≈ 1 mm.
- **Siguiente arranque del paso 3:** U3_PR1, U1_IMON, LIM_EN, LIM_FLT, BOOT, EN hasta SW1 (autopista) y las ramas de +5V y +5V_BUCK.
- **Coordinador:** prueba de `angulos` para `test_kicad.py` (clase `Rutado`), probada a mano. Fragmento en `C:\Users\josan\AppData\Local\Temp\claude\s\757471729499\scratchpad\s47_test_angulos.py`.
