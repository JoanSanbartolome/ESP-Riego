---
spec: SPEC-0047
agente: ing-diseno
n: 02
fecha: 2026-12-04
estado: parcial
---

# SPEC-0047 · 02 · ing-diseno

## Hecho

- **DEC-0029 (primera entrega):** esquema de U5; en la PCB, U6, R20↔R21, SW3–SW7 y contornos D3. Documentos: `mcu.md`, `alimentacion.md` §8 (cuello de VBUS), `restricciones.csv` (fila 73), `salidas.md`, `conectores.md` y `arquitectura.md`. Herramienta: `rutado.py margen`.
- **DEC-0031 en `hardware/v2`.** Filtros en su origen: R51–R55, C39–C43, C20 y C5. R16/C23 pasan al oeste del pin 4 (C4 = 0) y R36 se mueve 0,5 mm (DEC-0026). Posiciones y motivos: `rutado-plan.md` §0.
- **Huellas que cambian frente a `main`:** C5, C20, C23–C25, C39–C43, C46, R12, R16, R20, R21, R36, R40, R48, R49, R51–R55, SW3–SW7, U5, U6. En C24, C25, C46, R12, R40, R48 y R49 solo cambia la referencia.
- **`colocacion-reglas.csv`:** O11 por pares, O14 nueva (C_IS) y E07 (C20/C5 junto a R15/R4).
- **«En su origen (DEC-0031)»** en `mcu.md` §9.2, §12 y estado, `salidas.md` §11, `alimentacion.md` §8 y `restricciones.csv` (filas 21, 33 y 48; C3 ≤ 3,5).
- **`rutado-plan.md` v0.2 (§0, §2–§4, §7, §8):** caminos desde los filtros, margen medido, C1 4 × 2,775, C3 (IN4 2,125, IN5 2,3) y autopista hasta y 109,4. Más `rutado/plan-paso2.json` y `rutado-colocacion.png`.
- **`rutado.py margen` corregido** (y su README). El `Unfracture()` final borraba los agujeros del relleno, y el «≥ 2,88» del paso 1 era falso: es 0,74.
- **Cobre (mm²):** U7 338, U8 394, U9 451, U10 339, U11 414, Q1 326, U1 441, U2 542 y U4 451/440. Llegan las 9 fuentes.

## Decisiones y desviaciones

- **Filtros sobre el eje de su señal:** R54/C42 y R55/C43 con el pad 1 en el eje de R48/R49; IS4/IS5 suben por el centro de la bahía, con 0,77 (desplazadas, 0,07). C5, en y 126,0 (en 126,9 quedaba sobre «B BUS abajo»). R53/C41 bajan a y 92,1, con el ramal en 91,3 (0,77).
- **Ramales de IS1/IS2 sobre «B BUS arriba»:** −3,12 en 7,9 mm. Junto a R45/R46, U7 queda en Q13 328/330. **Franja de D3:** 0,744 frente a 0,75, sin holgura (§3). **YAML:** `firmware/` no existe (FW-01).

## Verificación

- **`verificar.py hardware/v2`:** ERC 0, DRC 0 (255 sin conectar), paridad 0 y [auto] 25/25. `restricciones.py`: 0 fallos. `test_margen`: OK.
- **`colocacion.py evaluar`:** 1 obligatoria (Q13 U1 325/330; de partida, 326) y 37 objetivos, sin N01 ni N02 y con la serigrafía limpia.
- **`rutado.py margen` sobre `plan-paso2.json`:** troncales ≥ 0,74, con 0,67 en 0,10 mm a la salida de R45–R47. Solo fallan los ramales de IS1/IS2.

## Pendiente

- **Usuario o coordinador, R33/R34.** R33 ocupa el carril IS, y R33.1/R34.1 quedan al sur de la banda (§2). Opciones: reapilar la columna (N01 R34/SW3 0,8, N02 x 138, Q13 U7 324), puentes de 3,3–3,6 mm para IN2/IN3, o volver a colocación.
- **Usuario o coordinador, ramales de IS1/IS2:** sobre BUS_24V, o junto a R45/R46 con Q13 U7 328/330 (338 medidos).
- **Coordinador:** en la prueba de `margen`, un relleno con una isla de otra red; junto a ella el margen tiene que bajar de 2,88.
- **Usuario:** aprobar `rutado-colocacion.png`.
