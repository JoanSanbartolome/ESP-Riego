---
spec: SPEC-0047
agente: ing-diseno
n: 04
fecha: 2026-12-07
estado: parcial
---

# SPEC-0047 · 04 · ing-diseno

## Hecho

- **`rutado/paso3c.json`** (sobre `paso3.json` y `paso3b.json`): U2_FB completa; EN_BUCK de U2-3 a C13.1 y R10.1; U3_PR1; +5V_BUCK a R7.1 y R11.1; GND de R8.2, R10.2, C13.2 y R12.2 con su vía. Sin piezas movidas.
- **Rehecho de SPEC-0046** (mismos anchos):
  - U2_VCC entra en C10.1 por el este;
  - la vía de GND de (156,5; 118,8) pasa a (156,0; 118,35);
  - VIN_PROT a C7.1 (0,6 mm) baja en diagonal a y 115,5 para dejar pasar EN_BUCK bajo U2-4, y quita una de las 21 esquinas.
- **B.Cu nuevo:** EN_BUCK 0,25 × 1,7 mm (x 154,1) y U2_FB 0,25 × 1,7 mm (x 156,9), bajo +5V_BUCK (y 120). Cruces C15 y C16, DEC-0034. Las vías de GND quedan junto a los dos puentes.
- **`rutado.py aplicar`:** claves `quitar` (pistas y vías de una red dentro de una caja) y `quitar_zonas` (por nombre), para rehacer tramos. `--help` en 27 líneas y README al día.
- **`rutado-plan.md` §4:** filas C14, C15, C15b y C16.

## Verificación

- **`verificar.py hardware/v2`:** ERC 0, DRC 0 (185 sin conectar; antes, 197) y paridad 0.
- **`restricciones.py`:** 0 fallos. **`cobre`:** llegan las 9 fuentes (U2 538/315; U4 451/440, sin cambio).
- **`margen`:** igual que en `main` en las 7 analógicas.
- **`angulos`:** 19 esquinas, todas de SPEC-0046 (paso 5); ninguna nueva.

## Pendiente

- **Usuario: VBUS no tiene camino a C15 ni a U3-6 en F.Cu, ni con un solo puente corto** (C14 del §4). Se ha comprobado por topología.
  - El +5V sale de U3 por el norte (y 110,3) y baja por el único pasillo (x 137–138,9, entre «F +3V3 U4» y C14/C16) hasta U4.3 (al oeste), C16 y C17 (al este) y TP2 (al norte).
  - VBUS entra por el mismo pasillo y tiene que llegar al norte de y 110,3. Cruza la rama y 110,3 y la de C16 o la de C17.
  - Todo queda sobre «B +3V3 U4», donde la orden no deja pistas, y el +5V_BUCK cierra el lado sur y el este de U3.
  - Opciones:
    1. dos puentes de 0,6 × ≈ 2 mm sobre «B +3V3 U4» (U4 tiene 11 mm² de margen; se mide antes de aplicarlos);
    2. recolocar U3, C15, C16, C17 y TP2 en otra spec.
- **Usuario: falta R9.2 (EN_BUCK)** (C15b). VIN_PROT de 0,25 lo encierra:
  - R9.1 por debajo;
  - x 150,1 al este;
  - y 120,4 hasta R14.1 al norte;
  - al oeste, 0,6 mm hasta R15.2, y C20 impide mover R14 y R15.

  Propuesta: un puente de EN_BUCK de 0,25 × ≈ 2,4 mm en y ≈ 121,5 (x 148,8–151,2), bajo esa VIN_PROT, fuera de la caja del buck y lejos de VIN_SENSE.
- **Siguiente arranque:**
  - en J2: CC1, CC2, VBUS de J2 a C26 y a U6-5 (C2 y C2b);
  - U1_IMON, LIM_EN, LIM_FLT, BOOT, EN hasta SW1;
  - el +5V de C18 a la expansión y el tronco +3V3 (C5 y C6).
- **Coordinador: prueba de `quitar` para `test_kicad.py`.** Se comprobó a mano sobre una copia:
  - una zona y una pista con sus vías, quitadas: «4 quitados»;
  - el nombre de una zona que no existe da código 2.
