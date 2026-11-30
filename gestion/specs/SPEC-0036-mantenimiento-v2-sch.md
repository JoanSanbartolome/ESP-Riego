---
id: SPEC-0036
titulo: Mantenimiento del esquema v2.0-sch
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0036-mantenimiento-v2-sch
requisitos: [FAB-05, KIC-06, ALI-13]
depende_de: []
creada: 2026-11-19
cerrada: 2026-11-30
validacion: VAL-0036-01
---

# SPEC-0036 · Mantenimiento del esquema v2.0-sch

<!-- Objetivo, restricciones y criterios: sin pasos ni números de línea. Unas 60 líneas. Una spec de bloque o de hito de layout lleva sus pasos en «Alcance». -->

## Objetivo

Las observaciones de VAL-0032-01 quedan cerradas antes del pedido de fabricación: U1 tiene una alternativa con stock, la raíz da la cifra correcta de BUS_24V y `hoja.py extraer` + `generar` reproduce la raíz.

## Alcance

- Incluye (paso 1, `ing-diseno`; una línea por observación):
  - VAL-0032-01-01 (M): **TPS26632RGET** (C2862529) pasa a ser la alternativa de U1, en lugar de TPS26633RGER: el mismo silicio en bobina de 250 (`estudio-coste.md` §8.9); el usuario la elige el 2026-11-27. Stock, precio y fecha de U1 y de la alternativa con `jlc.py`, en `alimentacion.md` §7 y §1, la ficha `TPS2663.md` y `bloque-alimentacion.md`. TPS26633RGER y TPS26631RGER quedan como alternativas descartadas, con el motivo.
  - VAL-0032-01-02 (B): el texto junto a BUS_24V en la raíz dice «24 V tras U1, ≤ 4,57 A (ALI-13)».
  - VAL-0032-01-03 (B): `hoja.py extraer` lee el `justify` de los textos, y el README de `herramientas/kicad` lo dice. Una prueba de ida y vuelta de la raíz (`extraer` + `generar`) compara el archivo sin UUID; el agente la deja en la carpeta temporal y el coordinador la añade a `herramientas/pruebas/test_kicad.py`.
- Excluye:
  - el layout y la PCB (la huella de U1 no cambia);
  - cambiar la pieza principal de U1, el símbolo, la huella o los campos del esquema;
  - reservar stock en JLCPCB (fase 5, antes del pedido);
  - la casilla de `docs/03-plan-de-diseno.md`, que la marca el coordinador.

## Entradas

- `gestion/informes/VAL-0032-01.md`, hallazgos 01, 02 y 03.
- `docs/diseno/estudio-coste.md` §8.9.
- `docs/diseno/alimentacion.md` §1, §3.13 y §7; `hardware/componentes/TPS2663.md` y `bloque-alimentacion.md`.
- Datasheet de TI SLVSE94G: información de pedido (*Package Option Addendum*) de TPS26632RGER y RGET.
- `herramientas/kicad/README.md` (`hoja.py`, `jlc.py`) y `herramientas/pruebas/test_kicad.py`, `test_raiz`.

## Entregables

- `alimentacion.md`, `TPS2663.md` y `bloque-alimentacion.md` al día.
- Raíz `hardware/v2/esp-riego.kicad_sch` con el texto nuevo.
- `herramientas/kicad/hoja.py` y su README.
- Prueba de ida y vuelta, con la ruta en el parte.
- Parte `01-ing-diseno.md`.

## Criterios de aceptación

- [ ] La alternativa de U1 es TPS26632RGET: misma pieza de TI salvo el embalaje, según la página del datasheet que se cita; stock, precio y fecha de `jlc.py` en §7.
- [ ] Ningún documento de `docs/diseno/` ni de `hardware/componentes/` cita TPS26633RGER como alternativa vigente.
- [ ] El texto de la raíz dice «24 V tras U1, ≤ 4,57 A (ALI-13)», y no queda «5,1 A» junto a BUS_24V.
- [ ] `extraer` + `generar` de la raíz da el mismo archivo salvo las UUID; la prueba falla si `extraer` deja de leer `justify`.
- [ ] `python -m unittest` de `herramientas/pruebas/test_kicad.py` pasa con la prueba añadida.
- [ ] `verificar.py hardware/v2`: ERC 0, DRC 0 (sin conectar, aparte) y paridad 0.

## Plan de validación

Nivel **completo** (pieza alternativa y esquema; DEC-0005), con poco alcance.

- Se reproduce de forma independiente: que RGET y RGER son el mismo dispositivo (datasheet de TI); la ida y vuelta de la raíz con `diff` sin UUID; que la prueba falla al quitar la lectura de `justify`.
- Por muestreo: stock y precio de C2862529 y C1850278; el texto de la raíz en su imagen.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-11-19 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-11-27 | coordinador | Abre la spec |  |  |  |  |
| 2026-11-30 | ing-diseno | U1 con TPS26632RGET de alternativa, cifra de BUS_24V en la raíz y justify en hoja.py extraer | 01-ing-diseno | 164127 | 73 | 25 |
| 2026-11-30 | ing-validacion | VAL-0036-01 — APROBADO_CON_OBSERVACIONES | VAL-0036-01 | 148020 | 57 | 10 |
| 2026-11-30 | coordinador | Cierra la spec | VAL-0036-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
