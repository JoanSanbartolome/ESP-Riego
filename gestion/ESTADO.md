# Estado

Actualizado el 2026-12-04, al cerrar SPEC-0046. Lo reescribe el coordinador en cada cierre. El histórico está en git, en el registro de cada spec y, hasta el 2026-11-11, en `logs/coordinador/`.

## Siguiente

Una spec cada vez, porque comparten carpeta.

**No abrir ninguna spec hasta que el usuario lo pida** (DEC-0019). El usuario aprobó el 2026-12-02 el desglose de la v3.0 (DEC-0023), que va antes del rutado.

0. **v3.0 con 5 salidas (DEC-0023)**, aprobada: ~~requisitos~~ (SPEC-0043, `docs/02` v0.11); ~~quitar el canal 6 y aplicar b5~~ (SPEC-0044, con U5 a 2,7 mm del borde, DEC-0024); ~~BOM, coste y stock~~ (SPEC-0045: 42,34 $/placa con 5 uds y 24,23 $ con 50; `hardware/componentes/bom-v3.0.csv`). La v3.0 queda lista para rutar. El estado de 6 salidas está en la etiqueta local `v2.0` (sin subir: el push de etiquetas lo autoriza el usuario).

1. Desglose de la fase 4, aprobado (DEC-0019):
   - ~~aplicar b4 a la PCB~~ (SPEC-0040);
   - ~~clases de red y `.kicad_dru`~~ (SPEC-0041): 4 clases en el `.kicad_pro`, `.kicad_dru` con su origen en cada regla, áreas de regla de la antena (todas las capas) y de la isla y el puente (F.Cu y B.Cu, hasta y = 146,5), y `docs/diseno/restricciones.csv` (48 filas);
   - ~~rutado de potencia y salidas~~ (SPEC-0046): entrada, protección, BUS_24V, OUT1–OUT5, buck y raíles de 5 V y 3,3 V, con cosido; imagen `docs/diseno/rutado-potencia.png` aprobada. Cobre con 1 oz (DEC-0025: U4 suma F.Cu y B.Cu) y Q1 con isla VIN_F en B.Cu (DEC-0027). Movimientos pequeños sin consulta: DEC-0026;
   - **siguiente: rutado de la parte analógica, señales y planos** (spec por abrir cuando el usuario lo pida). Lo que hay que tener en cuenta:
     - IS4 sale de la muesca de R48 por una franja GND de 1,15–1,3 mm entre «B +3V3 U4» y «B BUS abajo»: rutarla por el centro (VAL-0046-01-07);
     - VIN_SENSE no cruza la isla +3V3 de B.Cu (queda la franja GND bajo y = 126,6);
     - VBUS (U3-6 y C15) solo sale con una pista de 0,25 mm entre +5V y +5V_BUCK y un puente corto en B.Cu; PR1 baja por x = 140,45 entre C16 y C17;
     - bajo el puente de la isla del SHT40 quedan 1,8 mm entre U16 y H4 para sus 4 pistas, con la transición a B.Cu justo debajo de y = 146,5 (VAL-0040-01-05);
     - al terminar, volver a medir el cobre con `rutado.py cobre`: márgenes justos en U4 (455/440) y U7 (339/330);
   - cierre.
2. D5 (caja): se diseña con la PCB terminada. D6: 1 oz (DEC-0025).

**Reglas vigentes:** `decisiones/VIGENTES.md` (SPEC-0039); se comprueba con `gestion.py comprobar`. **Modelo de los agentes (DEC-0010):** Opus o inferior, nunca Fable 5.2. La validación ligera se lanza con `model: sonnet`.

## Diseño tras SPEC-0046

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
