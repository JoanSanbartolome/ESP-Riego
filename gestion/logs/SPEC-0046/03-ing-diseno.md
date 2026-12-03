---
spec: SPEC-0046
agente: ing-diseno
n: 03
fecha: 2026-12-03
estado: parcial
---

# SPEC-0046 · 03 · ing-diseno

## Hecho

- `hardware/v2/esp-riego.kicad_pcb`: potencia y salidas rutadas (112 tramos, 137 vías, 33 zonas). Generador y tablas en `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\` (`gen46.py`, `u3u4.py`, `mov46.csv`, `refs46.csv`).
- B.Cu: plano GND con bandas BUS_24V bajo las dos filas de BTT (muescas GND bajo IS1–IS5 y los pines 3), VIN_F bajo Q1 e isla +3V3 bajo U4 (x 128,5–143,5, y 99,8–126,6; canal GND hasta la banda de abajo). Sin cortes bajo U2/L1.
- F.Cu: VIN_RAW, VIN_F, VIN_PROT (Q1 → U1 IN, C1, C3, D2, JP1; rama del buck a 0,6 por el norte), BUS_24V (U1 OUT → tronco → filas), OUT1–OUT5 en polígono, +5V_BUCK (L1 → sur del buck → U3, bajo el cuerpo hasta VIN1 y C14), +5V (U3 → C16, C17, U4, C18, TP2), +3V3 de U4 con C19/C21 y GND de todo el alcance.
- `docs/diseno/rutado-potencia.png`: F.Cu, B.Cu y las dos.
- DEC-0025 aplicado: `colocacion-reglas.csv` Q05, `restricciones.csv` fila 15 y `alimentacion.md` §3.9, §8 y §10 (riesgo 4).
- `herramientas/kicad/disparo.py`: cada caso parte de la placa sin pistas, vías ni zonas de cobre (con la placa rutada, todos los casos daban «RED CAMBIADA»).

## Decisiones y desviaciones

- Ajustes ≤ 1 mm (pasillo de OUT4/OUT5 a 1,2 mm con 1 mm de separación): U10 y U11 +0,85 x; R66, D10 y R67 −0,25 x. C30 +0,6 x y C31 +0,4 x (la marca del pin 1 de U10/U11 pisaba su pad). R9 −0,2 x y R14 girada 180° y −0,2 y (rama de VIN_PROT desde el sur).
- C3 → (184,75; 118,55) giro 270, junto a IN_SYS; D3 girada 180° en su sitio. C2 no se mueve: es el nodo de entrada del buck (fila 8 de `restricciones.csv`). C1 no cabe más cerca.
- Referencias fijadas: C3, C31, R48, R9, R14 y R15. Huellas que cambian frente a `main`: C3, C30, C31, D3, D10, R9, R14, R15, R48, R66, R67, U10, U11.
- VIN1 (pin 3) y MODE (pin 5) de U3 se unen bajo el cuerpo con una zona, y VOUT (2 y 7) igual: en una cara no hay otro camino sin cruzar PR1 o +5V.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (257 sin conectar: fuera del alcance, más C9 y C15), paridad 0. Nada en el área de la antena ni en la isla del SHT40 (áreas de regla, DRC 0).
- `restricciones.py`: 0 filas que fallan. `rutado.py cobre`: las 9 llegan (U7 338/330, U10 354, U4 F 102 + B 341 = 443/440, Q1 325/275, U1 441/330, U2 555/315).
- `colocacion.py evaluar`: 1 obligatoria, Q13 U1 326/330 (estimación de cobre libre en F; el medido en las dos caras es 441).
- `disparo.py` (sobre la copia, con la misma PCB): PCB de partida limpia y 73 casos, 0 que fallan.

## Pendiente

- **Sin rutar en el alcance:** BOOT (C9 ↔ U2-7) y C9-2 ↔ SW. Con C9 donde está, BOOT y SW se cruzan; propuesta: C9 vertical a la derecha de los pines 7–8 con L1 +1 mm (más de 1 mm: lo decide el coordinador).
- **Siguiente spec:** VBUS (pin 6 de U3 y C15) solo sale por una pista de 0,25 entre +5V y +5V_BUCK y un puente corto en B.Cu; PR1 baja por x 140,45 entre los pads de C16/C17; FB, EN, ILIM, dVdT, IMON, LIM_* y VIN_SENSE sin rutar. VIN_SENSE no debe cruzar la isla +3V3 (DEC-0022): queda la franja de GND bajo y 126,6.
- **Coordinador, `test_kicad.py`:** con `hardware/v2` rutada fallan 5 pruebas que suponían la placa sin rutar y en b5 (Rutado, Comprobar.test_detecta_lo_que_se_rompe, Contorno.test_colocar_con_isla, Mutaciones.test_layout_zonas y test_layout_restricciones). `python parche_tests46.py herramientas/pruebas/test_kicad.py <salida>` (carpeta temporal de arriba) escribe el archivo corregido: ayudante `sin_rutado` (`rutado.py aplicar --limpiar`), colocación exportada en vez de b5, y las clases Rutado y Disparo de `frag_rutado.py` y `frag_disparo.py`. Con el archivo corregido: 83 pruebas OK.
