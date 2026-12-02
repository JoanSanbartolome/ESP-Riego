---
id: DEC-0024
titulo: U5 a 2,5 mm del borde, sin rieles
fecha: 2026-12-02
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0044]
requisitos: [MCU-02, FAB-02, FAB-07]
---

# DEC-0024 · U5 a 2,5 mm del borde, sin rieles

## Contexto

Los términos del montaje de JLCPCB piden 2,5 mm del cuerpo de cada pieza al borde (§2.3, `estudio-coste.md` §7). Con DEC-0016, U5 lleva el extremo de la antena al ras del borde lateral (regla A01). J2 ya sale del montaje (DEC-0021), así que solo queda U5 para la pregunta de los rieles (DEC-0019). El 2026-11-30 se consultaron tres opciones: Economic tal cual con una nota en el pedido, U5 2,5 mm hacia dentro o soldarlo a mano.

## Opciones consideradas

1. Economic tal cual, con una nota en el pedido: el riesgo de que JLCPCB añada rieles queda hasta la revisión DFM.
2. U5 2,5 mm hacia dentro: cumple §2.3 sin rieles. Inconvenientes:
   - se aparta de la HDG, que pide el punto de alimentación de la antena lo más cerca posible del borde (§1.4.7, p. 30);
   - la franja de 2,5 mm entre la antena y el borde queda sin cobre;
   - las piezas a la derecha de U5 tienen menos sitio.
3. Soldarlo a mano: el módulo tiene un EPAD, que no se suelda bien con soldador.

## Decisión

El usuario elige la 2 el 2026-12-02 («si U5 se puede mover un poco y no da problemas para la fabricación, hagámoslo»), con la b5 aprobada:

- El cuerpo de U5, con la antena, queda a 2,5–3,0 mm del borde lateral. La cifra de A01 pasa de 0–0,5 mm a 2,5–3,0 mm.
- La franja entre la antena y el borde va sin cobre en todas las capas, dentro del área de regla «Antena U5».
- Si al aplicarlo aparece un problema de fabricación, o una regla obligatoria que no se puede cumplir, se vuelve a consultar al usuario antes de cerrar.

## Consecuencias

- Se cierra la pregunta de los rieles por U5. Ninguna pieza montada por JLCPCB queda a menos de 2,5 mm del borde: J2 y J10 se sueldan a mano (DEC-0021, DEC-0018).
- MCU-02 («antena en el borde de la placa») se cumple con la antena a 2,5 mm. El apartamiento de la HDG se anota en `mcu.md` §3 y §14.
- Hay que actualizar `colocacion-reglas.csv` (A01 y las notas de A03 y A06), `mcu.md`, `estudio-coste.md` §7 y la regla de VIGENTES sobre el cuerpo a ≥ 2,5 mm del borde. Se aplica en el paso 2 de SPEC-0044, junto con b5.
