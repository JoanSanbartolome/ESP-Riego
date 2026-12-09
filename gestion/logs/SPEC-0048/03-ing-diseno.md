---
spec: SPEC-0048
agente: ing-diseno
n: 03
fecha: 2026-12-09
estado: completado
---

# SPEC-0048 · 03 · ing-diseno

## Hecho

- `docs/diseno/rutado-diagnostico.md` §8 (v0.3): plan de 4 capas. Uso de capas (L3 = señal, B.Cu sin cambios), anchos de L3 por IPC-2221 interior, reglas que sustituyen a la fila FAB-04 de 2 capas (guía §3.1–§3.5, §4), fila de `restricciones.csv`, reglas del `.kicad_dru` y clases `USB` y `Analogica`, C1–C11, movimientos, redes por capa, corrección de forma, Freerouting en 4 capas, herramientas, coste y orden de SPEC-0047 (5 arranques).
- `docs/diseno/rutado-plan4.png`: panel A, capas del plan con lo que añade Freerouting en L3 y F.Cu, islas de B.Cu y C1–C11; panel B, R20/R21 y R33/C39 antes y después.
- `docs/diseno/rutado/plan4-r20r21.gen.json` (talones del par con R20/R21 movidas) y `plan4-cortes-l3.json` (cortes del §2 en L3).
- `hardware/v2` sin tocar.

## Decisiones y desviaciones

- L3 (In2.Cu) como capa de señal y B.Cu sin pistas: B.Cu tiene 2 450 mm² de islas de disipación (§8.0). Lo decide el usuario al aprobar el plan.
- R20 (127,13; 103,72) y R21 (125,105; 103,70): el par baja a paso 0,500 con los vértices en la rejilla; los 0,02 mm de R20 en y compensan el paso de 1,27 de U5 (§8.6). Talones generados con `generar`: 0 fallos de `estilo`.
- R33 sale de la banda IS (3,99 mm, a (134,05; 93,25), 0°): no es pieza de DEC-0026, se consulta.
- Margen de las analógicas en L2: vía de otra red a ≥ 1,375 mm del eje (antipad de Ø 1,0 a 0,75 del borde), escrito como regla de DRC de 0,95 mm de borde a borde.

## Verificación

- Movimientos sobre una copia de 4 capas: DRC sin errores nuevos (2 `silk_overlap` de R33/R26 y el `via_dangling` de VBUS previo), paridad 0.
- Reglas propuestas sobre una copia: se leen sin error y disparan 17 + 8 + 14 veces donde deben (§8.4).
- `pasillos` en L3 (17 cortes del §2 en In2): ninguno negativo.
- Freerouting en 4 capas: 6 de 185 conexiones sin rutar (5 de la isla del SHT40), 1 245 mm de L3, B.Cu sin pistas; las 36 `clearance` son reglas del `.kicad_dru` que Freerouting no lee (§8.9).
- `verificar.py`: no aplica (no se ha tocado ningún proyecto del repositorio).

## Pendiente

- Usuario: aprobar el plan (`rutado-plan4.png`) y los movimientos de R20, R21, R33 y C39; DEC que sustituya la fila FAB-04 de 2 capas por §8.3.
- Usuario: presupuesto de JLCPCB con los datos de §8.11 (2 y 4 capas, 5 y 50 uds, control de impedancia) y la calculadora de impedancia (§7.5).
- Coordinador: checklist `layout.md` (l. 40, 43 y 47), pruebas de 2 capas en `herramientas/pruebas/` y SPEC-0047 puesta al día (§8.12) antes de reanudarla.
- SPEC-0047, arranque 1: cambios de herramientas de §8.10 y referencia de R33 (pisa la de R26).
