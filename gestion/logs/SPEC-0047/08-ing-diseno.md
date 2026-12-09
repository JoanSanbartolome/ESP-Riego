---
spec: SPEC-0047
agente: ing-diseno
n: 08
fecha: 2026-12-09
estado: parcial
---

# SPEC-0047 · 08 · ing-diseno (paso 4: forma y par)

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: par USB (con CC1, CC2, VBUS de J2 a U6-5 y GND de U6-2) y VIN_SENSE, LIM_IMON, IS1–IS5 con su filtro, todo con `rutado.py generar` + `aplicar`; 10 vías de GND junto a las vías analógicas.
- **Huellas que cambian frente a `main`:** TP3, C42, R54, C43, R55, C40.
- `docs/diseno/rutado/paso4-usb.gen.json`, `paso4-analogicas.gen.json` (entradas de `generar`), `paso4-usb.json`, `paso4-analogicas.json` (salidas), `paso4-gnd-analogicas.json` (vías de GND) y `paso4-movimientos.csv`.
- `restricciones.py`: la separación se mide sin el trozo de pista dentro de un pad de su red (nota de la fila USB: el 0,5 no se aplica a los pads de J2, U6, U5). Sin ello, CC1 (J2-A5) y D− (J2-B7), a 0,5 de paso, daban 0,225. README al día.

## Decisiones y desviaciones

- **Movimientos** (`paso4-movimientos.csv`): TP3 +1,0 mm en x (ajuste de ≤ 1 mm por el rutado: el tramo vertical del par pasa a x 119,3/119,8 y deja sitio a las vías oeste de las analógicas). C42, R54, C43, R55 ±0,025 y C40 −0,05 (DEC-0026): cada filtro en el eje de su pad, para que la pista pase recta por los centros.
- **Par:** D+ con el lazo A6–B6 de DEC-0038 (2 F3 exentos); D− con una serpentina de 1 onda (h 2,75) junto a U6. VBUS entra a U6-5 por L3 (1,3 mm, 2 vías por lado) y sus vías y la de GND de U6-2 quedan a 0,5 justos de D− y D+: lo impone el pinout de U6.
- **Cruce del par:** VIN_SENSE, LIM_IMON, IS5 e IS4 bajan recto de U5 y cruzan por L3 en filas (y 111,45/112,85/117,1/118,5); al este, columnas a F.Cu y haz hacia los filtros (y 126,2–127,7). LIM_IMON vuelve a L3 bajo VIN_PROT hasta R4/C5 (DEC-0039). IS1–IS3 van por F.Cu entre las filas de SW3–SW7. CC1/CC2 salen de J2 por detrás a L3 (vía en x 106,3).

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0, paridad 0, 26/26 [auto]; sin conectar 223 (257 antes).
- Longitudes (`rutado.py longitud`): A D+ 40,993 / D− 40,108 (Δ +0,885); B 37,996 / 38,917 (Δ −0,922). Holgura 0,08–0,12 frente a ±1. Talones (del pad a la unión): D− A7 3,485 y B7 2,295; D+ A6–B6 2,997 de pad a pad. Todos ≤ 3,5.
- `estilo --excepciones`: 0 en USB, CC, VBUS y analógicas. Siguen los 141 fallos de SPEC-0046 en potencia (ver Pendiente).
- `margen`: F.Cu sobre L2 y L3 sobre B.Cu ≥ 0,76 en las 7 redes, sin medir a < 1,375 mm de sus vías (el agujero de la propia vía en los planos da −0,63 en el centro).
- `cobre` 9/9 sin cambios. `colocacion.py evaluar`: mismas 5 obligatorias que antes (N01 de R33, Q13 de U1/U7, excepciones aceptadas). `disparo.py` (reglas-disparo.json) sin fallos, código 0.

## Para validación

- Δ del par con holgura de ≈ 0,1 mm en las dos orientaciones; talón de A7 a 0,015 del límite de 3,5.
- `margen` con `--excluir-vias 1.375`: criterio mío; la spec no dice cómo tratar la vía propia.

## Pendiente

- Corrección de forma de SPEC-0046 (§8.8) sin hacer: 141 fallos en GND 81, OUT 18, VIN_PROT 16, BUS_24V 13, +5V 6, +5V_BUCK 5, VIN_F 5, Q1_G 3, U2_VCC 2, U2_BOOT 2, +3V3 2. Los F6 de VIN_F (vías en Q1-2) y GND (vías térmicas en el EP de U1) son vías de disipación: piden excepción en `excepciones-estilo.json` o vías en la huella (decisión del coordinador).
- Coordinador: prueba de `fuera_de_pads` en `test_kicad.Restricciones` (pista que sale de un pad a 0,5 de paso de otra red: no falla); las 4 actuales pasan.
