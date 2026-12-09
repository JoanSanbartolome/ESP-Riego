---
id: SPEC-0048
titulo: Diagnóstico del rutado de señales y búsqueda de soluciones
fase: 4
estado: cerrada
responsable: ing-diseno
revisor: ing-validacion
rama: spec/SPEC-0048-diagnostico-del-rutado-de-senales
requisitos: [FAB-01, FAB-02, FAB-04, MCU-03, MCU-05]
depende_de: [SPEC-0047]
creada: 2026-12-07
cerrada: 2026-12-09
validacion: VAL-0048-01
---

# SPEC-0048 · Diagnóstico del rutado de señales y búsqueda de soluciones

## Objetivo

SPEC-0047 está en pausa técnica, con el paso 3 a medias. Esta spec explica por qué el rutado se atasca (paso 1) y, tras pasar la placa a 4 capas (DEC-0038), deja el plan para terminarlo, que el usuario aprueba una sola vez. Deja además lo necesario para rutar con la forma y el criterio de DEC-0037: el generador de pistas, `rutado.py estilo` y el inventario de lo que hay que corregir. No ruta `hardware/v2`.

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
- **Decisiones del rutado en vigor:** DEC-0038 (4 capas, L2 GND continuo y par USB a 90 Ω), en las filas de fabricación de VIGENTES. La fila FAB-04 de 2 capas (DEC-0022, DEC-0026 a DEC-0036) solo vale hasta que se apruebe el plan del paso 3, que la sustituye. Forma y criterio: DEC-0033 y DEC-0037, con `docs/diseno/guia-rutado.md` v1.
- **Tras el paso 1 (2026-12-08):** el usuario revisa el par USB y lo encuentra mal hecho (medidas del coordinador en DEC-0038, Contexto) y decide pasar a 4 capas (DEC-0038). El paso 3 deja de buscar soluciones en 2 capas.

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
    - **muestra:** sobre una copia de `hardware/v2` pasada a 4 capas (pila JLC04161H-7628 en el *stackup* de KiCad, In1.Cu como relleno de GND sin cortes; `rutado.py` y el generador aceptan In1.Cu e In2.Cu), el par USB y una analógica (IS1) regenerados con el generador:
      - el par USB cumple la fila del par de VIGENTES (DEC-0038): ancho y separación para 90 Ω ± 10 % con la calculadora de JLCPCB y un segundo método, con su fuente; igualación de ± 1 mm medida en las dos orientaciones de J2; talones ≤ 3,5 mm; R20/R21 donde están (moverlas es del paso 3);
      - 0 fallos de `estilo`; DRC sin errores nuevos; IS1 sin empeorar su margen (`margen`);
      - la guía pasa a v1.1: §3b (impedancia con L2) y lo que cambie con 4 capas en §2–§4, con su fuente;
      - imagen `rutado-estilo.png` de antes y después, que aprueba el usuario antes del paso 3.
    La prueba de `herramientas/pruebas/` la añade el coordinador; el agente da en el parte los casos que la herramienta tiene que detectar, uno por regla;
  - **paso 3, plan de 4 capas** (`rutado-diagnostico.md` §Plan, con imagen):
    - uso de L3 (In2.Cu) y B.Cu: qué redes van en cada una, y qué se hace con lo que hoy hay en B.Cu (plano de GND, BUS_24V bajo los BTT, cobre de U4) y con los rellenos de SPEC-0046, sin bajar anchos ni el cobre de disipación (`rutado.py cobre`);
    - las reglas que sustituyen a la fila FAB-04 de 2 capas (puentes, D4, banda de 0,75, B.Cu de más de 10 mm, autopista), argumentadas con la guía; la fila de `restricciones.csv` y las reglas del `.kicad_dru` propuestas, y las clases de red;
    - cada cuello de botella del §3 (C1–C11), con cómo queda: resuelto, y por qué capa, o lo que sigue pidiendo;
    - la colocación de R20 y R21 a paso del par, alineadas con U5-13/14, si hace falta, y cualquier otro movimiento de pieza, con imagen (la colocación la aprueba el usuario);
    - una prueba de Freerouting en 4 capas sobre la copia del paso 2, con las capas del plan, para medir lo que queda sin rutar;
    - lo que cambia en las herramientas de `herramientas/kicad/` y en `verificar.py`;
    - el coste: presupuesto de JLCPCB de 2 y de 4 capas (5 y 50 uds), y si el control de impedancia tiene cargo;
    - el orden de trabajo de SPEC-0047 al reanudarse (pila, reglas, corrección de forma, par USB, rutado pendiente) y los arranques que hacen falta.
  - Una herramienta en `herramientas/kicad/`, si el diagnóstico la necesita y se va a repetir: capacidad de pasillos sobre la placa rutada. Se integra en `rutado.py` o en `colocacion.py evaluar` (N02). Hecha en el paso 1 (`rutado.py pasillos`).
- Excluye:
  - escribir en `hardware/v2`: se trabaja sobre copias. El paso a 4 capas, la corrección de forma y el rutado con el generador los hace SPEC-0047 al reanudarse;
  - decidir: las alternativas van al usuario;
  - cambiar requisitos o DEC; las propuestas van a PENDIENTE.

## Entradas

- `gestion/specs/SPEC-0047-…md` entera y sus partes 01–06 (`gestion/logs/SPEC-0047/`).
- `gestion/decisiones/VIGENTES.md`: filas de fabricación, colocación y MCU.
- `gestion/decisiones/DEC-0038-placa-de-4-capas-y-par-usb.md` entera: su Contexto da las medidas del par USB actual.
- `docs/diseno/rutado-diagnostico.md` (paso 1) para los pasos 2 y 3.
- `docs/diseno/rutado-plan.md` (§3–§5) y `docs/diseno/rutado/*.json`.
- `hardware/v2` en el estado del commit 1bf0ab1 de la rama de SPEC-0047.
- `docs/diseno/restricciones.csv`, el `.kicad_dru` y `herramientas/kicad/README.md` (`rutado.py`, `colocacion.py evaluar`).
- `docs/diseno/guia-rutado.md` v1 entera (DEC-0037) y `gestion/checklists/layout.md` v12, «Señales». Si hace falta más detalle, las fuentes de la guía. El libro solo en las páginas que cite la guía.

## Entregables

- Paso 1: `docs/diseno/rutado-diagnostico.md` y `rutado-diagnostico.png`; parte `01`.
- Paso 2: el generador y `rutado.py estilo` en `rutado.py` y el README; `rutado-diagnostico.md` §Forma; `rutado-estilo.png` y los JSON de la muestra en `docs/diseno/rutado/`; parte `02`, con los casos de prueba.
- Paso 3: `rutado-diagnostico.md` §Plan, con su imagen; parte `03`.

## Criterios de aceptación

- [ ] Cada pasillo del mapa tiene su capacidad y su demanda, con números; cada cruce pendiente de los partes 04–06 está explicado.
- [ ] El resultado de Freerouting está medido: redes rutadas y redes sin rutar, con el comando y la copia usados.
- [ ] El plan de 4 capas cubre todas las redes que faltan (pasos 3 y 4 de SPEC-0047) y cada cuello C1–C11, dice qué filas de VIGENTES sustituye y da el recuento de Freerouting en 4 capas.
- [ ] El generador y `rutado.py estilo` existen, con su entrada en el README; `estilo` detecta un caso de cada regla (F1–F7, F10).
- [ ] El inventario de forma de `hardware/v2` está medido con `estilo`, por red, capa y regla.
- [ ] La muestra, en 4 capas, cumple `estilo` con 0 fallos; el par USB cumple la fila del par de VIGENTES (90 Ω con dos métodos, ± 1 mm en las dos orientaciones, talones ≤ 3,5 mm) e IS1 no empeora su margen ni el DRC; el usuario aprueba `rutado-estilo.png` antes del paso 3.
- [ ] El plan incluye la corrección de forma del inventario y cita la sección de la guía en cada regla que propone.
- [ ] `hardware/v2` queda sin cambios.

## Plan de validación

Ligero. Se reproducen por muestreo 3 capacidades de pasillo y el recuento de Freerouting (2 y 4 capas). Además, `rutado.py estilo` sobre la muestra (0 fallos) y sobre `hardware/v2` (el recuento del inventario), la impedancia del par USB con un tercer cálculo, la igualación en las dos orientaciones, 2 reglas del plan frente a la guía y el cambio de FAB-01 en `docs/02` (v0.12).

## Registro

| Fecha | Agente | Acción | Referencia | Tokens | Acciones | Min |
|---|---|---|---|---|---|---|
| 2026-12-07 | coordinador | Crea la spec (propuesta) | | | | |
| 2026-12-07 | coordinador | Abre la spec, con la rama desde la de SPEC-0047 (placa en 1bf0ab1), por decisión del usuario |  |  |  |  |
| 2026-12-07 | coordinador | El usuario fija la forma y el criterio del rutado (DEC-0037, `guia-rutado.md` v1, checklist de layout v12). Se añade el paso 2 (generador, `rutado.py estilo`, inventario y muestra) y las soluciones pasan al paso 3. El paso 1 en curso no cambia |  |  |  |  |
| 2026-12-07 | coordinador | El arranque del paso 1 de las 17:52 se paró sin entregar; nuevo encargo (cortado por el límite de la API y reanudado el 2026-12-08) |  |  |  |  |
| 2026-12-08 | ing-diseno | paso 1: diagnóstico de pasillos (53 cortes, 11 cuellos) y Freerouting; rutado.py pasillos | 01-ing-diseno | 81882 | 119 | 37 |
| 2026-12-08 | coordinador | El usuario revisa el par USB y decide pasar a 4 capas (DEC-0038): FAB-01 en `docs/02` v0.12, filas de VIGENTES, paso 2 con la muestra en 4 capas y paso 3 como plan de 4 capas |  |  |  |  |
| 2026-12-08 | ing-diseno | paso 2: generador, rutado.py estilo y capas4; inventario de forma (301 fallos) y muestra USB/IS1 en 4 capas | 02-ing-diseno | 185759 | 149 | 68 |
| 2026-12-08 | coordinador | El usuario aprueba la muestra del paso 2 (`rutado-estilo.png`) y decide (DEC-0038, «Tras SPEC-0048, paso 2»): ± 1 mm en las dos orientaciones en lugar de uniones iguales en J2, excepción de F3 en la vuelta de D+ y corte de L2 bajo la isla del SHT40. La calculadora de JLCPCB queda para el usuario |  |  |  |  |
| 2026-12-09 | ing-diseno | paso 3: plan de 4 capas (L3 de señal, reglas, C1–C11, movimientos, Freerouting 6 de 185) | 03-ing-diseno | 325358 | 112 | 39 |
| 2026-12-09 | coordinador | El usuario aprueba el plan de 4 capas (`rutado-diagnostico.md` §8, `rutado-plan4.png`) y los movimientos de R20, R21, R33 y C39 (§8.6). Pendientes: DEC que adopte el plan, checklist de layout, SPEC-0047 al día y validación |  |  |  |  |
| 2026-12-09 | coordinador | DEC-0039 adopta el plan de 4 capas y sustituye la fila FAB-04 de 2 capas en VIGENTES (DEC-0022, -0028, -0030, -0032, -0034–0036 sustituidas; DEC-0027 y DEC-0031 modificadas); checklist `layout.md` v13. Tercer cálculo del par USB, con BetterSPICE 1.1.0 (`bspice tline-calc`, Kirschning-Jansen, sin máscara): 94,0 Ω (W 0,28–0,32: 98,8–89,5 a paso 0,5; εr 4,2–4,6: 95,8–92,4) |  |  |  |  |
| 2026-12-09 | coordinador | El usuario decide el cierre: con la validación aprobada, la rama de SPEC-0048 pasa a la de SPEC-0047 (avance rápido) y no a main; entra en main con el merge de SPEC-0047, para no llevar a main su rutado a medias sin validar |  |  |  |  |
| 2026-12-09 | ing-validacion | VAL-0048-01 — APROBADO_CON_OBSERVACIONES | VAL-0048-01 | 265644 | 109 | 21 |
| 2026-12-09 | coordinador | Cierra la spec; la rama pasa a la de SPEC-0047 (avance rápido), no a main, por decisión del usuario | VAL-0048-01 (APROBADO_CON_OBSERVACIONES) |  |  |  |
