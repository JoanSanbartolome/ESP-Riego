---
spec: SPEC-0046
agente: ing-diseno
n: 01
fecha: 2026-12-03
estado: completado
---

# SPEC-0046 · 01 · ing-diseno

## Hecho

- `docs/diseno/restricciones.csv` (50 → 53 filas): «BUS_24V → D3 y C6» (2,0 mm o polígono; tramo del tronco + D3 + C6), «BUS_24V (ramas de C_VS, R_OL y TP5)» (0,25 mm, sin tramo) y «VIN_PROT (ramas de R9, R14, D1, TP1, IN_SYS de U1 y C3)» (0,25 mm, sin tramo); todas ≥ 0,6 mm (`Power_In`). La nota «Fuera del tramo» de las filas VIN_RAW… y de las dos de BUS_24V remite ahora a ellas.
- `docs/diseno/alimentacion.md` §8: las tres filas y la nota «Ramas de BUS_24V y VIN_PROT» con el cálculo; línea de revisión en la cabecera.
- `docs/diseno/reglas-disparo.json` (66 → 73 casos): `tramo_bus24_ramas`, `tramo_bus24_d3_1.0`, `tramo_bus24_c6_1.0`, `tramo_bus24_tp5_0.2`, `tramo_vinprot_ramas`, `tramo_vinprot_tp1_0.2`, `tramo_vinprot_insys_0.2`. `sep_i2cexp_bus24_0.3` espera además la fila nueva sin tramo de BUS_24V (también mide 0,6 mm a todo el bus).

## Decisiones y desviaciones

- El calor no fija ninguna de estas ramas: 0,25 mm en 1 oz llevan 0,87 A con ΔT 10 °C (IPC-2221), 500 veces la mayor corriente de régimen (IN_SYS, I_Q(ON) ≤ 1,7 mA, SLVSE94G p. 6). Con el impulso de un corto del cable (I²t ≤ 0,098 A²s, `salidas.md` §5.3), ΔT adiabático de 6 °C con 0,25 mm.
- D3 y C6 a 2,0 mm o polígono, por inductancia (SLVSE94G §9.5.1 y §9.6.1, pp. 37-38) y por el cobre del cátodo de D3 (R_θJL 20 °C/W, `SS310.md`), como D2 en VIN_PROT. La diferencia de inductancia frente a 0,25 mm es pequeña (34 frente a 17 mV con 5 mm y 9,1 A/µs): lo que manda es la longitud (E05).
- Resto de ramas, 0,25 mm (fila «VCC de U2, IN_SYS de U1» de §8). Para C_VS se valoró 0,6 mm como C_OUT; no se pide porque va sobre el polígono VS a ≤ 3 mm (fila «GND del BTT, C_VS») y su carga es ≤ 3 µC.

## Verificación

- `restricciones.py hardware/v2`: 53 filas, 0 fallos, 53 sin datos (sin pistas).
- `disparo.py hardware/v2 docs/diseno/reglas-disparo.json`: 73 casos, 0 fallos (PCB de partida con DRC 0). Con `restricciones.py --detalle` sobre las copias de `-o`: la fila de D3 y C6 mide 2 pistas a 2,0 mm y las filas sin tramo, todas las de su red.
- `verificar.py`: no aplica (no se ha tocado ningún proyecto KiCad).

## Para validación

- Fórmulas y datos de entrada: nota «Ramas de BUS_24V y VIN_PROT» de `alimentacion.md` §8. La inductancia por mm es la del microstrip de IPC-2141 (h ≈ 1,5 mm, ε_r 4,5); el di/dt supone un corte en ≈ 1 µs (*fast-trip*, §3.13.2).
- En `tramo_bus24_ramas` el tronco sale vacío («0 de 4 pistas»): la pista de 2,0 mm que acaba sobre U1.17 cubre también U1.18 y los une. Es la geometría de la prueba, no un fallo de la tabla.

## Pendiente

- Para el paso 2 (observación, no cambia la tabla): C3 está a ≈ 13 mm de IN_SYS (objetivo E05 aceptado en b5, SPEC-0044), y C1 y C2 también quedan lejos de IN; SLVSE94G p. 38 pide el condensador de IN_SYS junto al pin y el camino de potencia dimensionado para 2 × la plena carga (2 × 4,57 = 9,1 A; ≈ 4,1 mm en IPC-2221 con ΔT 20 °C). Propuesta: en el paso 2, IN y OUT de U1 como polígonos. Mover C3 más de 1 mm queda fuera del alcance: si el coordinador lo quiere junto al pin, lo decide antes del paso 2.
