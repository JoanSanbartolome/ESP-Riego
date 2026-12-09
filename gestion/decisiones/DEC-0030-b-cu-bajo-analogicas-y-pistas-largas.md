---
id: DEC-0030
titulo: Puentes de B.Cu bajo las analógicas y pistas largas de B.Cu
fecha: 2026-12-04
estado: sustituida
modificada_por: [DEC-0036, DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04]
---

# DEC-0030 · Puentes de B.Cu bajo las analógicas y pistas largas de B.Cu

## Contexto

El plan de rutado de SPEC-0047 (`docs/diseno/rutado-plan.md`, §1 F2–F3 y §4) muestra que, incluso con DEC-0029, hay dos cosas que no se pueden evitar en 2 capas:

- La curva «U5 → analógicas → franja» separa J2 y U6 del resto de la placa. Por eso VBUS, +5V, +3V3, las salidas digitales hacia el este, BTN e I2C tienen que cruzar alguna analógica, en unos 20–25 cruces contando los de DEC-0028.
- R2–R5 y C4, junto a U1, quedan encerrados entre F VIN_PROT y F BUS. LIM_IMON, LIM_EN y LIM_FLT solo pueden salir por B.Cu, bajo el polígono.
- La región sudoeste (U13–U17, J10) solo se alcanza sin cruzar analógica, USB ni potencia por debajo de U5.

DEC-0022 pide B.Cu con «pocas pistas y cortas», y ninguna bajo las analógicas.

## Opciones consideradas

1. Las propuestas D4 y D5 del plan, con las condiciones del coordinador para D5.
2. Volver a colocación (ver DEC-0029).

## Decisión

El usuario elige la 1 el 2026-12-04, junto con DEC-0029.

- **D4. Cruces con una analógica fuera del par USB.**
  - La otra red salta a B.Cu en perpendicular, en un tramo de ≤ 3 mm.
  - Deja bajo la analógica una ranura de GND de ≤ 1 mm.
  - Las vías quedan fuera de la banda de margen de la analógica.
  - Solo en los cruces del plan: C4/C7 si hacen falta, C5, C8–C10 y C13.
- **D5. Pistas de B.Cu de más de 10 mm.** Solo estas dos:
  - **Salida de U1** (LIM_IMON ≈ 9 mm, LIM_EN ≈ 14 mm, LIM_FLT ≈ 21 mm), bajo F VIN_PROT. LIM_IMON es analógica, pero su referencia en ese tramo es VIN_PROT, que es continua; se anota en `mcu.md` §12.
  - **Autopista bajo U5:** hasta 8 pistas, unos 28 mm. Condiciones:
    - fuera de la zona de la antena;
    - fuera del pad de GND de U5 y de sus vías;
    - sin pasar bajo una analógica, el buck ni las islas;
    - con vías de cosido de GND a ambos lados de la banda.

## Consecuencias

- La fila FAB-04 de VIGENTES cambia en consecuencia.
- El plan de cada paso y la validación de SPEC-0047 comprueban cada puente y cada pista larga frente a esta lista.
- Ninguna pista de B.Cu va bajo el buck ni sobre las islas +3V3, VIN_F o BUS_24V.
