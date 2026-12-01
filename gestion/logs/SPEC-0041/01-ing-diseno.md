---
spec: SPEC-0041
agente: ing-diseno
n: 01
fecha: 2026-11-30
estado: completado
---

# SPEC-0041 · 01 · ing-diseno

## Hecho

- `hardware/v2/esp-riego.kicad_pro`. Clases (ancho / separación / vía): Default 0,25 / 0,2 / 0,6-0,3 (FAB-03); Power 0,6 / 0,2 (`+5V`, `+5V_BUCK`, `VBUS`, `U2_SW`); Power_In 2,0 / 0,6 (`VIN_RAW`, `VIN_F`, `VIN_PROT`, `BUS_24V`); Salidas 1,2 / 1,0 (`/Salidas/Canal*/OUT`). Las asignaciones van por patrón, como K01–K03 de `colocacion-reglas.csv`. KiCad da 151 Default, 4 Power, 4 Power_In y 6 Salidas. La clase de cada red está en `…\scratchpad\s41_clases.csv`. Reglas del tablero: agujero a cobre 0,25 → 0,28, agujero a agujero 0,25 → 0,45, texto 0,8 → 1,0 de alto y 0,08 → 0,15 de trazo. Anchos predefinidos: 0,25 / 0,5 / 0,6 / 1,0 / 1,2 / 2,0.
- `hardware/v2/esp-riego.kicad_dru`: 9 reglas, cada una con su origen. Se conserva la de serigrafía, que ahora solo exime frente al contorno exterior (VAL-0040-02). Las demás: U2_SW 0,3; USB 0,5 a otras redes, fuera de los patios de J2, U6 y U5; IS_HS 0,6; Power_In 0,6, con excepción a 0,2 dentro del patio de U1 y U2 («la de la huella»); anillo de los pads THT ≥ 0,18; H1–H4 a 0,8 (Ø 8 mm); Salidas 1 mm y 0,6 mm en pads y patios de U7–U12, R57–R62 y C33–C38 (DEC-0008).
- `hardware/v2/esp-riego.kicad_pcb`: 3 áreas de regla. Las coordenadas están en `restricciones.csv`, filas «Antena de U5» e «Isla y puente».
  - «Antena U5»: la de la huella, 21 × 48 mm, en todas las capas de cobre, sin pistas, vías, pads ni relleno.
  - «Isla SHT40»: en F.Cu y B.Cu, sin vías ni relleno, 99,9 mm², hasta y = 146,5.
  - «Ranura isla»: en Edge.Cuts y sin restricciones; solo marca la ranura para la regla de serigrafía.
- `docs/diseno/restricciones.csv`: 66 filas de los 5 bloques, con las columnas de la herramienta más `Elemento`, `Clase`, `Comprueba` y `Origen`. Las 20 filas que describen piezas o zonas, y no redes, dejan `Red` vacía, y `restricciones.py` las salta.

## Decisiones y desviaciones

- Fuente de JLCPCB: «PCB Capabilities», https://jlcpcb.com/capabilities/pcb-capabilities, consultada el 2026-11-30, 2 capas y 1 oz. Valores: pista y separación 0,10; vía 0,15 / 0,25, con el taladro de 0,3 sin sobrecoste; anillo de PTH ≥ 0,18; PTH a pista 0,28; agujero a agujero de pads 0,45; cobre a borde y a ranura 0,2; texto de 1,0 con trazo de 0,15. Ninguna regla del tablero queda por debajo de estos valores. El anillo general sigue en 0,15 por las vías de FAB-02 (JLCPCB pide corona = taladro + 0,1); los pads THT de componentes llevan 0,18 por regla propia.
- Los anchos mínimos no van en el `.kicad_dru`. OUT_n tiene ramas de 0,25 (R_OL) y 0,6 (C_OUT), VIN_PROT tiene la rama del buck a 0,6 y el DRC no las distingue. Los mide `restricciones.py`. Una prueba confirma que el ancho de una clase no lo comprueba el DRC.
- Serigrafía (VAL-0040-02): el contorno exterior y la ranura son un solo polígono, pero el DRC lo parte en tramos. `!B.intersectsArea('Ranura isla')` deja la comprobación frente a la ranura. Las Gerber de Edge.Cuts, F.Cu y B.Cu y `contorno.py medir` salen iguales con el área y sin ella.
- Las reglas de separación van de menor a mayor y cada excepción va detrás de su regla, para que una regla pequeña no rebaje a una clase mayor. La prueba `sw_vinprot_0.45` (Power_In manda sobre U2_SW) lo confirma.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (448 sin conectar, aparte), paridad 0. Puntos `[auto]`: 23 OK y 2 N/A (zonas y restricciones, sin pistas).
- `restricciones.py hardware/v2 docs/diseno/restricciones.csv`: 46 filas, 0 fallan, 46 sin datos. Todas casan con alguna red y todas están sin rutar.
- Pruebas de disparo: 39 casos, 0 fallan. Script en `…\scratchpad\s41_disparo.py`, salida en `s41_disparo.txt` y copias en `s41_disparo\v2_<caso>`. Una pista de Salidas da error a 0,8 mm y no a 1,0. Una vía en la isla da error en y 137,5, 143 y 146,0, y no en 147,0. Con el `.kicad_dru` anterior, `silk_J2_ranura` no daba aviso.
- Imagen de las áreas: `…\scratchpad\s41_areas.png`, con `…` = `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37`.
- Para validación: «Ranura isla» está en Edge.Cuts, que no es capa de cobre. kicad-cli y pcbnew la leen y la usan; el diálogo de zonas del editor no se ha probado.

## Pendiente

- Spec de rutado: `restricciones.py` toma la pista más estrecha de cada red y mide contra todas las demás redes. Con eso, fallarán OUT_n, VIN_PROT, +3V3 y +5V (ramas más estrechas que el tronco) y los pares USB e I2C_EXP (por eso su fila lleva 0,2 como primera cifra). Hace falta que la herramienta admita tramos o filas por pad antes de rutar.
- Propuesta: llevar `s41_disparo.py` a `herramientas/kicad/` (por ejemplo, `reglas.py disparo`) con su prueba, si las reglas se van a volver a tocar.
