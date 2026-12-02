---
spec: SPEC-0044
agente: ing-diseno
n: 01
fecha: 2026-12-02
estado: completado
---

# SPEC-0044 · 01 · ing-diseno

## Hecho

- `hardware/v2`: fuera Canal6 (U12, J9, D17, D11, R31, R37, R43, R50, R56, R62, R68, C32, C38, C44), SW8 y las etiquetas IN6/IS6/BTN6; U5-10 (GPIO17), U5-17 (GPIO9) y U18-10 (P5) con NC (pull-up interno de 100 kΩ, TCA9554 p. 16 y p. 25). Sin reanotar. Cajetín «ESP-Riego v3.0», rev. 3.0, en las 7 hojas y en la PCB; páginas renumeradas. PCB sincronizada (182 huellas); `.kicad_dru` sin U12/R62/C38/Canal6.
- Tablas y fichas: `campos-salidas.csv`, `campos-conectores.csv`, `bloque-salidas.md`, `bloque-conectores.md`, `BTT6050-1ERA.md`, `M7.md`, `WJ500V-5.08-2P.md`, `TCA9554PWR.md`, `KT-0603R.md`.
- Documentos: `salidas.md`, `mcu.md`, `conectores.md`, `sensores.md`, `arquitectura.md`, `alimentacion.md` §4, nota v3.0 en `estudio-salidas.md`, `estudio-coste.md`, `viabilidad-expansion.md` y `experimento-colocacion.md`; `restricciones.csv` y `colocacion-reglas.csv` (rangos J4-J8, U7-U11, B09 «J7 J8»).
- `docs/diseno/colocacion-b5.csv` y `colocacion-b5.png`: J1, F1, Q1, D1, D2, R1 al hueco del borde inferior (E01); R3, R5 junto a U1 (E05); grupo de U11 5 mm a la derecha y C46 junto a él (O13). No se aplica a `hardware/v2`.

## Decisiones y desviaciones

- Netlist pin a pin frente a la v2.0: solo desaparecen las 15 piezas y sus redes; ningún otro pin cambia de red.
- Balance de 3,3 V: 420 mA; bus 3,548 A frente a I_OL mín. 3,86 A, margen 0,31 A (8,1 %).
- La PCB no tenía texto de versión en serigrafía: FAB-09 queda en el cajetín. En la copia b5 se probó «ESP-Riego v3.0 / 2026-12» (F.SilkS, 1 mm) en (177,5; 131): DRC 0 y sin fallos de serigrafía; sale en la imagen.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (415 sin conectar), paridad 0. Copia con b5 y el texto: ERC 0, DRC 0, paridad 0.
- `campos.py revisar` 0 diferencias; `netlist --plan` de conectores (Anexo A) 0.
- `evaluar` de b5: PUNTOS 5023 (actual 5620); 0 obligatorias; 46 objetivos en 20 reglas (actual 52 en 22); solapes 0; serigrafía sin fallos; cobre U10 371/300, U11 418/300, U2 319/300 (Q14 ≥ 315), U1 332/300. Quedan E05 (C3 13,1; JP1 6,6) y E04 (R10, C13 8,3).
- `restricciones.py`: 50 filas, 0 fallos, 50 sin datos (sin pistas), sin errores de lectura. `disparo.py`: 66 OK, 0 fallos.
- Huellas que cambian frente a `main`: C32, C38, C44, D11, D17, J9, R31, R37, R43, R50, R56, R62, R68, SW8, U12, SW3–SW7, U18, U5.
- `test_kicad.py` (repositorio falso con `GIT_DIR` al real; la guarda no deja correrlo en el repositorio): 79 pruebas, fallan 9, todas por el número de canales o por los rangos sin U12/J9: `Hoja.test_paginas_en_orden_del_arbol` (Canal6), `Hoja.test_raiz` (54 → 50 pines), `Hoja.test_cables_recuadros_y_subhojas` (199 → 184 piezas), `Hoja.test_campos_subhoja` (197 → 182), `ColocacionCriterios.test_reglas_de_dec_0016` (U12 en calor), `ColocacionPaso6.test_reglas_del_paso6` (P05 «J4-J10»), `ColocacionPaso5.test_b2_incumple_y_b3_cumple` (Q13 de U11 sin U12), `Contorno.test_colocar_con_isla` (b4 con 197 filas) y `Verificar.test_zona_sin_rellenar` (PCB de c362082 con U12 frente al `.kicad_dru` y el esquema nuevos).

## Pendiente

- Usuario: aprobar b5 (`colocacion-b5.png`) y la posición del texto de versión antes de aplicarlo en el paso 2.
- Coordinador: las pruebas que fallan por el número de canales (arriba) y `VIGENTES`; `estudio-coste-bom.csv` y los CSV de stock, con la BOM de la v3.0.
- `sensores.md`: las diferencias del plan con U18 en I2C ya estaban antes de esta spec.
