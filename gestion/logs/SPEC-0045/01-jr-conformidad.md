---
spec: SPEC-0045
agente: jr-conformidad
n: 01
fecha: 2026-12-02
estado: completado
---

# SPEC-0045 · 01 · jr-conformidad

## Hecho

- `hardware/componentes/bom-v3.0.csv`: 172 filas (netlist de `hardware/v2` sin las 15 del canal 6 de la v2.0; 54 códigos LCSC), columnas de `estudio-coste-bom.csv`. Consulta 2026-12-02 con `jlc.py`; `precio_5` y `precio_50` = precio unitario del tramo de (uds. del código por placa × 5 o × 50), como en la v2.0. `montaje` «a mano»: J1, J3–J8, J10 (THT) y J2 (DEC-0021); 163 filas JLCPCB. Juntas y `attr` copiados de la v2.0 (mismas referencias y huellas).
- `campos-*.csv` (5): columnas `Tipo`, `Stock` y `Fecha` (vacías en TP, JP y H). Copiadas al esquema con `campos.py aplicar` (6 hojas, 348 campos ocultos nuevos, solo campos) y a la PCB con `sincronizar.py` (516 campos, 0 conexiones).
- `stock-salidas|conectores|sensores|expansion.csv`: Tipo, Stock, Precio y Fecha al día (2026-12-02; expansión con su `Cantidad_pedido`). Las 41 alternativas de `bloque-*.md` y de los `stock-*` se consultaron; las alternativas sin cambios no se detallan.
- Fichas con cantidades por placa, a 5 canales y precios del 2026-12-02: `BTT6050-1ERA.md` (25 / 50 uds), `BTT6030-2ERA.md`, `BSP752R.md` (25 / 50 uds), `M7.md`.

## Decisiones y desviaciones

- Las columnas `Tipo`, `Stock` y `Fecha` de los `campos-*.csv` pasan al esquema como campos ocultos: `campos.py revisar` compara toda columna de la tabla con el símbolo y no ignora ninguna. Si el stock se actualiza, hay que repetir `aplicar` y `sincronizar.py`.
- Ninguna principal se queda sin stock para 50 placas (el menor margen: TPS26632RGER, 127 uds para 50 placas; MVK 63V47, 332 para 50; BTT6050, 1 487 para 250). No hay equivalente *Basic* con el mismo valor, tensión, tolerancia y encapsulado para ninguna Extended (C513710 se buscó: todo 0805 100 V es Extended). No se aplica ningún cambio de compra (DEC-0007).
- Los precios han subido frente al 2026-11-23, sobre todo U1 TPS26632RGER (C1850278): 5,5182 / 4,2058 $ (5 / 50 placas) frente a 3,5279 / 2,6885 $; SHT40 1,6565 / 1,3059 (antes 1,3091 / 0,9606); TCA9554PWR 0,9389 / 0,6882; CL10A475KO8NNNC (C19666) 0,0382 / 0,0299. Bajan los de C12891, C19702, C15849 y C45783 (Basic). Impacto en el coste: lo calcula el paso 2.

## Verificación

- `campos.py revisar hardware/v2`: 182 piezas, 0 faltan, 0 distintos, 0 diferencias con la tabla.
- `verificar.py hardware/v2`: ERC 0, DRC 0, paridad 0 (antes de `sincronizar.py` daba 172 `footprint_symbol_field_mismatch`, por los campos nuevos solo en el esquema).
- Huellas que cambian frente a `main`: C1–C31, C33–C37, C39–C43, C45–C52, D1–D10, D12–D16, F1, J1–J8, J10, L1, Q1, R1–R30, R32–R36, R38–R42, R44–R49, R51–R55, R57–R61, R63–R67, R69–R79, SW1–SW7, U1–U11, U13–U18.

## Para validación

- Muestreo sugerido: `jlc.py` de C1850278, C534868, C165628, C7519, C318884 contra `bom-v3.0.csv`; tres filas de `campos-*.csv` contra el esquema.
- Los THT y J2 siguen en `bom-v3.0.csv` con su precio, para el BOM de materiales; el paso 2 los saca del montaje y de la carga Extended.
- Extended con cargo (montaje JLCPCB): 19 líneas. Suma de la BOM por placa, solo con montaje JLCPCB: 26,32 $ (5 uds) y 20,88 $ (50 uds); con los de «a mano»: 27,49 y 21,73 $.

## Pendiente

- Propuesta (coordinador / usuario): U1 TPS26632RGET (C2862529, la misma pieza en bobina de 250) cuesta 3,5783 $ (1–9 uds) y 2,7296 $ (30–249) frente a 5,5182 y 4,2058 de la RGER: −1,94 $ por placa con 5 uds y −1,48 $ con 50. No se aplica: stock 28 uds (cubre 5 placas, no 50) y el cambio de referencia exige una decisión de compra. Si se acepta para el pedido de 5 placas, solo cambia `LCSC Part#`/`MPN` de U1.
- U1 TPS26632RGER: 127 uds, 2,5 veces las 50 de un pedido de 50 placas; vigilar el stock antes de comprar.
