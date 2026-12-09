---
id: DEC-0036
titulo: Cruce de VBUS bajo D-SO, puente C5 de 3,7 mm y salida de LIM_EN y LIM_FLT
fecha: 2026-12-07
estado: sustituida
modificada_por: [DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04, MCU-05]
---

# DEC-0036 · Cruce de VBUS bajo D-SO, puente C5 de 3,7 mm y salida de LIM_EN y LIM_FLT

## Contexto

En el tercer arranque del paso 3 de SPEC-0047 (parte `05-ing-diseno.md`) quedan tres problemas:

- **D-SO.** La banda D-SO tiene 7 pistas y va de U6 a la expansión, pasando por (113,4; 124,2–129,5). Separa J2 y C26 de la columna, así que VBUS tiene que cruzarla. El plan no prevé ese cruce.
- **C5.** El puente de VBUS bajo IS4 y VIN_SENSE no puede cumplir a la vez las dos condiciones de DEC-0030:
  - si mide ≤ 3 mm, sus vías quedan a 0,4 mm de las analógicas, dentro de su banda de 0,75;
  - para sacar las vías de la banda, mide ≈ 3,7 mm.
- **LIM_EN y LIM_FLT.** No tienen camino al norte. En x 170,5, entre L1 y C1, quedan 0,97 mm libres y hacen falta 1,05.

## Decisión

El usuario elige, el 2026-12-07:

- **D-SO.** VBUS cruza las 7 pistas con un solo puente de B.Cu de 0,6 × ≈ 4,5 mm, al sur de R18 y R19, en perpendicular y con vías de GND junto a él.
- **C5.** El puente mide ≤ 3,7 mm y sus vías quedan fuera de la banda de 0,75 mm de las analógicas.
- **LIM_EN y LIM_FLT.**
  - Primero se mueve C1 o L1 ≤ 1 mm para abrir el paso de x 170,5 en F.Cu. Ya lo permite la spec si no afecta al lazo caliente del buck ni a las separaciones; el movimiento se mide y va al parte.
  - Si no se puede, se aplica la propuesta del parte 05:
    - salida por B.Cu de ≈ 13 mm bajo VIN_PROT hasta (180; 112), que es la excepción larga de DEC-0030;
    - subida por F.Cu bajo U18;
    - dos puentes sobre IS3 (C13, x ≈ 180) de ≤ 3 mm, con las vías fuera de su banda.

## Consecuencias

- Modifica DEC-0022 (FAB-04) con el puente de D-SO.
- Modifica DEC-0030 con el puente C5 de ≤ 3,7 mm.
- La fila FAB-04 de VIGENTES cambia en consecuencia.
- El §4 del plan añade el cruce de D-SO y corrige C5.
