---
name: rutado-generar
description: Trucos de rutado.py generar/estilo con pines fuera de rejilla (columna este de U5), vías, chaflanes automáticos y el coste en `cobre` de las vías sobre islas de B
metadata:
  type: reference
---

- `generar` exige que cada punto, incluidos los de las vías, esté en la rejilla de 0,025 o se dé relativo a un pad con desplazamiento en rejilla: `[["REF.PAD", dx], y]`. Para una vía fuera de rejilla, se usa un pad de **cualquier** pieza que tenga el resto buscado. Ejemplos en U5: x 110,24 (U5.1) tiene resto 0,015 y x 111,51 (U5.2) tiene resto 0,01.
- `estilo` F7 deja libres los centros de vía y de pad. En los demás vértices solo admite la rejilla o el resto de un pad de **la misma red y capa**. En L3 no hay pads SMD, así que todo vértice de L3 va en rejilla.
- Pin con y fuera de rejilla (en U5 este, 90,395, 91,665, 92,935 y 94,205): la vía va en la línea del pin y L3 sale en vertical hasta la y del carril. Si L3 sale en diagonal, la x de la vía necesita el resto r para bajar al SE y 0,025 − r para subir al NE (r es el resto de la y). Ejemplos en `docs/diseno/rutado/paso6b-busdn.gen.json`.
- F3 solo mira los tramos entre dos giros, no el primero ni el último. Aun así, `generar` pone el chaflán solo en los giros de 90° y falla («no cabe el chaflán», «gira dentro de PAD») si el tramo es corto. Entonces hay que dibujar la diagonal a mano.
- Una vía de otra red sobre una isla `Power_In` de B recorta π·0,9² ≈ 2,5 mm² (radio 0,3 + 0,6 de separación). En «B BUS arriba» (y ≤ 89,8), U7 quedó con 331 de 330 mm². Pasa `cobre` antes de añadir vías allí. [[drc-reglas]]
- Desde Git Bash, el nombre de una red que empieza por `/` se pasa sin la barra (`VBUS`, no `/VBUS`): MSYS la convierte en una ruta. [[entorno-y-guarda]]
