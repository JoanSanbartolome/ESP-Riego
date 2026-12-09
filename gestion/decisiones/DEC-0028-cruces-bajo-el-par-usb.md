---
id: DEC-0028
titulo: Cruces del par USB con puentes cortos en B.Cu
fecha: 2026-12-04
estado: sustituida
modificada_por: [DEC-0031, DEC-0034, DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04, MCU-02]
---

# DEC-0028 · Cruces del par USB con puentes cortos en B.Cu

## Contexto

Al preparar SPEC-0047 se ve que el par USB (J2 → U6 → R20/R21 → pines 13 y 14 de U5) cierra, junto con la zona de la antena y el propio módulo, el paso hacia los pines 1–12 de U5. Por eso IS1–IS5, IN4, IN5, EN y +3V3 tienen que cruzar el par para llegar a sus fuentes o a sus destinos. Pasa con J2 en cualquier punto del lateral izquierdo bajo la antena. En el lateral derecho, el par mediría más de 70 mm (`restricciones.csv` pide ≤ 40 mm) y encerraría los pines 15–40, que son más. DEC-0022 prohíbe los cortes de B.Cu bajo el par USB y bajo las señales analógicas.

## Opciones consideradas

1. Las redes que cruzan pasan bajo el par con un puente corto en B.Cu, o bajo el cuerpo de R20, R21 o U6 si cabe. El par sigue en F.Cu y las analógicas conservan el GND de B.Cu bajo su recorrido en F.Cu. Quedan huecos pequeños en B.Cu bajo el par, que no importan a 12 Mb/s.
2. El par baja a B.Cu en un solo tramo, con 2 vías por línea. Deja un hueco en B.Cu bajo las analógicas, en contra de FAB-04.
3. Recolocar J2, U6, R20 y R21. No evita el cruce (ver el contexto) y reabre la colocación b5.
4. Reasignar GPIO (IS4, IS5, IN4 e IN5 al lado derecho del módulo). Cambia el esquema y el firmware, y aun así IS1–IS3, EN y +3V3 tienen que cruzar.

## Decisión

El usuario elige la 1 el 2026-12-04, después de descartar la 3 al ver que no evita el cruce.

## Consecuencias

- Modifica DEC-0022 solo en el par USB. Las redes que tienen que cruzarlo pasan bajo él con un puente en B.Cu de ≤ 3 mm, en perpendicular, o bajo el cuerpo de R20, R21 o U6. El par sigue en F.Cu.
- En el puente, la señal analógica va en B.Cu. Fuera de él, va en F.Cu sobre GND de B.Cu, como pide FAB-04.
- La fila FAB-04 de VIGENTES cambia en consecuencia. El plan de rutado de SPEC-0047 lista cada puente, y la validación comprueba que ninguno pasa de 3 mm ni queda bajo el buck o bajo el recorrido en F.Cu de una analógica.
