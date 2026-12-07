---
spec: SPEC-0047
agente: ing-diseno
n: 05
fecha: 2026-12-07
estado: parcial
---

# SPEC-0047 · 05 · ing-diseno

## Hecho

- **`rutado/paso3d.json`** (sobre `main`; aplicado a `hardware/v2`), sin piezas movidas:
  - EN_BUCK a R9.2: puente B.Cu 0,25 × 2,7 mm bajo VIN_PROT (C15b, DEC-0035).
  - VBUS: cuello 0,25 × 2,0 mm de U3-6 al este; 0,6 mm alrededor de C15 por el norte; pasillo x 138,3 con los puentes de DEC-0035 (C14): 0,6 × 1,8 bajo la rama y 110,3 (sobre GND) y 0,6 × 1,7 bajo la rama de C16 (sobre «B +3V3 U4»). Sigue por y 118,2 y C5 (0,6 × 2,9) hasta (124,5; 118,2).
  - +5V rehecho (mismo ancho): C17 cuelga de C16 (x 139,525) y C18 de C17 (y 121,6); se quitan el tramo bajo de x 137,3 y la rama x 131,2. Vía de GND de C14/U3-1 a (140,4; 111,75); vía nueva de C15.2.
  - U1_IMON: U1-13 → este (x 193,1) → y 126,85 → R3.1 y R4.1 (≈ 25 mm, F.Cu). Vía de GND de C5.2 a (180,675; 124,85).
  - LIM_EN: U1-12 → R5.1. BOOT: U5-27 → R17.2 y SW2. Pares de pads de SW1 (EN) y SW2.
- **`rutado-plan.md` §4:** C14 y C15b hechos; C5 (VBUS) con la nota de la banda.

## Decisiones y desviaciones

- El puente de VBUS bajo y 110,3 queda sobre GND, no sobre «B +3V3 U4». U4 448/440 (antes 451).
- U1_IMON rodea U1 por el este: pin 13 queda en la cara este, encerrado por LIM_FLT y LIM_EN, y R3 está al suroeste. IMON es salida de corriente.

## Verificación

- **`verificar.py hardware/v2`:** ERC 0, DRC 0 errores, 1 aviso (`via_dangling`, vía oeste de C5, a la espera de la decisión), 175 sin conectar (antes 185), paridad 0.
- **`restricciones.py`:** 0 fallos. **`cobre`:** llegan las 9. **`angulos`:** 17, todas de SPEC-0046 (2 menos); ninguna nueva.
- **`margen`:** igual que en `main`, salvo C5: IS4, IS5, VIN_SENSE y LIM_IMON pierden ≈ 2,8 mm por debajo de 0,75 (ranura de 1 mm de D4).

## Pendiente

- **Usuario: VBUS (y 126,4 del plan) corta la banda D-SO** (U6 → (113,4; 124,2–129,5) → expansión). Esa banda va de U5 a J10 y separa J2/C26 de la columna, así que VBUS tiene que cruzarla, y el plan no lo prevé. Opciones:
  1. puente de VBUS de B.Cu de 0,6 × ≈ 4,5 mm bajo las 7 pistas de D-SO, al sur de R18/R19;
  2. C6 más largo: las 7 redes en B.Cu bajo U6 hasta y ≈ 127 (≈ 7,7 mm en vez de 4,1).

  De esto dependen CC1, CC2, VBUS en J2, el +3V3 de C5 a TP3, el +5V de C18 a la expansión (C5, y 121,6) y la autopista con EN.
- **Usuario: C5 no cumple D4 entera.** Con ≤ 3 mm, las vías quedan a 0,4 del borde de IS4 y de VIN_SENSE, dentro de la banda de 0,75. Fuera de ella, el puente mide ≈ 3,7 mm.
- **Usuario: LIM_EN y LIM_FLT no tienen camino al norte.** x 170,5 está cerrado por L1 y C1 (0,97 mm libres; hacen falta 1,05), y por B.Cu pasarían bajo IS3. Propuesta: salida B.Cu de ≈ 13 mm bajo VIN_PROT hasta (180; 112), subida por F.Cu bajo U18 y dos puentes más en C13 (banda IS3, x ≈ 180).
