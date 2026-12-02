---
spec: SPEC-0044
agente: ing-diseno
n: 02
fecha: 2026-12-02
estado: completado
---

# SPEC-0044 · 02 · ing-diseno

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: aplica b5 con el texto «ESP-Riego v3.0 / 2026-12» (F.SilkS, (177,5; 131); FAB-09). U5 se mueve 2,55 mm hacia dentro: la antena queda a 2,7 mm del borde. El área de regla «Antena U5» y la zona de la huella se desplazan igual (x 87,75–108,75) y salen del contorno.
- Piezas recolocadas por U5 (35), para sacarlas de su zona o dejar ≥ 1 mm entre bloques (N01) y pasillo (N02):
  - fila de arriba, +2,55: R79, C20, C5, R22, R24, R25, R17; J3 +0,6 y TP4 +1,0;
  - desacoplos y filtros de IS, +1,45: C24, C25, C23, R16, R51–R54, C39–C42, R35, R36, R55; C43 a (126; 119,3);
  - columna a la derecha de U5 a x 131,6: R44, R6, R32, R33, R34; SW3–SW7 +2 mm (paso de 10,2 mm, P01).
- `docs/diseno/colocacion-b5.csv` y `colocacion-b5.png`: la colocación aplicada (ida y vuelta con `colocar.py`: PCB idéntica).
- `colocacion-reglas.csv`:
  - A01 `ras` a 2,5–3 mm, con DEC-0024 y JLCPCB §2.3;
  - notas de A03, A06 y F03;
  - R01 solo con U5: J2 y J10 se sueldan a mano (DEC-0021, DEC-0018).
- `colocacion.py`: la regla `ras` admite `valor` = `MIN-MAX` y avisa si la pieza queda más cerca que MIN. Va documentado en el README.
- `mcu.md` §0, §3, §12, §13 y §14 (apartamiento de la HDG §1.4.7 y riesgo 6); `estudio-coste.md` §0, §4 y §7 (cerrado); `experimento-colocacion.md`.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (415 sin conectar) y paridad 0; puntos [auto] 23 OK, 0 fallan y 2 no aplican; `esquema.pcb_main` OK.
- `evaluar` sobre la PCB aplicada: PUNTOS 4519, 0 obligatorias y 41 objetivos en 19 reglas (b4: 57); sin rieles, solapes 0, serigrafía sin fallos; cobre U2 319/300 (Q14 ≥ 315), U7 337, U10 371. Mover solo U5 daba 23 obligatorias (N01, N02, T05–T12).
- Bordes: ninguna pieza montada por JLCPCB queda a < 2,5 mm (F03 sin fallos). Lo más cercano es U16, a 2,50 mm, igual que en b4. Por debajo solo quedan H1–H4, J2, J10 y los bornes THT. El extremo de la antena queda a 2,7 mm (A01).
- `ras` MIN-MAX: «2.5-3» da 2,5…3; «3-2.5» da error. En la copia b5 sin mover U5, A01 marca 0,15 mm.
- `disparo.py` sobre la PCB aplicada: 66 OK, 0 fallos.
- Huellas que cambian frente a `main`: C5, C20, C23–C25, C31, C32, C37–C44, C46, D1, D2, D10, D11, D16, D17, F1, J1, J3, J8, J9, Q1, R1, R3, R5, R6, R16, R17, R22, R24, R25, R30–R37, R42–R44, R49–R56, R61, R62, R67, R68, R79, SW3–SW8, TP4, U5, U11, U12, U18.

## Pendiente

- Coordinador, `test_kicad.py`: la batería con este estado (repositorio falso con `GIT_DIR`) da 79 pruebas y 1 fallo, `Contorno.test_colocar_con_isla`, que aplica `colocacion-b4.csv` (197 filas, con el canal 6) a la PCB vigente; ya estaba en el parte 01. No hay prueba de `ras` con MIN-MAX: falta añadir la lectura de «2.5-3» y «3-2.5» y la evaluación con la antena a 0,15 mm, que debe dar A01.
- Coordinador: VIGENTES (cuerpo a ≥ 2,5 mm del borde con U5 incluido, DEC-0024).
- Usuario: `colocacion-b5.png` cambia frente a la aprobada en la zona de U5 y en la fila SW3–SW7 (+2 mm).
