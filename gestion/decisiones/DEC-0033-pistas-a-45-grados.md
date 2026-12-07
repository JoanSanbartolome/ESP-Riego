---
id: DEC-0033
titulo: Pistas con esquinas a 45°, sin ángulos de 90° ni agudos
fecha: 2026-12-07
estado: modificada
modificada_por: [DEC-0037]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-02]
---

# DEC-0033 · Pistas con esquinas a 45°, sin ángulos de 90° ni agudos

## Contexto

Al aprobar la colocación del paso 2 de SPEC-0047 (`rutado-colocacion.png`), el usuario pide que el rutado no tenga ángulos de 90° sino de 45°. El rutado de potencia de SPEC-0046 tiene 21 esquinas de 90° o menos. Son pistas de VIN_PROT, Q1_G, +5V, +5V_BUCK, GND, U2_BOOT y OUT de los canales 1–3; el recuento se hizo en `hardware/v2` el 2026-12-07.

## Decisión

El usuario decide, el 2026-12-07:

- Toda pista cambia de dirección con esquinas de 45°, o con un arco.
- No hay esquinas de 90° ni ángulos agudos entre dos tramos consecutivos de la misma pista, en ninguna capa.
- Las salidas de pad siguen la misma regla desde el primer tramo.

## Consecuencias

- Se aplica a todo el rutado nuevo de SPEC-0047.
- Las 21 esquinas de SPEC-0046 se achaflanan en SPEC-0047, sin bajar ningún ancho, ninguna separación ni el cobre de su tabla.
- Se comprueba con una herramienta de `herramientas/kicad/`, que usan igual el autor y la validación.
- Pasa a VIGENTES como regla de fabricación.
