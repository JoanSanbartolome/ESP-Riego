---
id: DEC-0032
titulo: Puentes de IN2–IN5 de 3,6 mm y ramales de IS1/IS2 sobre BUS_24V
fecha: 2026-12-07
estado: sustituida
modificada_por: [DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04, AMB-02]
---

# DEC-0032 · Puentes de IN2–IN5 de 3,6 mm y ramales de IS1/IS2 sobre BUS_24V

## Contexto

Al aplicar DEC-0031 en el paso 2 de SPEC-0047 (parte `02-ing-diseno.md`; `rutado-plan.md` v0.2, §2 y §3) quedan dos problemas:

- **R33 (pull-down de IN2)** ocupa el carril de IS1–IS3 junto a los pines 15–18 de U5. R33.1 (IN2) y R34.1 (IN3) quedan al sur de la banda IS, y sus pines (20 y 21) al norte. Reapilar la columna da N01 a 0,8 mm con SW3, un N02 nuevo y deja U7 en 324/330 mm².
- **Ramales de IS1 e IS2**, de R45/R46 a su filtro (7,9 mm): van sobre «B BUS arriba» (BUS_24V), no sobre GND. Llevarlos a GND deja U7 en 322–328/330 mm².

## Opciones consideradas

- **R33/R34:**
  - puentes de B.Cu de 3,3–3,6 mm para IN2 e IN3;
  - reapilar la columna;
  - volver a colocación.
- **Ramales:**
  - aceptarlos sobre BUS_24V;
  - llevarlos a GND y compensar el cobre de U7.

## Decisión

El usuario elige, el 2026-12-07:

- **IN2–IN5:** cruzan la banda IS, el par USB y las analógicas con un puente de B.Cu de ≤ 3,6 mm por red, en perpendicular. Son señales digitales lentas. R33 y R34 no se mueven. Sustituye al límite de 3,5 mm de DEC-0031 para IN4 e IN5.
- **Ramales de IS1 e IS2:** van en F.Cu sobre BUS_24V de B.Cu, solo en el tramo de R45/R46 a R51/C39 y R52/C40, de unos 8 mm. BUS_24V es continua y está desacoplada a GND junto a cada BTT. Es una excepción a FAB-04 limitada a esos dos ramales.

## Consecuencias

- Modifica DEC-0031 (límite de IN4/IN5) y DEC-0022 (FAB-04, ramales de IS1/IS2).
- La fila FAB-04 de VIGENTES cambia en consecuencia.
- El plan de rutado (§2–§4) recoge los puentes de IN2/IN3 y los ramales.
- La validación los comprueba frente a esta lista.
