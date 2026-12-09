---
spec: SPEC-0047
agente: ing-diseno
n: 09
fecha: 2026-12-09
estado: completado
---

# SPEC-0047 · 09 · ing-diseno (paso 4, 2.ª parte: forma de la potencia de SPEC-0046)

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: quitadas las 146 pistas y vías de potencia y GND que fallaban `estilo` (49 cajas de `quitar`) y rehechas con `rutado.py generar` + `aplicar`, con los mismos anchos (0,25 / 0,3 / 0,4 / 0,6). `estilo --excepciones`: 127 → 0.
- **Huellas que cambian frente a `main`:** C8, C9, C27, C28, C29.
- `docs/diseno/rutado/paso4b-potencia.gen.json` (entrada de `generar`), `paso4b-potencia.json` (salida), `paso4b-vias-zona.json` (6 vías apartadas y el relleno «F GND U1») y `paso4b-movimientos.csv`.

## Decisiones y desviaciones

- **Movimientos (ajuste ≤ 1 mm, spec; `paso4b-movimientos.csv`):** C27/C28/C29 +0,08 en x (C2x.2 en el eje de U7/U8/U9.3: GND recto de pin a condensador); C8 −0,285 en y (C8.1 en el eje de U2.2: VIN_PROT recto, lazo de entrada del buck igual de corto); C9 −0,11 en y (C9.1 en el eje de U2.7: BOOT recto). Sin ellos, desfases de 0,08–0,285 mm que solo se salvan con un tramo a 45° más corto que el mínimo (F3/F4).
- **GND de U1:** los pines 6, 7, 8 y 15 se unían al EP con pistas que giraban dentro de él (F5); ahora los une el relleno «F GND U1» (F.Cu, prioridad 8, franjas de 0,35 mm de pin a EP, a 0,2 de los pines vecinos y a ≥ 0,6 del relleno de VIN_PROT). Bajo los pines 7–8 y a la derecha del 15 no queda nada: son la salida de U1_DVDT, U1_ILIM y LIM_FLT (paso 5). C3.2 deja de ir a U1.7 y baja a L2 por su vía (186,0; 119,5); con la pista hacia U1.6 el relleno de VIN_PROT perdía el pin 5.
- **Vías apartadas (F6):** +3V3 de U4, 2 vías bajo C21.1 pasan a (132,5 / 133,5; 111,9) (mismo número de vías); GND de C8, 2 vías a (152,05; 107,95 / 108,75); GND de D2, x 193,15 → 193,075. Las de D3.2 (2) y de los condensadores se recolocan en el eje de su pad; ninguna se quita.
- VIN_PROT de C2 a la rama del buck pasa de y 102,6 a 103,0 (eje de C2.1). +5V de U4.3: sale por su eje y baja a y 116,95 con un tramo a 45° para pasar a 0,75 de la pestaña de +3V3.
- No se toca nada de la 1.ª parte del paso 4 (par USB, CC, VBUS, analógicas y sus vías de GND).

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (0 avisos), paridad 0, 26/26 [auto]; sin conectar 223 (igual que antes; comparadas las listas del DRC: solo cambian las etiquetas de los extremos).
- `estilo --excepciones`: 0 fallos (16 exentos, los mismos). `cobre` 9/9: U4 451 → 452, U10 339 → 339, el resto igual. `restricciones.py`: 54 filas, 0 fallos (antes 0). `margen` F/In1 y In2/B: las 7 analógicas ≥ 0,76, sin cambios. `colocacion.py evaluar` (con serigrafía): 10 103 puntos y 6 obligatorias, igual que antes. `disparo.py`: 103 casos, 0 fallos.
- Imágenes revisadas por zonas (U4 y buck, U1, canales 1–3, canales 4–5 y Q1) en la carpeta temporal.

## Para validación

- Relleno «F GND U1»: franjas de 0,35 mm entre pines de paso 0,5; comprobar que el relleno de VIN_PROT sigue tocando los pines 1, 2 y 5 (el DRC no da sin conectar nuevos).
- Vía de D2 a 0,225 mm del pad (F6 pide 0,2).

## Pendiente

- Coordinador: la batería `test_kicad.py` no se ha corrido (se corre fuera de la zona); ninguna prueba nombra las piezas o vías movidas.
