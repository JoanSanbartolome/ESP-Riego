---
spec: SPEC-0047
agente: ing-diseno
n: 13
fecha: 2026-12-10
estado: completado
---

# SPEC-0047 · 13 · ing-diseno (paso 6, resto: grupos 1–3 del §7)

## Hecho

- `docs/diseno/rutado-plan6.md`: estado «aprobado (P1–P6)». `docs/diseno/rutado/paso6b-movimientos.csv`: R6 girada 180° en su sitio.
- `hardware/v2/esp-riego.kicad_pcb`: cuatro aplicaciones con `rutado.py generar/aplicar`, cada una con DRC 0 y `estilo` 0 antes de llevarla al repositorio. Los datos de cada una están en `docs/diseno/rutado/paso6b-*.gen.json` y `.json`.
  - `j2`: fuera el VBUS largo de L3; VBUS-A, CC1 y CC2 rehechos. `sur`: VBUS-B y +5V.
  - `norte`: EN por el oeste (L3 x 110,9); UART, TXD0, SDA, SCL, LED_STATUS y OUT_DEN-N hasta R44; +3V3 de J3.1, R24, R25, R17 y R6 por una cuerda de L3 en x 109,3.
  - `busdn`: LIM_EN y LIM_FLT; IN1–IN3 a R26–R28, R32, R33 y R63–R65; OUT_DEN a R38–R40.

## Decisiones y desviaciones (frente a rutado-plan6 §3)

- **N3 cabe sin vía junto a R33.** OUT_DEN-N baja por L3 en x 129,35, bajo la columna este de U5, y no por F en x 132,44. Con eso, IN1 llega a R32.1 e IN2 a R33.1 por F; IN2 pasa entre los pads de R32, a 0,26 y 0,34 mm.
- Carriles de L3 (y): ramales a R6x 89,725, LIM_FLT 90,4, LIM_EN 91,025, IN3 92,05, IN2 92,5, fila A de vías 93,125, IN1 93,75, OUT_DEN 94,85. Frente al plan, LIM_FLT va al norte (con LIM_EN al norte, su bajada en x 186,3 cruzaba LIM_FLT, que baja en x 188,9) y la fila A baja a 93,125 (a 93,0, las vías quedaban a 0,125 mm de los R2x.1; F6 pide 0,2). Las vías GND de C27.2–C29.2 pasan de y 90,75, sobre los carriles, a 87,55.
- R6 girada 180°, sin moverla: sin el giro, la vía de +3V3 de R6.1 no cabía entre LIM_FLT y OUT_DEN. `colocacion.py evaluar` da 10 103 puntos antes y después.
- Las vías de +5V van en la línea C17–C18, a (137,5 y 138,25; 121,975); en (139,5; 122,4) está R11.1. SDA va por L3 y SCL por F, para que SCL no cruce UART_TX.
- **Huellas que cambian frente a `main`:** R6.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0, paridad 0, 26 de 26 [auto]. Quedan 138 sin conectar (antes 161), sin ningún GND nuevo.
- En cada grupo, igual que en la base: `restricciones` 0 fallos, `cobre` 9/9, margen F/In1 0 de 7 y L3/B 0 de 4. Imágenes revisadas: J2, sur, norte, N3 y el bus.

## Para validación

- U7 queda justo en `cobre`: 331 de 330 mm². Lo recortan la vía GND de C27.2 y la vía N de IN1 sobre «B BUS arriba».

## Pendiente

- Coordinador, grupos 4–6: el grupo P1-este baja a y 95,3–97,55 (el plan decía 95,0–97,25), porque OUT_DEN-N va en 94,85. Quedan IN3→R34, OUT_DEN-S (R41/R42) y el +3V3 de R79 (P1) y de R13 (P6).
