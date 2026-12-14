---
spec: SPEC-0047
agente: ing-diseno
n: 14
fecha: 2026-12-14
estado: parcial
---

# SPEC-0047 · 14 · ing-diseno (paso 6, resto: grupos 4–6 del §7)

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: tres aplicaciones de `rutado.py generar/aplicar`, cada una con DRC 0 y `estilo` 0 antes de pasar al repositorio. Datos en `docs/diseno/rutado/paso6c-{canales45,u18,sur}.gen.json`/`.json`; movimientos en `paso6c-movimientos.csv`; imágenes `paso6c-u18.png` y `paso6c-sur.png`.
  - `canales45` (P3): R48/R49 +1 mm, final de IS4/IS5 rehecho; IS_HS por F, DEN_HS/IN_HS por L3 con vías entre U10/U11 y R48/R49.
  - `u18` (P1, P5, P6): BTN1–BTN5; BTN_INT de U18 a R79; +3V3 de U18, C52, R79 y R13 por F (y 100,55); R13–D4.
  - `sur`: OUT_DEN-S de R41.1 a R42.1, por L3 (y 127,375) al O y por F (y 128,7) al E; así IN5 lo cruzará por L3.
- `docs/diseno/rutado/paso6c-pendiente.md`: nudos N2 e isla, y lo que queda sin conectar.

## Decisiones y desviaciones

- **Grupo 4 parado en N2:** bajo U5 hacen falta ≥ 5 tramos de F, no los 4 de P2, y 2 puentes en P1 (§1 de `paso6c-pendiente.md`). No he rutado P1, el salto del tronco, D-SO, la isla ni la expansión local: fijan los carriles que N2 tiene que repartir.
- Ajustes de ≤ 1 mm: R48 −0,2 en y (IS_HS a 0,685 de IS4; regla 0,6), C46 +0,65 en x (N01 con R49 daba 0,48) y C52 −0,35 en y (C52.1 en línea con el pin 16).
- R79 al NE de U18 (184,7; 98,6), porque al E no hay sitio (C52, JP1, VIN_PROT); su vía queda a 0,965 de IS3 (y 97,21). R13/D4 en vertical a (188,0 / 189,6; 99,3): a 1,02 de R79 (N01) y fuera de TP1.
- Vías bajo U18: BTN1–4 en x 177,4 / 178,05 / 178,7 / 179,325 y BTN_INT en 180,6; reservadas SDA (180,6) y SCL (179,95). F6 mide también los pads de su red, así que una vía en 180,65 no cabe; quedan dos huecos carril–vía de 0,2 mm justos. BTN5 baja por L3 en x 182,31 y BTN_INT sube por x 181,3.
- Retorno (guía §3.2): las señales de L3 tienen GND en L2 y en B, así que no hay vías de GND junto a las suyas. DEN_HS/IN_HS pasan 1,3–2,6 mm sobre «B BUS abajo» (lentas; C30/C31 a ≤ 2,6 mm). BTN1 va por F hasta x 149,5 para no correr sobre «B +3V3 U4».
- **Huellas que cambian frente a `main`:** R48, R49, C42, C43, R54, R55, C46, C52, R79, R13 y D4.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0, paridad 0, 26 de 26 [auto]. **122 sin conectar** (antes 138): GND 70 y señal 52. De señal: +3V3 7, I2C_SDA/SCL 4, BTN_INT 1, IN3 1, IN4 3, IN5 3, OUT_DEN 1, D-SO 8 y expansión local 24; todas dependen de N2 o de la isla.
- En cada grupo: `restricciones` 0 fallos, `cobre` 9/9, margen F/In1 0 de 7 y L3/B 0 de 4. `colocacion.py evaluar` no añade ninguna obligatoria a las de la base. Imágenes revisadas.

## Pendiente

- Usuario, N2: (a) 5 tramos de F bajo U5 y 2 puentes en P1 (recomendada), o (b) mover R34 junto a la vía de IN3.
- Isla: mover la vía de +5V (109,85; 141,15) 1 mm al E para que quepan 3 carriles. El plan no contaba IN5→R36 ni IN4/IN5 a R66/R67.
- Coordinador: ¿se acepta BTN1 a 42,8 mm desde SW3.1 (objetivo ≤ 40 mm, conectores.md §0; BTN2 34,8)?
