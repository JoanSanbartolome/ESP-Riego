# Estado

Actualizado el 2026-12-04, al cerrar SPEC-0046; «Siguiente», el 2026-12-10, a mitad de SPEC-0047. Lo reescribe el coordinador en cada cierre. El histórico está en git, en el registro de cada spec y, hasta el 2026-11-11, en `logs/coordinador/`.

## Siguiente

Una spec cada vez, porque comparten carpeta. Actualizado el 2026-12-10, a mitad de SPEC-0047, para seguir en otra máquina (en una nueva, primero `python herramientas/entorno.py --red`; README, «Continuar en otra máquina»).

**Siguiente: SPEC-0047, rutar el resto del paso 6 según `docs/diseno/rutado-plan6.md`** (rama `spec/SPEC-0047-rutado-de-senales-analogica-y-planos`), por los grupos del §7. Hechos los grupos 1–3 (parte 13) y, de los 4–6, U18 y BTN, canales 4–5 y OUT_DEN-S (parte 14: 122 sin conectar, 52 de señal; DRC 0, estilo 0). **Falta el grupo 4** (P1, D-SO, isla, expansión local) y el resto del sur, según `docs/diseno/rutado/paso6c-pendiente.md`. Piezas movidas: R6 girada (parte 13); R48, R49, C42, C43, R54, R55, C46, R13 y D4 (parte 14; también C52 y R79, quitadas después por DEC-0040).

- **Decisiones del usuario (2026-12-14):** la vía de +5V (109,85; 141,15) de SPEC-0046 se mueve 1 mm al E para la isla. N2 se iba a resolver moviendo R34, pero luego el usuario quitó los pulsadores (**DEC-0040**, `docs/02` v0.14: EXP-03 retirado). El coordinador lo hizo por excepción, sin agente: SW3–SW7, U18, R79 y C52 fuera del esquema y de la PCB, GPIO39 libre; ERC 0, DRC 0, paridad 0, estilo 0, **106 sin conectar**. N2 pierde el cruce de `BTN_INT`: antes de mover R34, comprobar si aún hace falta.

- **Decisión del usuario (2026-12-10):** aprueba el plan y P1–P6 como recomienda el §6: R79 junto a U18; 4 pistas de F bajo U5; R48/R49 +1 mm con el final de IS4/IS5 rehecho; L3 sobre «B BUS arriba» en los ramales IN→R63–R65; 9 vías tapadas bajo U18; +3V3 de R13 moviendo R13/D4 cerca de C52 (si no cabe, L3 cruzando IN3 por F).
- **Desviación del paso 5 para la validación:** el tronco de +3V3 de U4 a U5 va por L3 a 0,6 mm (el §8.1 decía F.Cu). C24 entra 0,025 mm con el patio en el área de la antena. Del paso 4: el criterio `--excluir-vias 1,375` del margen, el relleno «F GND U1» y la holgura de ≈ 0,1 mm del par.
- Paso 6: resto de señales y ramas de +3V3 (R6, R17, R24, R25, R79, J3, TP3, U18/C52/R13 y expansión). Paso 7: planos, cosido, GND de los pasivos y `rutado-senales.png`, que aprueba el usuario antes de la validación completa.
- **SPEC-0048 no está en main:** su rama se pasó a la de SPEC-0047 y entra en main con el merge de SPEC-0047.
- **Pendiente del usuario:** presupuesto de JLCPCB (§8.11: 2 y 4 capas, 5 y 50 uds, «Impedance Control») y la calculadora de impedancia de JLCPCB (0,30/0,20 mm; vale con 0,28–0,32). BetterSPICE: 94,0 Ω sin máscara, ≈ 87–91 con ella.

2. D5 (caja): se diseña con la PCB terminada. D6: 1 oz (DEC-0025).

**Reglas vigentes:** `decisiones/VIGENTES.md` (SPEC-0039); se comprueba con `gestion.py comprobar`. **Modelo de los agentes (DEC-0010):** Opus o inferior, nunca Fable 5.2. La validación ligera se lanza con `model: sonnet`.

## Diseño tras SPEC-0046

- SPEC-0048 (VAL-0048-01): placa de 4 capas con L2 de GND y par USB a 90 Ω (DEC-0038); plan de rutado con L3 de señal y B.Cu sin pistas (DEC-0039, FAB-04 en `docs/02` v0.13); herramientas `rutado.py generar`, `estilo`, `pasillos`, `longitud` y `capas4`. `hardware/v2` sigue en 2 capas hasta el paso 3 de SPEC-0047.

- Potencia y salidas rutadas (SPEC-0046, VAL-0046-02): ERC 0, DRC 0 con 255 sin conectar (analógica y señales), paridad 0; `rutado.py cobre` 9/9 contando solo el cobre unido al pad (U4 455/440, Q1 326/275, U1 441/330, U2 556/315, BTT ≥ 339/330). `colocacion.py evaluar` da Q13 U1 326/330, aceptada: tras rutar manda el cobre medido (nota en Q13). Herramienta nueva: `rutado.py` (aplicar desde JSON y medir cobre).

- PCB de `hardware/v2` en la v3.0 (5 salidas, 182 huellas) con b5 aplicada: 0 obligatorias, 41 objetivos, PUNTOS 4519; U5 con la antena a 2,7 mm del borde y sin rieles (DEC-0024). Imagen en `docs/diseno/colocacion-b5.png`; b4 queda como la colocación de la v2.0. Antes, con b4: 100 × 100 mm, taladros M3, papel A3 e isla del SHT40 de 7,2 × 11 mm con ranuras de 1,2 mm y puente de 3 mm hacia abajo (`sensores.md` §6.5). Isla y referencias de U13 y C47 sobre ella aceptadas por el usuario el 2026-11-30. Sin rutar.

- U1 TPS26632RGER con TPS26632RGET de alternativa (SPEC-0036). El 2026-11-30: RGER 150 uds a 5,53 $, RGET 34 uds a 3,58 $; en la fase 5 se elige por precio y se reserva (VAL-0036-01-03).
- U4 Diodes AP2114H-3.3TRG1; J10 BH254R-10P horizontal al ras; D1–D3 de hongjiacheng; C27–C38 de 100 nF (C28233); C3 y C8 en 220 nF; THT «a mano» en `fabricacion/v2.0-prueba/`.
- Coste de la v3.0 (2026-12-02): **42,34 $ por placa con 5 uds y 24,23 $ con 50** (`estudio-coste.md` §9.1): +0,38 / +0,29 $ frente a la v2.0, por la subida de precios (U1 +1,99 $); el canal 6 y J2 a mano bajan 2,03 / 1,35 $. Ninguna línea sin stock para 50 placas; U1, la más justa (127 uds). En el esquema queda `Tipo`; `Stock` y `Fecha` solo en `campos-*.csv`.
- `colocacion-b4.csv` sobre `hardware/v2`: 0 obligatorias, 57 objetivos y PUNTOS 6151. b, b2 y b3 están en sus commits (`experimento-colocacion.md`). Las pruebas de colocación usan la PCB anterior a b4 (`V2_ANTES_B4` en `test_kicad.py`).
- Placa de 100 × 100 mm, que no crece. El cobre de disipación lleva un +10 % de margen (+5 % en U2): justo, se comprueba al rutar.

## Pendiente del usuario

- Imagen final de b5 enseñada al usuario al cerrar SPEC-0044 (U5 2,55 mm hacia dentro, 35 piezas recolocadas).
- En el prototipo: que las válvulas instaladas caben en REL-11 (`salidas.md` §13.10); T_J de U4 con el Wi-Fi al 100 %: si pasa de 110 °C, 2 oz o recolocar en la siguiente revisión (DEC-0025); arranque con *fold-back* de U4.

## Para el layout (fase 4)

- Zona prohibida de U5: hoy 15 mm a cada lado; la HDG (Fig. 26, p. 31) pide ≤ 2 mm por el lado de la alimentación y recortar la placa; depende de D5.
- Fuera del texto: rutado y cara inferior; legibilidad con zoom; C46 (`estudio-coste.md` §8.2). `evaluar` no ve las ranuras de la isla.
- Polígono BUS_24V bajo cada BTT6050; vías y pasta del EPAD de U5 (VAL-0021-01-03); serigrafía de REL-11 y separación de 0,6 mm en las huellas de salida (DEC-0008).
- `restricciones.py` compara la PCB con la tabla, no calcula anchos (VAL-0027-01-01).

## Para la fabricación (fase 5)

- Recomprobar el stock con `jlc.py` antes de pedir (U4: 2 300 y U1: 131, el 2026-11-23).
- Comprobar en los Gerber las vías del EP (F.Mask y B.Mask); las vías rellenas se consultan al usuario.

## Mantenimiento

- `verificar.py hardware/v2`: ERC 0, DRC 0 con 255 sin conectar y paridad 0 (SPEC-0046).
- VAL-0046-01, propuestas `[auto]`: medir por erosión el ancho de los tramos que van por polígono (hoy salen «sin datos» en `restricciones.py`); vías de cosido a ≤ N mm de los pads que pide la tabla; zonas de B.Cu ≠ GND frente a las excepciones de FAB-04. `[juicio]`: camino sobre GND de cada señal analógica hasta U5. La cabecera de `checklists/layout.md` dice «v10» y el historial llega a v11. Las pruebas de colocaciones antiguas leen las reglas de la etiqueta `v2.0` (`reglas_v2_0()` en `test_kicad.py`).
- VAL-0044-01, B: el `origen` de R01 cita aún DEC-0017 y no DEC-0024, DEC-0021 y DEC-0018 (02); el ejemplo de `herramientas/kicad/README.md` («Formatos») usa rangos de 6 canales (03). Checklists: falta un punto `[auto]` que compare la PCB exportada con la tabla aplicada.
- VAL-0045-01, fichas con cantidades o stock atrasados (no afectan al rutado): `WJ500V-5.08-2P.md` (tabla de 7 bornes) y `TS-1187A-B-A-B.md` (2 uds; son 7) (01, M); `USBLC6-2SC6.md`, `TPS2663.md` (antes de elegir RGER o RGET), `SHT4x.md` y `TYPE-C-31-M-12.md` (02); `estudio-coste.md` §3 cita «U11 418 mm²» del parte equivocado (03). Para `jr-conformidad` en la fase 5, con el stock del pedido.
- VAL-0042-01, B: un grupo sin cifra en «Separación por red» no tiene prueba (01); `salidas.md` §11 dice «3 tabs» y, si se regenera el CSV desde ella, vuelve el ancho de 3 mm (03). Propuesta `[auto]`: avisar si el primer número de «Ancho mín.» o «Separación» no va seguido de «mm».
- VAL-0036-01, observaciones B: «p. 19» → «p. 20» para §8.3.4 de SLVSE94G en `alimentacion.md`, `TPS2663.md` y `estudio-coste.md` (01); `test_raiz_ida_y_vuelta` no cubre un texto centrado leído por `extraer` (02).
- Herramientas propuestas en SPEC-0039: 2 de `jr-conformidad` (banco de *render* de huellas; BOM con coste) y 7 de `ing-validacion` (partes 03 y 04).
- `conectores.md` l. 6 cita `stock-conectores.csv` del 2026-11-15; la fila de J10 es del 2026-11-24.
- La guarda no deja a los agentes escribir sus CSV en `gestion/logs/SPEC-NNNN/`: los copia el coordinador.
- Posibles, sin spec: un campo *Basic*/*Extended* en los símbolos; `hoja.py paginas` como `[auto]`.
- FW-02, cuando exista `firmware/` (fase 6).
