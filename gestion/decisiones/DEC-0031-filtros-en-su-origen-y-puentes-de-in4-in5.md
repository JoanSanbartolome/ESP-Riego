---
id: DEC-0031
titulo: Filtros de las analógicas en su origen y puentes de IN4/IN5 de 3,5 mm
fecha: 2026-12-04
estado: modificada
modificada_por: [DEC-0032, DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04, MCU-05, FAB-02]
---

# DEC-0031 · Filtros de las analógicas en su origen y puentes de IN4/IN5 de 3,5 mm

## Contexto

Al aplicar DEC-0029 en el paso 2 de SPEC-0047 (parte `02-ing-diseno.md`) aparecen dos problemas:

- **Filtros junto a U5.** Llevar R51–R55, C39–C43, C20 y C5 junto a U5, como pedía el plan, da 28 fallos obligatorios de N01 (≥ 1 mm entre piezas de bloques distintos) y 2 de N02. Al este de los pines 15–18 quedan unos 2,7 × 5,1 mm libres, y ahí no caben los tres filtros.
- **IN4 e IN5.** Los pines 8 y 9 quedan encerrados entre las analógicas de los pines 4–7 y el par USB. Su puente de B.Cu mide unos 3,2 mm, por encima de los 3 mm de DEC-0028.

## Opciones consideradas

- **Filtros:**
  - en su origen, dentro de su bloque;
  - una excepción a N01 para los filtros del ADC;
  - volver a colocación.
- **IN4/IN5:**
  - subir el límite a 3,5 mm solo para estas dos redes;
  - dos puentes de ≤ 3 mm por red.

## Decisión

El usuario elige, el 2026-12-04:

- **Filtros en su origen.** Cada RC de IS va junto a su resistencia de medida (R45–R49), dentro de su bloque. C20 y C5 van junto a su divisor. La pista larga hasta U5 sale ya filtrada, con baja impedancia. Sustituye a los movimientos de filtros de DEC-0029. Si en algún bloque no cabe, se para y se consulta.
- **IN4 e IN5:** un puente de B.Cu de ≤ 3,5 mm por red, en perpendicular, bajo el par USB y las analógicas. Las demás redes siguen con ≤ 3 mm.

## Consecuencias

- Modifica DEC-0028 (límite para IN4 e IN5) y DEC-0029 (destino de los filtros).
- C23/R16 y R33/R34 solo se mueven si el rutado lo necesita, dentro de DEC-0026 o de lo que dice el §0 del plan.
- El plan de rutado (§0, §2–§4) se corrige en el paso 2: caminos de las analógicas desde los filtros nuevos, con su margen medido con `rutado.py margen`, y los puentes de IN4 e IN5.
- La fila FAB-04 de VIGENTES cambia en consecuencia.
