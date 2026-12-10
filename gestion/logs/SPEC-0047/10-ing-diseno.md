---
spec: SPEC-0047
agente: ing-diseno
n: 10
fecha: 2026-12-10
estado: parcial
---

# SPEC-0047 · 10 · ing-diseno (paso 5, zona del módulo)

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: con `generar` y `aplicar` (51 rutas y 25 vías) se rutan VBUS de J2.B4 a C26, C15 y U3-6 (L3 de 1,3 mm, cuello de 0,25), U3_PR1, las ramas de +5V_BUCK (R11, R7), EN_BUCK, U2_FB, U1_DVDT, U1_ILIM, U1_IMON, LIM_EN, LIM_FLT, EN (R16, C23 y SW1), BOOT (R17 y SW2), +3V3 y GND de U5 con C24/C25, y +5V de C18 a U14-1/U14-3 y C48.
- **Huellas que cambian frente a `main`:** C13, C23, C24, C25, R11, R16.
- `docs/diseno/rutado/paso5-control.gen.json` (entrada), `paso5-control.json` (salida) y `paso5-movimientos.csv` (de dónde a dónde y el motivo de cada pieza).

## Decisiones y desviaciones

- **Movimientos (DEC-0026, ≤ 3 mm, pasivos de desacoplo, filtro o realimentación):** R11 girada 180° (0 mm); C13 0,05; C25 1,53; C24 2,30; R16 0,86; C23 2,56. `colocacion.py evaluar` da las mismas 6 obligatorias.
- **Tronco +3V3 U4 → U5 por L3 (0,6 mm)**, de la vía de U4 (129,5; 104,6) a una vía bajo C25. El §8.1 dice «no va en L3», pero en F lo cierran la columna analógica y el par USB (C5 de SPEC-0048). Son 0,45 A: ΔT 9,5 °C con 0,6 mm en L3, como +5V (fila «Capas»).
- **VBUS por L3, (121,75; 128,9) → (144,6; 110,35)**, pasa sobre las islas «B +3V3 U4» y BUS de SPEC-0046: es su excepción en el punto «GND de B.Cu bajo L3». LIM_EN y LIM_FLT van por L3 en y 92,4 y 91,6, de U1 a U5.
- **Bajo el módulo** quedan las vías de GND de U5.1 y U5.40 y la de EN (x 112,78). Junto con el tronco de +3V3, ocupan la autopista de L3 bajo U5. EN baja a L3 en y 99,5 y sube en x 120,45 hacia SW1.
- **+5V a U14:** baja a L3 junto a C18 (2 vías), va de 0,6 mm por x 120,5 (al oeste del extremo de VBUS en L3) y sube con 2 vías a (109,85 / 110,75; 141,15), entre R78 y U14. La unión entre las dos vías va a 0,6 mm: con 0,3 el lazo F/L3 entraba en el tramo de la fila +5V y fallaba.
- Retorno de los cruces por L3: L2 es la referencia común de F y L3, así que no se añaden vías de GND junto a las de señal (guía §3.2). El cosido es del paso 7.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (0 avisos), paridad 0, 26/26 [auto]. Sin conectar: 223 → 184 (GND 70, +3V3 16, VBUS 1; el resto, señales del paso 6).
- `estilo --excepciones`: 0 fallos (16 exentos, los mismos). `cobre` 9/9: U4 452 → 451, U1 441 → 439, U2 542 → 539, el resto igual. `restricciones.py`: 54 filas, 0 fallos (VBUS con su tramo y el cuello de 0,25). `margen` F/In1 e In2/B: igual que al empezar. `colocacion.py evaluar`: 10 103 puntos, 6 obligatorias (las mismas).
- B.Cu sin pistas nuevas. L3 sin Power_In, Salidas, +5V_BUCK ni U2_SW/U2_BOOT. Imágenes de U5, U1, el control del buck, +5V/U14 y L3 en la carpeta temporal.

## Para validación

- C24 (x 109,75): su patio, en x 108,725, entra 0,025 mm en el área de antena (borde en 108,75). El DRC no da error, y con x 109,71 sí lo da.

## Pendiente

- **Coordinador/usuario: VBUS entre los dos grupos de J2** (A4/B9 → U6; B4/A9 → C26/U3), 1 sin conectar. Los separan el par USB (F) y CC1/CC2 (L3); al oeste, del blindaje al agujero de J2 hay 0,05 mm.
  Probado: L3 de 1,3 mm (111,75; 121,5) → (112,9; 120,35) → (123,0; 120,35) → (123,0; 128,9), con DRC 0 y estilo 0, pero corta el pasillo norte-sur de D-SO (paso 6). Hay que elegir: aceptarla y desviar D-SO, o rehacer CC1/CC2 (paso 4).
- Paso 6: ramas de +3V3 (R6, R17, R24, R25, R79, J3, TP3, U18/C52/R13 y la expansión) y GND de los pasivos (paso 7).
