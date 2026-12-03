---
id: DEC-0025
titulo: Cobre de U4 sumando las dos caras, con 1 oz
fecha: 2026-12-03
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0046]
requisitos: [ALI-07, AMB-02]
---

# DEC-0025 · Cobre de U4 sumando las dos caras, con 1 oz

## Contexto

DEC-0016 pide ≥ 4 cm² de cobre por cara en la pestaña de U4 (AP2114H, SOT-223), con +10 % de margen: 440 mm² por cara (`colocacion-reglas.csv` Q05 y Q13). En el paso 2 de SPEC-0046, con la colocación de la v3.0, `rutado.py cobre` mide F.Cu 168 mm² y B.Cu 532 mm² (700 en total). F.Cu no llega porque por allí pasan los pasillos de IS1–IS5, USB y VBUS, y están U3, C22, TP2 y los GND de C14–C21. 2 oz no cambia el área (`alimentacion.md` §10, riesgo 4).

## Opciones consideradas

1. 2 oz con la isla de B.Cu: T_J ≈ 120 °C con la curva del NCP1117 (onsemi, fig. 21, p. 8), a 3 °C de 125. Encarece toda la placa y el recargo de JLCPCB no está publicado.
2. 1 oz, con el criterio como área total F.Cu + B.Cu, con las caras unidas por vías: hoy 700 mm². Sin cambio de coste. La T_J se mide en el prototipo.
3. Recolocar U3, C22, TP2 y la columna de IS para llegar a 440 mm² en F.Cu: otra spec de colocación y retraso del rutado.

## Decisión

El usuario elige la 2 el 2026-12-03:

- El cobre de disipación de U4 se mide como suma de F.Cu y B.Cu de +3V3 en el anillo de Q05, unidos por vías bajo o junto a la pestaña: ≥ 440 mm² en total (4 cm² + 10 %).
- Cobre de 1 oz.
- La T_J de U4 se mide en el prototipo con el Wi-Fi al 100 % y 60 °C de ambiente o su equivalente (prueba de `alimentacion.md` §6). Si pasa de 110 °C, se estudia 2 oz o recolocar en la siguiente revisión.

## Consecuencias

- Modifica DEC-0016 en el criterio de U4: «≥ 4 cm² por cara» pasa a «≥ 4,4 cm² entre las dos caras».
- `colocacion-reglas.csv` Q05 y `rutado.py cobre` cuentan U4 con el área total; `alimentacion.md` §3.9 y §10 (riesgo 4) lo anotan. Lo aplica ing-diseno en el paso 2 de SPEC-0046.
- Los 60 °C/W de §3.9 vienen de una placa de 4 capas: la R_θJA real en 2 capas es mayor, y por eso la medida en el prototipo es obligatoria.
