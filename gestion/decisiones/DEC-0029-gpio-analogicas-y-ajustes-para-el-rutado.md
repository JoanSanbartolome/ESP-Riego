---
id: DEC-0029
titulo: GPIO de las analógicas y ajustes de colocación para el rutado
fecha: 2026-12-04
estado: modificada
modificada_por: [DEC-0031]
decide: usuario
specs: [SPEC-0047]
requisitos: [MCU-05, FAB-04, MCU-02]
---

# DEC-0029 · GPIO de las analógicas y ajustes de colocación para el rutado

## Contexto

El plan de rutado de SPEC-0047 (`docs/diseno/rutado-plan.md`, paso 1) encuentra que, con la colocación de SPEC-0046, las analógicas no llegan a U5 con el margen de FAB-04:

- los pines 38/39 (VIN_SENSE, LIM_IMON) exigen cruzar unas 10 redes digitales;
- el pin 12 (IS5) queda encerrado por el par USB;
- la franja de GND entre «B +3V3 U4» y «B BUS abajo» admite una sola pista.

Además, D+ y D− llegan en orden inverso a U5.

## Opciones consideradas

1. Las propuestas D1–D3 del plan: girar U6 y cambiar R20↔R21, reasignar los GPIO de las analógicas a los pines 4–7 y 15–18 y recortar dos zonas de B.Cu.
2. Volver a colocación (U5, fila de pulsadores y bloque de U4) en una spec nueva, lo que rehace parte del rutado de SPEC-0046.

## Decisión

El usuario elige la 1 el 2026-12-04, junto con DEC-0030.

- **D1.** U6 se gira 180° en su sitio y R20 se intercambia con R21. El par USB va en F.Cu sin vías.
- **D2.** Analógicas en ADC1: IS1 → GPIO10, IS2 → GPIO9, IS3 → GPIO3, IS4 → GPIO4, IS5 → GPIO5, LIM_IMON → GPIO6 y VIN_SENSE → GPIO7. GPIO3 se usa solo como entrada: MCU-05 lo permite, y con los eFuse por defecto no actúa como *strapping*. Se mueven los filtros R51–R55 y C39–C43, C20, C5, C23, R16, R33 y R34, y SW3–SW7 se giran 180°, como dice el §0 del plan. No cambia ningún valor ni ningún MPN.
- **D3.** «B +3V3 U4» y «B BUS abajo» toman los contornos del §0 del plan. U4 queda en 451/440 mm² y U10 en 339/330.

## Consecuencias

- Cambia la fila MCU de VIGENTES: quedan libres GPIO1, 2, 8, 17, 18 y 37.
- Se actualizan:
  - el esquema de `hardware/v2` (etiquetas en los pines de U5) y su PCB, con ERC y paridad a 0;
  - `mcu.md` §5.2, §9 y §12, donde GPIO3 deja de ser «sin conectar»;
  - las filas afectadas de `restricciones.csv` (54; VBUS 14 y 44 con `Tramo`; 43);
  - el YAML de ESPHome;
  - `alimentacion.md` §8, con el cálculo del cuello de VBUS (0,25 × 3 mm, 0,88 A ≥ 0,75 A).
- El giro de U6 y los movimientos de más de 3 mm salen de lo que permite DEC-0026. Se aceptan aquí solo para este plan.
