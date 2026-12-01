---
spec: SPEC-0042
agente: ing-diseno
n: 01
fecha: 2026-12-01
estado: completado
---

# SPEC-0042 · 01 · ing-diseno

## Hecho

- `herramientas/kicad/restricciones.py`: columnas opcionales `Tramo` (pads `REF`, `REF.pad`, `R57-R62`: la fila mide en cada red el subárbol mínimo de pistas que une esos pads, con vías y rellenos de zona) y `Separación por red` (`patrones = cifra; …`; sin cifra, exenta; si supera la general, comprueba también la regla del DRC entre las dos redes). Un tramo con menos de dos pads en una red da FALLA «tabla: …». Sin esas columnas, todo igual.
- `herramientas/kicad/disparo.py` (nuevo, desde `s41_disparo.py`): casos en JSON; DRC de kicad-cli y, con `restricciones`, las filas que deben fallar; elementos nuevos `par` y `entre_pads`; comprueba antes la PCB de partida.
- `docs/diseno/reglas-disparo.json` (nuevo): los 50 casos de SPEC-0041 y 16 de tramos y separación por red sobre la PCB real.
- `docs/diseno/restricciones.csv`: columnas `Tramo` y `Separación por red`, 14 filas cambiadas, 50 filas con red (C_OUT y R_OL pasan a la red OUT).
- `herramientas/kicad/README.md`: las dos herramientas, el formato con ejemplo, los casos de disparo, los límites y las pruebas.

## Decisiones y desviaciones

- Pads del tramo: los que la tabla de bloque nombra en el camino de la corriente. Los condensadores que no nombra quedan fuera (C16–C19, C24, C25). VIN_RAW/VIN_F/VIN_PROT: `J1 F1 Q1 U1.1 U1.2 D2 C1 C2 JP1`. Rama del buck: `C2 C7 C8 C22 U2.2`. OUT_n: `U7-U12 D12-D17 J4-J9` (el cátodo, a 1,2 mm). C_OUT: lo mismo más `C33-C38`. R_OL va sin tramo: 0,25 mm es el mínimo de OUT_n, y el 1 mm de las pistas pasa delante. +5V_BUCK/+5V: `L1 C11 C12 U3.3 U3.2 U3.7 U4.3`. +5V → U14: añade `+5V` a Red. +3V3 (dos filas): `U4.2 U5.2`. Las filas de +3V3 de 0,25 mm no necesitan tramo.
- Ampliación: BUS_24V no está en la lista de la spec. Lo convierto (`U1.17 U1.18 U7-U12.15 C45 C46 JP1`) porque R_OL y C_VS cuelgan de esa red. «BUS_24V en cada BTT» pedía 3 mm por el «3» de «los 3 tabs»: ahora pone «tres».
- USB: «≥ 0,5 mm» va primero y el par lleva `/MCU/USB_D* = 0,2`. I2C_EXP: 0,5 mm frente a las redes de 24 V de su nota (Power_In, Salidas, IS_HS, Q1_G, U2_SW y U2_BOOT); la herramienta confirma que el DRC aplica 0,6–1,0.
- `EPS` sube de 1e-6 a 1e-4 mm: con el redondeo a nm, una pista a 0,2 mm justos daba 0,199999. `disparo.py` redondea a nm, porque `pcbnew.FromMM` trunca.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (448 sin conectar), paridad 0. Puntos [auto]: 23 OK y 2 N/A. `hardware/v2` no cambia tras `disparo.py` (md5). `…` = `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad`.
- `restricciones.py hardware/v2 docs/diseno/restricciones.csv`: 50 filas, 0 fallan, 50 sin datos y ningún error de tabla. Con la tabla de HEAD, el JSON es idéntico al de la herramienta anterior.
- `disparo.py hardware/v2 docs/diseno/reglas-disparo.json`: 66 casos, 0 fallan (8 min 25 s). Con `--tabla` = CSV de HEAD fallan 11 de los 16 nuevos: 5 falsos fallos (ramas de OUT1, VIN_PROT, +3V3, +5V_BUCK y +5V), 2 que no detecta (par USB a 0,2 mm de una tercera red, I2C_EXP a 0,3 mm de BUS_24V) y 4 por filas que no existían. Salidas en `…\s42\disp_todo.txt` y `…\s42\disp_tr_viejo_salida.txt`.
- Geometría frente a pcbnew: centros y giros de 704 pads, sin diferencias. Pads unidos al relleno de una zona en dos copias rellenadas: 178 pads, ninguna diferencia (`…\s42_padsgeo.py`, `…\s42_zonas.py`).
- Pruebas: `…\s42\fragmento_restricciones.py` (2 métodos) y `…\s42\fragmento_disparo.py` (clase `Disparo`), corridas con `…\s42_correr_test.py` sobre un repositorio falso (`…\s42\repo`). Restricciones: 4 OK. Disparo: 1 OK. Generales y Comprobar: OK. Si se quita la lectura de `Tramo`, la de `Separación por red` o el error de tabla, las pruebas nuevas fallan. Batería completa con los fragmentos: 79 pruebas, 70 OK. Las 9 que fallan son de Colocacion*, ColocacionPaso5/6 y Verificar, y fallan igual con las herramientas de HEAD: el repositorio falso no es de git y la PCB ya está colocada.
## Para validación

- Primer criterio: `disparo.py hardware/v2 docs/diseno/reglas-disparo.json "tramo_*" "sep_*"` (15 s), y la misma orden con `--tabla` apuntando a la tabla de HEAD. Algunas pistas no están en ningún tramo: las ramas de VIN_PROT a R9, R14, D1, TP1 e IN_SYS, y las de BUS_24V a D3, C6, C_VS y R_OL. Solo las mide el mínimo de FAB-02, porque las tablas de bloque no les dan ancho.

## Pendiente

- Coordinador: añadir a `test_kicad.py` los dos métodos del fragmento de Restricciones y la clase `Disparo`, y `"disparo"` a `HERRAMIENTAS`. `gestion/logs/SPEC-0041/s41_disparo.py` queda sustituido.
