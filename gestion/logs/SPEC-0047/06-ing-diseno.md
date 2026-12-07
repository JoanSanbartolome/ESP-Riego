---
spec: SPEC-0047
agente: ing-diseno
n: 06
fecha: 2026-12-07
estado: parcial
---

# SPEC-0047 · 06 · ing-diseno

## Hecho

- `docs/diseno/rutado/paso3e.json` (11 pistas, 4 vías, 4 quitadas) aplicado a `hardware/v2/esp-riego.kicad_pcb`.
- C5 VBUS: puente B.Cu de 3,7 mm, con vías en x 124,075 y 127,775, a 0,75 de borde a borde de IS4 y VIN_SENSE (la fórmula está en el plan §4).
- EN, del pin 3 a SW1.1 por la autopista: carril oeste x 109,55 y después y 81,0. Lleva 28,7 mm de B.Cu (el plan daba ≈ 31) y queda conectado. Plan §4: filas C5, «Autopista: EN», D-SO (nueva) y C11 al día.

## Decisiones y desviaciones

- Mover C1 o L1 ≤ 1 mm no abre x 170,5, porque lo cierran los rellenos: «F VIN_PROT C2» ocupa x 168,6–173,69 (y 106–108), y en y 108–113 hay 0,61 mm entre +5V_BUCK y VIN_PROT, donde hacen falta 1,05. No se ha movido nada.
- Del parte 05, el lado de U1 es viable:
  - LIM_FLT: vía en (192,0; 118,1), x 192 e y 111,0 hasta (179,8; 111,0), ≈ 18,8 mm.
  - LIM_EN: de (186,4; 124,6) a (180,8; 112,2), ≈ 14,7 mm. No lo he rutado porque el lado de U5 no cierra (Pendiente 3).
- No he rutado CC1, CC2, VBUS de J2/U6-5, +3V3 a TP3, +5V a la expansión ni el tronco +3V3: dependen de los cruces de Pendiente 1 y 2.

## Verificación

- `verificar.py`: ERC 0 y paridad 0; DRC con 0 errores, 1 aviso y 174 sin conectar (antes 175). El aviso es `via_dangling` en la vía oeste de VBUS (124,075; 118,2) y se va al rutar el lado de J2.
- `angulos` 17, todas anteriores. `cobre`: llegan las 9 (U4 448/440, U7 338/330, U10 339/330). `restricciones`: 0 fallan, 27 sin datos.
- `margen`: −0,62 solo sobre el propio puente de C5, que es el cruce previsto (D4). Las vías cumplen la banda por construcción.

## Pendiente

1. Cruce de D-SO (DEC-0036): CC1 (A5 → R18.1) y CC2 (B5 → R19.1) también lo cruzan, no solo VBUS. Entre D+ (y 122,45, 0,5 al par) y R18 (y 124,525) cabe un carril para tres puentes.
   - Propuesta: alargar C6 bajo U6 y R18 hasta una fila de vías en y ≈ 126,9 (≈ 8 mm × 7 carriles), con VBUS, CC1 y CC2 en F.Cu. Es la opción 2 del parte 05 con este dato nuevo; cambia DEC-0036, así que decide el usuario.
2. Pasillo entre el par USB y la columna (x 120,8–125,25): IN4 (R35.1 → R29.1, R66.1) e IN5 (R36.1 → R30.1, R67.1) bajan por él, y las salidas al oeste de C5 (+3V3, VBUS, +5V) los cruzan.
   - Entre la vía oeste de C5 e IS4 cabe un carril; hacen falta dos.
   - Opciones: puentes de C5 de ≈ 4,2 mm (más de los 3,7 de DEC-0036) u otro camino para IN4/IN5.
3. LIM en U5: R6 está al norte del par (R6.2 en y 87,575) y LIM_EN (pin 23) al norte de LIM_FLT (pin 22), así que el enlace a R6.2 cruza LIM_EN.
   - D-N no tiene carriles libres (4 en y 92,9–94,25 y 1 en y ≈ 91,05), e IN3 cruza la pareja LIM.
   - Opciones: R6 al sur del par o un puente, y replantear los carriles de D-N.
