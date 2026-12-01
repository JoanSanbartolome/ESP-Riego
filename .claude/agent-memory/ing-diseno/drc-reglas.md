---
name: drc-reglas
description: Comportamiento del DRC de KiCad 10 con clases, .kicad_dru y áreas de regla que costó probar, y cómo verlo en imagen
metadata:
  type: reference
---

- El DRC no comprueba el `track_width` de una clase de red (es el ancho por defecto del router): una pista de Salidas de 0,5 mm con clase de 1,2 no da error. El ancho mínimo se mide con `restricciones.py` o con una regla `track_width` en el `.kicad_dru`. Por qué: se daba por hecho y una prueba lo desmintió. Fuente: SPEC-0041, caso `salidas_ancho_0.5`.
- El DRC parte en tramos un polígono de Edge.Cuts. Un área de regla sin restricciones en Edge.Cuts (pcbnew la acepta y kicad-cli la usa) más `B.intersectsArea('<nombre>')` separan una ranura del contorno exterior, aunque `contorno.py` los escriba como un solo polígono. No cambia las Gerber. Por qué: era la forma de limitar la regla de serigrafía al borde exterior. Fuente: SPEC-0041, VAL-0040-02.
- Las reglas de separación del `.kicad_dru` se ordenan de menor a mayor valor y cada excepción va detrás de la regla que rebaja: la última que se cumple es la que manda. Por qué: una regla de 0,3 colocada al final rebajaría a 0,3 una pareja con Power_In (0,6). Fuente: SPEC-0041, caso `sw_vinprot_0.45`.
- `vista.py` no dibuja las áreas de regla: en una copia se pasan sus contornos a Dwgs.User (`PCB_SHAPE` POLY con `SetPolyShape(z.Outline())`) y se pinta esa capa. Por qué: si no, las áreas no se ven en la imagen. Fuente: SPEC-0041.
- `intersectsCourtyard` e `intersectsArea` se cumplen para todo el objeto que toca el patio, sea una pista larga o un plano entero: una excepción escrita así anula la regla lejos de la huella. Las excepciones de una huella se condicionan a sus pads (`A.Type == 'Pad' && A.memberOfFootprint(...)` o lo mismo con B) y se prueban con una pista larga y con una zona rellenada que toquen el patio. Por qué: VAL-0041-01-01 (A) rechazó la spec por esto. Fuente: SPEC-0041.
- Al guardar, pcbnew cambia la red de una pista de prueba que pisa un pad por la del pad (VIN_PROT pasó a GND sobre C4). Se relee la PCB guardada y se comparan las redes. `kicad-cli pcb drc --all-track-errors` da todas las infracciones de una pista, no solo la primera. Por qué: un caso daba un resultado falso. Fuente: SPEC-0041.
- Pruebas de disparo: `herramientas/kicad/disparo.py` con los casos de `docs/diseno/reglas-disparo.json` (DRC y filas de `restricciones.py`); un cambio de reglas o de la tabla lleva su caso que dispara y el que no. Los «huecos libres» de la placa se comprueban con un caso que no debe dar nada (R8 estaba en el primero que se eligió). Por qué: aparecieron falsos fallos. Fuente: SPEC-0041, SPEC-0042.
