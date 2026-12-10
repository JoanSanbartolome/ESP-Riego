---
spec: SPEC-0047
agente: ing-diseno
n: 12
fecha: 2026-12-10
estado: parcial
---

# SPEC-0047 · 12 · ing-diseno (paso 6: replanificación del resto, sin rutar)

## Hecho

- `docs/diseno/rutado-plan6.md` v0.1: qué se quita y por qué (§1), orden de carriles (§2), camino por zona con capa, vías y cruces (§3), piezas (§4), efecto (§5), decisiones P1–P6 (§6) y nudos N1–N4 con el orden de trabajo (§7).
- `docs/diseno/rutado-plan6.png`: F.Cu con el L3 existente, lo que se quita, el L3 y el F nuevos y las piezas.
- `docs/diseno/rutado/plan6-quitar-a.json` y `-b.json`: lo que se quitó en las dos cotas de Freerouting.
- `hardware/v2` sin cambios.

## Decisiones y desviaciones

- Causa del atasco: LIM_EN/LIM_FLT (y 91,6/92,4), EN en «L» y el VBUS largo de L3, más VBUS-B y +5V cruzando la columna analógica donde gira D-SO. Se quitan y se rehacen (§1).
- Bajo U5 manda el orden de las cuerdas: EN por el oeste, UART/LED/OUT_DEN-N por el norte, LIM e IN1–IN3 por vías fuera del lado este, y el resto a la bolsa P1. En P1, SDA-E, SCL-E, BTN_INT y OUT_DEN-S llegan al oeste de EXP_*/I2C_EXP_*: 4 cruces por F bajo el cuerpo de U5 (P2).
- R34 no se mueve (IN3 le llega desde P1). El tronco +3V3 se queda en L3 con un salto por F en P1: deja 8 carriles para D-SO, +3V3_exp e IN4-R35.

## Verificación

- Copia de 8875442: DRC 0 errores, 161 sin conectar (los del parte 11).
- `rutado.py factible` (Freerouting 2.6, In1/B como planos, 30 pasadas): A (sin LIM, EN ni VBUS largo en L3) 12 de 165 sin rutar; B (además sin tronco +3V3 ni +5V en L3) 11 de 169. Lo que queda es la isla del SHT40, I2C_EXP_SDA o I2C_SDA de U18 e islas de zona partidas por Freerouting. Es una cota: no lee el `.kicad_dru`.
- Distancias de las vías nuevas a las analógicas (≥ 0,95) y al par (≥ 0,5), calculadas a mano en §3; sin `generar` ni DRC de los caminos.

## Para validación

- Los nudos N1–N4 del §7 no están comprobados con `generar`. Los más justos: N1, 8 carriles en 3,36 mm bajo el salto del tronco; N4, la vía de SCL bajo U18, con 0,1 mm de holgura.

## Pendiente

- **Usuario (§6):** P1, mover R79 unos 70 mm, junto a U18. P2, 4 pistas de F bajo el cuerpo de U5. P3, R48/R49 a +1 mm, rehaciendo el final de IS4/IS5. P4, L3 sobre «B BUS arriba» en los ramales IN→R63/R64/R65 (5, 5 y 11 mm). P5, 9 vías bajo U18. P6, +3V3 a R13: mover R13/D4 o cruzar IN3 por F.
- **Coordinador:** con P1–P6 decididas, el siguiente arranque ejecuta el §7 por grupos, con DRC 0 y `estilo` 0 en cada uno. Si N3 (arranque del bus junto a U5) no cabe, el hueco para la vía de R33.1 pide otra decisión de pieza.
