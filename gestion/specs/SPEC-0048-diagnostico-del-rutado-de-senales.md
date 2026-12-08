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

SPEC-0047 está en pausa técnica, con el paso 3 a medias. Esta spec explica por qué el rutado se atasca y propone un camino para terminarlo, con alternativas evaluadas y medidas para que el usuario elija una sola vez. Deja además lo necesario para rutar con la forma y el criterio de DEC-0037: el generador de pistas, `rutado.py estilo` y el inventario de lo que hay que corregir. No ruta `hardware/v2`.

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
  6. **Forma (DEC-0037).** El agente escribe cada vértice a mano en el JSON de `rutado.py aplicar`, sin router y sin regla de forma. Por eso hay chaflanes de 0,2–0,35 mm que parecen esquinas recortadas, escalones de décimas, D− separado de D+ con un desvío a mitad del par, ángulos libres junto a U5, vías pegadas a pads y vértices fuera de rejilla.
  7. **Reglas cerradas.** Cada cruce nuevo ha pedido un límite fijo nuevo: ≤ 3, 3,5, 3,6 y 3,7 mm, y ahora harían falta 4,2. El usuario pide criterios con fuente para decidir sin consultar cada caso (DEC-0037, `docs/diseno/guia-rutado.md`).
- **Decisiones del rutado en vigor:** DEC-0022 (FAB-04), DEC-0026 y de DEC-0027 a DEC-0036, en la fila FAB-04 de VIGENTES. Forma y criterio: DEC-0033 y DEC-0037, con `docs/diseno/guia-rutado.md` v1.

## Alcance

- Incluye (un paso por arranque de `ing-diseno`):
  - **paso 1, diagnóstico** (`docs/diseno/rutado-diagnostico.md`):
    - mapa de los pasillos de toda la placa, con su capacidad medida (carriles que caben con el ancho y la separación de cada clase) y su demanda (redes de los pasos 3 y 4 que lo necesitan), sobre la placa de SPEC-0047;
    - lista de los cuellos de botella, con su causa: pieza, relleno de SPEC-0046, regla o decisión;
    - una prueba de factibilidad con Freerouting (MCP `export_dsn` / `autoroute`) sobre una copia, solo para medir cuántas redes no se pueden rutar con la colocación actual. No es el rutado final.
  - **paso 2, herramientas de forma (DEC-0037),** en `herramientas/kicad/rutado.py`, con su entrada en el README:
    - **generador:** dibuja las pistas de una red, o de un par o un bus a paso constante, a partir del pad de origen, el de destino (o una vía) y puntos de paso. Cumple la guía §1: salida por el eje del pad, giros de 45° con tramo mínimo, giros concéntricos y rejilla de 0,025 mm. Para un par, igualación con serpentina en el extremo que se indique (guía §3b). Escribe el JSON de `rutado.py aplicar`, así que el flujo de SPEC-0047 sigue igual;
    - **`rutado.py estilo`:** comprueba F1–F7 y F10 de la guía por red y capa, sobre una copia, con código 1 si falla algo. Incluye lo de `angulos`;
    - **inventario de forma de `hardware/v2`:** fallos de `estilo` por red, capa y regla, en `rutado-diagnostico.md` §Forma. Separa lo de SPEC-0046 (potencia) de lo de SPEC-0047;
    - **muestra:** sobre una copia, el par USB y una analógica (IS1) regenerados con el generador, con 0 fallos de `estilo` y los mismos márgenes (`margen`), igualación (± 1 mm) y DRC. Imagen `rutado-estilo.png` de antes y después, que aprueba el usuario antes del paso 3.
    La prueba de `herramientas/pruebas/` la añade el coordinador; el agente da en el parte los casos que la herramienta tiene que detectar, uno por regla;
  - **paso 3, soluciones:** de 2 a 4 alternativas completas, cada una con su coste (piezas que se mueven, B.Cu nuevo, cobre que pierden U4/U7/U10, reglas o DEC que cambian, pasos y arranques que hacen falta) y una imagen. Entre ellas:
    - replanificar la zona J2–U6–U5 con movimientos pequeños;
    - recolocar los bloques que estorban (DEC-0026 o más), reabriendo la colocación;
    - rehacer rellenos o ramas de SPEC-0046 sin bajar anchos ni cobre;
    - y, solo como referencia, el coste de pasar a 4 capas.
    En todas ellas:
    - el coste incluye la corrección de forma del inventario y el par USB rehecho con el generador;
    - cada cruce y cada puente se argumentan con la guía §3.2 y §4: qué red salta, la reflexión estimada y cómo se cierra el retorno;
    - una alternativa, o una variante común a todas, sustituye los límites por cruce de la fila FAB-04 de VIGENTES por el criterio de la guía, con lo que cambiaría y su riesgo. Decide el usuario.
  - Una herramienta en `herramientas/kicad/`, si el diagnóstico la necesita y se va a repetir: capacidad de pasillos sobre la placa rutada. Se integra en `rutado.py` o en `colocacion.py evaluar` (N02).
- Excluye:
  - escribir en `hardware/v2`: se trabaja sobre copias. La corrección de forma y el rutado con el generador los hace SPEC-0047 al reanudarse;
  - decidir: las alternativas van al usuario;
  - cambiar requisitos o DEC; las propuestas van a PENDIENTE.

## Entradas

- `gestion/specs/SPEC-0047-…md` entera y sus partes 01–06 (`gestion/logs/SPEC-0047/`).
- `gestion/decisiones/VIGENTES.md`: filas de fabricación, colocación y MCU.
- `docs/diseno/rutado-plan.md` (§3–§5) y `docs/diseno/rutado/*.json`.
- `hardware/v2` en el estado del commit 1bf0ab1 de la rama de SPEC-0047.
- `docs/diseno/restricciones.csv`, el `.kicad_dru` y `herramientas/kicad/README.md` (`rutado.py`, `colocacion.py evaluar`).
- `docs/diseno/guia-rutado.md` v1 entera (DEC-0037) y `gestion/checklists/layout.md` v12, «Señales». Si hace falta más detalle, las fuentes de la guía. El libro solo en las páginas que cite la guía.

## Entregables

- Paso 1: `docs/diseno/rutado-diagnostico.md` y `rutado-diagnostico.png`; parte `01`.
- Paso 2: el generador y `rutado.py estilo` en `rutado.py` y el README; `rutado-diagnostico.md` §Forma; `rutado-estilo.png` y los JSON de la muestra en `docs/diseno/rutado/`; parte `02`, con los casos de prueba.
- Paso 3: `rutado-diagnostico.md` §Soluciones, con una imagen por alternativa; parte `03`.

## Criterios de aceptación

- [ ] Cada pasillo del mapa tiene su capacidad y su demanda, con números; cada cruce pendiente de los partes 04–06 está explicado.
- [ ] El resultado de Freerouting está medido: redes rutadas y redes sin rutar, con el comando y la copia usados.
- [ ] Cada alternativa cubre todas las redes que faltan (pasos 3 y 4), no solo las de J2–U5, y dice qué DEC cambian.
- [ ] El generador y `rutado.py estilo` existen, con su entrada en el README; `estilo` detecta un caso de cada regla (F1–F7, F10).
- [ ] El inventario de forma de `hardware/v2` está medido con `estilo`, por red, capa y regla.
- [ ] La muestra (par USB e IS1) cumple `estilo` con 0 fallos, sin empeorar el margen, la igualación ni el DRC; el usuario aprueba `rutado-estilo.png` antes del paso 3.
- [ ] Cada alternativa incluye la corrección de forma y cita la sección de la guía en cada cruce que decide.
- [ ] `hardware/v2` queda sin cambios.

## Plan de validación

Ligero. Se reproducen por muestreo 3 capacidades de pasillo y el recuento de Freerouting. Además, `rutado.py estilo` sobre la muestra (0 fallos) y sobre `hardware/v2` (el recuento del inventario), y 2 cruces de una alternativa frente a la guía §3.2 y §4.

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-07 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-07 | coordinador | Abre la spec, con la rama desde la de SPEC-0047 (placa en 1bf0ab1), por decisión del usuario |  |  |  |  |
| 2026-12-07 | coordinador | El usuario fija la forma y el criterio del rutado (DEC-0037, `guia-rutado.md` v1, checklist de layout v12). Se añade el paso 2 (generador, `rutado.py estilo`, inventario y muestra) y las soluciones pasan al paso 3. El paso 1 en curso no cambia |  |  |  |  |
| 2026-12-08 | ing-diseno | paso 1: diagnóstico de pasillos (53 cortes, 11 cuellos) y Freerouting; rutado.py pasillos | 01-ing-diseno | 81882 | 119 | 37 |
