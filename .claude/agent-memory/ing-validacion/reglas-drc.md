---
name: reglas-drc
description: Cómo validar un .kicad_dru de KiCad 10 (excepciones por patio o área, zonas, pruebas de disparo y medida de rellenos) sin fiarse de las pruebas con pistas sueltas
metadata:
  type: reference
---

- `intersectsCourtyard` / `intersectsArea` valen para el objeto entero: una pista que toca el patio lleva la excepción en toda su longitud, y una zona cuyo relleno entra en el patio (un plano GND siempre entra) la lleva en toda la placa. Se prueba con una pista larga que sale del patio y con una zona rellenada, no solo con pistas cortas. Zona contra zona no la heredó si el relleno no entraba en el patio. Por qué: fue el A de VAL-0041-01-01, que las 39 pruebas del autor no veían. Arreglo probado: condicionar a `X.Type == 'Pad' && X.memberOfFootprint(...)`.
- Hueco de un relleno sin DRC: `ZONE_FILLER(b).Fill(b.Zones())`, `track.TransformShapeToPolygon(s, capa, mm(d), mm(0.005), pcbnew.ERROR_INSIDE)` y su intersección con `z.GetFilledPolysList(capa)`. Si el área es 0 con d = 0,95 y mayor que 0 con 1,05, el hueco es de 1 mm. `GetFilledPolysList` de una capa que la zona no tiene hace saltar un *assert*. Por qué: el DRC da 0 aunque la regla esté mal. Fuente: `s_zona_salidas.py`, VAL-0041-01.
- Pruebas de disparo: una copia por caso, cada una con su `kicad-cli pcb drc --format json`, y el resultado se compara con el `Counter` de la base filtrado por tipo (`clearance`, `items_not_allowed`, `silk_edge_clearance`, `annular_width`). Antes, se comprueba que el hueco libre no toque un patio de excepción: la pista GND junto a D12 cayó en el patio de C33 y no dio error. Por qué: un falso «no dispara». Fuente: VAL-0041-01 (`t_d12_08`).
- `kicad-cli pcb drc` sin `--all-track-errors` da un solo error de separación por pista: un error con un pad cercano esconde el que se busca. Además, se relee la PCB guardada y se comprueba la red de cada pista añadida, porque una pista que pisa un pad pasa a la red del pad al guardar. Por qué: las dos cosas pudieron falsear casos en VAL-0041-01 y se comprobaron en VAL-0041-02.
- El DRC parte en tramos el polígono de Edge.Cuts para `B.intersectsArea` (en el informe sale «Polygon on Edge.Cuts»), y un área de regla en Edge.Cuts no cambia las Gerber. Por qué: así se limita una regla al contorno exterior. Fuente: VAL-0041-01.
- `GetNetClass()` de `NETINFO_ITEM` devuelve un `SwigPyObject` inútil: se usa `net.GetNetClassName()` (`LoadBoard` aplica los patrones del `.kicad_pro`). Por qué: perdí una ejecución. Fuente: VAL-0041-01.
- Junto a las reglas, se buscan redes de más de 30 V en Vc fuera de las tablas: puerta del P-MOS (VIN − 15 V) y *bootstrap* del buck (SW + VCC). Por qué: VAL-0041-01-02; [[revision-calculos]] (huecos con Vc).
