---
spec: SPEC-0047
agente: ing-diseno
n: 03
fecha: 2026-12-07
estado: parcial
---

# SPEC-0047 · 03 · ing-diseno

## Hecho

- **1.ª parte (`rutado/paso3.json`):** analógicas IS1–IS5, VIN_SENSE y LIM_IMON con sus filtros (§3 del plan); par USB de J2 a U5 (D− 36,93 mm, D+ 36,97 mm, con trombón en D−); GND, +3V3 y EN locales de U5. B.Cu: C1 (4 × 2,775 mm, DEC-0028) y C11 (LIM_IMON, 9,0 mm, DEC-0030).
- **2.ª parte (`rutado/paso3b.json`, DEC-0034):** R2 y C4 intercambiados; U1_DVDT (pin 9 → C4.1) y U1_ILIM (pin 10 → R2.1), sin puente.
- **Huellas que cambian frente a `main`:** R2, C4 (intercambio, DEC-0034).
- **Abanico de J2 (DEC-0034):**
  - en `.kicad_dru`, la regla USB exime las pistas y vías que tocan el patio de J2;
  - casos de disparo `usb_abanico_J2_0.25` y `usb_fuera_J2_0.3` en `reglas-disparo.json` (pasan);
  - anotado en `restricciones.csv` (fila del par y C2 ≤ 3,6) y en `mcu.md` §12.
- **`rutado-plan.md` §4:** filas C2b, C14, C15, C16 y U1.
- **`rutado.py`:** `angulos`, y la ayuda vuelve a llevar «Uso:» (26 líneas).

## Verificación

- **`verificar.py hardware/v2`:** ERC 0, DRC 0 (197 sin conectar), paridad 0.
- **`restricciones.py`:** 0 fallos. **`cobre`:** llegan las 9. **`angulos`:** 21, todas de SPEC-0046 (paso 5).
- **`margen`:** 0,744 en la franja; fuera de 0,75 solo lo aceptado (ramales de DEC-0032 y salida de R45/R47).

## Pendiente

- **Usuario: EN_BUCK y U2_FB no llegan a x 154 / 158,5 en F.Cu** (plan §4, C15 y C16).
  - EN_BUCK: bajo U2-4 hay 0,25 mm entre el pad y la separación de 0,6 mm de VIN_PROT (y 114,3).
  - U2_FB: lo encierran U2_VCC (x 160, con su diagonal a C10.1) y las vías de GND de (155,3/156,5; 118,8).
  - Opciones: rehacer U2_VCC (llegar a C10.1 por el este, sin bajar el ancho) y mover las dos vías de GND del lazo, o puentes de B.Cu más largos bajo el buck.
- **Usuario: VBUS no llega a C15 ni a U3-6** (C14). Los encierran +5V (x 137,3, con sus ramas a C16.1 y C17.1) y +5V_BUCK.
  - El camino de x 138 del §5 cruza el +5V.
  - Opciones: puente de VBUS bajo +5V sobre «B +3V3 U4» (U4 451/440), o rehacer la rama de +5V a C16/C17.
  - De esto dependen CC1, CC2 y VBUS en J2 (C2b), que van junto con el tronco +3V3 (C5 y C6).
- **Siguiente arranque:** U3_PR1, U1_IMON, LIM_EN, LIM_FLT, BOOT, EN hasta SW1 y las ramas de +5V y +5V_BUCK.
