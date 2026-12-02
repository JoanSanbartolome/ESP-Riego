---
id: SPEC-0043
titulo: Requisitos de la v3.0 con 5 salidas
fase: 4
estado: cerrada
responsable: coordinador
revisor: ing-validacion
rama: spec/SPEC-0043-requisitos-de-la-v3-0-con
requisitos: [REL-01, REL-05, REL-06, REL-09, EXP-03, FAB-07, ALI-12]
depende_de: []
creada: 2026-12-02
cerrada: 2026-12-02
validacion: VAL-0043-01
---

# SPEC-0043 · Requisitos de la v3.0 con 5 salidas

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

`docs/02` y `docs/03` describen la v3.0 de 5 salidas que decide DEC-0023, sin contradicciones con el resto de requisitos, antes de cambiar el diseño.

## Alcance

- Incluye (coordinador):
  - `docs/02`: §1, §2 y §3 (6 → 5 salidas y pulsadores); REL-01, REL-05, REL-06, REL-09 (canales 1–3 arriba y 4–5 abajo), EXP-03 (5 pulsadores), FAB-07 (6 polos en el borde superior y 4 en el inferior), ALI-12; §6 (criterios que citan 6 canales, y el reparto de la prueba térmica con 3,5 A entre 5 canales); D1 y D4 de §7; §9 y §10 (v0.11).
  - `docs/03`: la v3.0 en el plan de la fase 4.
- Excluye: ALI-13 y la entrada de alimentación (DEC-0023); `docs/diseno/`, el esquema y la PCB (spec siguiente).

## Entradas

- `gestion/decisiones/DEC-0023-v3-cinco-salidas.md` y `VIGENTES.md`.
- `docs/02-especificaciones-v2.md` y `docs/03-plan-de-diseno.md`.

## Entregables

- `docs/02-especificaciones-v2.md` (v0.11) y `docs/03-plan-de-diseno.md`.

## Criterios de aceptación

- [ ] Ningún requisito, criterio de §6 ni decisión de §7 de `docs/02` pide 6 salidas o 6 pulsadores, salvo en el historial y en §9 como texto anterior.
- [ ] REL-09 y FAB-07 son coherentes entre sí y con la colocación (canales 4–5 y la entrada y la expansión en el borde inferior).
- [ ] La prueba térmica de §6 reparte 3,5 A entre los 5 canales con al menos dos a la carga máxima de REL-05.
- [ ] ALI-13 y las cifras de la entrada no cambian.
- [ ] `docs/02` §9 y §10 recogen la v0.11 con DEC-0023.

## Plan de validación

Nivel **ligero** (texto de requisitos; DEC-0005), con `model: sonnet`.

- Se reproduce: búsqueda de «6» y «seis» en `docs/02`, con cada aparición justificada; coherencia de REL-09, FAB-07 y EXP-03 con DEC-0023.
- Por muestreo: `docs/03` y la nota del historial.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-02 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-02 | coordinador | Abre la spec |  |  |  |  |
| 2026-12-02 | ing-validacion | VAL-0043-01 — APROBADO_CON_OBSERVACIONES | VAL-0043-01 | 125459 | 28 | 4 |
| 2026-12-02 | coordinador | Corrige VAL-0043-01-01 a 04 (VIGENTES l. 33; docs/03 l. 34, 57, 66 y 74); 05 pasa a la spec siguiente | VAL-0043-01 | | | |
| 2026-12-02 | coordinador | Cierra la spec | VAL-0043-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
