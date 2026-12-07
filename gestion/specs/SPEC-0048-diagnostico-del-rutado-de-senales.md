---
id: SPEC-0048
titulo: Diagnóstico del rutado de señales y búsqueda de soluciones
fase: 4
estado: abierta
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0048-diagnostico-del-rutado-de-senales
requisitos: [FAB-02, FAB-04, MCU-05]
depende_de: [SPEC-0047]
creada: 2026-12-07
cerrada:
validacion:
---

# SPEC-0048 · Diagnóstico del rutado de señales y búsqueda de soluciones

## Objetivo

SPEC-0047 está en pausa técnica, con el paso 3 a medias. Esta spec explica por qué el rutado se atasca y propone un camino para terminarlo, con alternativas evaluadas y medidas para que el usuario elija una sola vez. No ruta `hardware/v2`.

## Contexto: lo que ha pasado en SPEC-0047

- **Avance por arranque.** El número de conexiones sin rutar ha bajado así: 197 → 185 → 175 → 174. El paso 3 ha necesitado 5 arranques y unos 1,75 M de tokens en total, y el paso 4 está sin empezar.
- **Cruces que el plan (paso 1) no previó.** Cada uno ha necesitado una decisión del usuario:
  - el abanico de J2, con un paso de 0,5 mm frente a la regla USB, y VBUS bajo el par (DEC-0034);
  - EN_BUCK y U2_FB frente a +5V_BUCK, y U1_ILIM frente a U1_DVDT (DEC-0034);
  - VBUS en el pasillo de +5V sobre «B +3V3 U4», y R9.2 encerrado por VIN_PROT (DEC-0035);
  - la banda D-SO cortada por VBUS, y luego también por CC1 y CC2 (DEC-0036, que ya no basta);
  - el puente C5, donde D4 pide ≤ 3 mm y vías fuera de la banda de 0,75 mm, y las dos cosas no caben a la vez: 3,7 mm (DEC-0036), y ahora harían falta ≈ 4,2 para IN4 e IN5;
  - LIM_EN y LIM_FLT sin salida al norte, porque los cierran los rellenos de SPEC-0046 y no las piezas;
  - LIM en U5, con R6 al norte del par y los carriles de D-N sin hueco.
- **Patrones.**
  1. El plan se hizo sobre la topología de los *airwires* sin medir la capacidad real de los pasillos. No contó la potencia ni los rellenos ya rutados en SPEC-0046.
  2. Cada decisión puntual abre cruces nuevos: DEC-0034 → 0035 → 0036.
  3. Algunas reglas de FAB-04 chocan entre sí en la geometría real (D4 frente a la banda de margen).
  4. Las herramientas se han ido añadiendo sobre la marcha (`angulos`, `quitar`, y el error de agujeros de `margen`) y no hay ninguna que diga si un pasillo cabe antes de rutar.
  5. Proceso: un arranque cayó por un error de red, un parte salió con 51 líneas y la memoria del agente pasó de 120 líneas.
- **Decisiones del rutado en vigor:** DEC-0022 (FAB-04), DEC-0026 y de DEC-0027 a DEC-0036, en la fila FAB-04 de VIGENTES.

## Alcance

- Incluye (un paso por arranque de `ing-diseno`):
  - **paso 1, diagnóstico** (`docs/diseno/rutado-diagnostico.md`):
    - mapa de los pasillos de toda la placa, con su capacidad medida (carriles que caben con el ancho y la separación de cada clase) y su demanda (redes de los pasos 3 y 4 que lo necesitan), sobre la placa de SPEC-0047;
    - lista de los cuellos de botella, con su causa: pieza, relleno de SPEC-0046, regla o decisión;
    - una prueba de factibilidad con Freerouting (MCP `export_dsn` / `autoroute`) sobre una copia, solo para medir cuántas redes no se pueden rutar con la colocación actual. No es el rutado final.
  - **paso 2, soluciones:** de 2 a 4 alternativas completas, cada una con su coste (piezas que se mueven, B.Cu nuevo, cobre que pierden U4/U7/U10, reglas o DEC que cambian, pasos y arranques que hacen falta) y una imagen. Entre ellas:
    - replanificar la zona J2–U6–U5 con movimientos pequeños;
    - recolocar los bloques que estorban (DEC-0026 o más), reabriendo la colocación;
    - rehacer rellenos o ramas de SPEC-0046 sin bajar anchos ni cobre;
    - y, solo como referencia, el coste de pasar a 4 capas.
  - Una herramienta en `herramientas/kicad/`, si el diagnóstico la necesita y se va a repetir: capacidad de pasillos sobre la placa rutada. Se integra en `rutado.py` o en `colocacion.py evaluar` (N02).
- Excluye:
  - escribir en `hardware/v2`: se trabaja sobre copias;
  - decidir: las alternativas van al usuario;
  - cambiar requisitos o DEC; las propuestas van a PENDIENTE.

## Entradas

- `gestion/specs/SPEC-0047-…md` entera y sus partes 01–06 (`gestion/logs/SPEC-0047/`).
- `gestion/decisiones/VIGENTES.md`: filas de fabricación, colocación y MCU.
- `docs/diseno/rutado-plan.md` (§3–§5) y `docs/diseno/rutado/*.json`.
- `hardware/v2` en el estado del commit 1bf0ab1 de la rama de SPEC-0047.
- `docs/diseno/restricciones.csv`, el `.kicad_dru` y `herramientas/kicad/README.md` (`rutado.py`, `colocacion.py evaluar`).

## Entregables

- Paso 1: `docs/diseno/rutado-diagnostico.md` y `rutado-diagnostico.png`; parte `01`.
- Paso 2: `rutado-diagnostico.md` §Soluciones, con una imagen por alternativa; parte `02`.

## Criterios de aceptación

- [ ] Cada pasillo del mapa tiene su capacidad y su demanda, con números; cada cruce pendiente de los partes 04–06 está explicado.
- [ ] El resultado de Freerouting está medido: redes rutadas y redes sin rutar, con el comando y la copia usados.
- [ ] Cada alternativa cubre todas las redes que faltan (pasos 3 y 4), no solo las de J2–U5, y dice qué DEC cambian.
- [ ] `hardware/v2` queda sin cambios.

## Plan de validación

Ligero. Se reproducen por muestreo 3 capacidades de pasillo y el recuento de Freerouting.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-07 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-07 | coordinador | Abre la spec, con la rama desde la de SPEC-0047 (placa en 1bf0ab1), por decisión del usuario |  |  |  |  |
