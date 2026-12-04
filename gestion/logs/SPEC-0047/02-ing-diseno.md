---
spec: SPEC-0047
agente: ing-diseno
n: 02
fecha: 2026-12-04
estado: parcial
---

# SPEC-0047 · 02 · ing-diseno

## Hecho

- `hardware/v2/mcu.kicad_sch`: etiquetas de U5 según DEC-0029 (IS1 18, IS2 17, IS3 15 `input`, IS4 4, IS5 5, LIM_IMON 6, VIN_SENSE 7; 39, 38 y 12 sin conectar) y nota de pines libres. Netlist: exactamente 10 pads de U5 cambian de red.
- `hardware/v2/esp-riego.kicad_pcb`: sincronizada. U6 girado 180° en (114,5; 121,5), con U6-5 (VBUS) hacia J2. R20↔R21 (2,3 mm cada una): R21 (D−) en x 122,9 y R20 (D+) en x 125,2, con las referencias intercambiadas. SW3–SW7 girados 180° en su sitio (BTN abajo, GND arriba). Contornos D3 de «B +3V3 U4» y «B BUS abajo», con zonas rellenadas.
- Huellas que cambian frente a `main`: U5, U6, R20, R21 y SW3–SW7.
- Cobre medido con `rutado.py cobre` (mm², necesario entre paréntesis): U7 339 (330), U8 395, U9 455, U10 339, U11 414, Q1 326 (275), U1 441 (330), U2 542 (315), U4 451 (440: F 115 + B 336). Llegan las 9 fuentes.
- `mcu.md`: estado, §0, §5.2 (GPIO3 como entrada, sin quemar `EFUSE_STRAP_JTAG_SEL`), §9 (tabla, 29 disponibles, 23 usados, 6 libres), §12 (USB con DEC-0028/0029, VBUS con el cuello, analógicas con sus pines y DEC-0030, GPIO45/46), §13 y Anexo B (`ignore_strapping_warning` en GPIO3).
- `alimentacion.md`: §6 (GPIO7 y GPIO6), §8 (fila del cuello y nota con el cálculo: 0,88 A ≥ 0,75 A; 5,9 mΩ, 4,4 mV y 3,3 mW) y fila de VIN_SENSE/LIM_IMON con DEC-0030.
- `restricciones.csv`: fila 14 con `Tramo` J2 C26 C15; 44 con J2 U6.5 C26; 43 con C1–C3 y C6 de DEC-0028 y el giro de U6; 21, 33 y 48 con sus pines; 54 pasa a GPIO45/46; fila nueva al final, «VBUS: cuello en U3-6» a 0,25 mm sin tramo. `restricciones.py` lee 54 filas, 0 fallos.
- Coherencia de GPIO: `salidas.md` (§ de pines, §11, firmware y anexo), `conectores.md` (pines libres) y `arquitectura.md` §0 y §3 (tabla frente a la netlist).
- `herramientas/kicad/rutado.py margen` y su fila en el README. Probado en una placa sintética (pista a 2 mm del borde, 0,25 mm: 1,875 mm; código 1 con `--minimo 2`) y con `plan-paso1.json`: IS1–IS3 llegan a 0,67 mm en 0,10 mm junto a y 90,5 y el resto a ≥ 2,88 mm.
- `docs/diseno/rutado-colocacion.png`: muestra las piezas movidas, las pendientes, los contornos D3 y los destinos del plan que bloquea N01.

## Decisiones y desviaciones

- **Sin mover (N01):** R51–R55, C39–C43, C20, C5, C23/R16 y R33/R34. Con la tabla completa del plan, `evaluar` da 28 fallos obligatorios de N01 y 2 de N02. Al este de los pines 15–18 quedan libres unos 2,7 × 5,1 mm (x 130,0–132,7, y 94,4–99,5) y ahí no caben tres filtros de CanalN distintos separados 1 mm. El bloque inferior pide unos 10,4 mm por fila y choca con U6 y con el cruce C1. Mover solo C23/R16 crea un N02 nuevo («y 108: 12 pistas, caben 10»).
- **IN4/IN5:** los pines 8 y 9 quedan encerrados entre las analógicas de los pines 4–7 y el par. Por C1 en F.Cu, cada puente mediría unos 3,2 mm, más de los 3 mm de DEC-0028. La alternativa son 2 puentes o saltos D4 que el plan no lista. El «B IN4» del plan, en y 113,6, choca con las vías de C1.
- **YAML:** `firmware/` no existe (FW-01; `arquitectura.md` dice que se escribirá desde `mcu.md` §9.2). No había nada que actualizar. El Anexo B ya recoge los pines nuevos.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (255 sin conectar, sin rutar) y paridad 0; puntos [auto] 25/25 OK (`pcb_main`: las 9 huellas, declaradas).
- `colocacion.py evaluar`: 1 obligatoria (Q13 U1 326/330, la de partida) y 43 objetivos, igual que antes.

## Pendiente

- Usuario o coordinador: decidir los filtros de N01. Opciones:
  - una excepción de N01 para los RC de IS y ADC junto a U5;
  - mover SW3 o la fila de SW;
  - C20/C5 junto a sus divisores;
  - IS por CanalN;
  - volver a colocación.
- Usuario o coordinador: decidir IN4/IN5 (puentes de 3,2 mm, dos puentes o saltos D4).
- Coordinador: añadir a `test_kicad.py` la prueba de `margen` con la placa sintética: zona GND de B.Cu (2,2)–(12,18), pista SIG de 0,25 mm en F.Cu de (10,6) a (10,14). Esperado: mín. 1,88 mm, código 0; con `--minimo 2`, código 1 y 8,0 mm por debajo.
- Usuario: aprobar `rutado-colocacion.png` antes del paso 3.
