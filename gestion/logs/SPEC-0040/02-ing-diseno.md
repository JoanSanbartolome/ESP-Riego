---
spec: SPEC-0040
agente: ing-diseno
n: 02
fecha: 2026-11-30
estado: completado
---

# SPEC-0040 · 02 · ing-diseno

Corrección de VAL-0040-01 (hallazgos 01, 02 y 03), con el alcance ampliado en el commit 79049ed.

## Hecho

- `hardware/v2/esp-riego.kicad_dru` (nuevo): una sola regla, la de VAL-0040-01-01. Exime de `silk_clearance` al borde (`B.Layer == 'Edge.Cuts'`) solo la F.SilkS de J2, U5 y J10, con `min -10mm`. El comentario cita DEC-0016, DEC-0017 y VAL-0040-01-01 (-01).
- `hardware/v2/esp-riego.kicad_pcb`: `(paper "A4")` → `(paper "A3")`. Es la única línea que cambia: ninguna coordenada se mueve (-02).
- `docs/diseno/sensores.md` §0, fila «U13 (orientación)»: ahora dice «ninguna serigrafía aparte de la de las huellas de U13 y C47 (VAL-0040-01-03)» (-03).

## Verificación

- `verificar.py hardware/v2`:
  - ERC 0, DRC 0 (0 errores, 0 avisos, 448 sin conectar) y paridad 0;
  - `[auto]`: 23 OK, 0 fallan, 2 N/A;
  - «CON INCIDENCIAS» solo por los 448 sin conectar.
- PDF con cajetín (`kicad-cli pcb export pdf --include-border-title`, F.Cu, F.SilkS y Edge.Cuts) sobre una copia: A3 de 420 × 297 mm. La placa (x 100–200, y 60–160) queda lejos del cajetín, que está en la esquina inferior derecha. Imagen en `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\s40c\placa_pdf.png`.

## Pendiente

- Spec de reglas: el `.kicad_dru` ya existe y lleva esta regla, así que las reglas nuevas se añaden a ese archivo sin quitarla.
