---
spec: SPEC-0036
agente: ing-diseno
n: 01
fecha: 2026-11-27
estado: completado
---

# SPEC-0036 · 01 · ing-diseno

## Hecho

- `docs/diseno/alimentacion.md`: §0 (tabla del resumen; §1 no lleva datos de U1), §3.13.1 y §7 (fila de U1, fecha de la consulta y nota «Alternativa de U1»): alternativa TPS26632RGET (C2862529); TPS26633RGER y TPS26631RGER, descartadas con el motivo.
- `hardware/componentes/TPS2663.md` (cabecera, «Alternativas», «Aprovisionamiento» y «Variante elegida») y `bloque-alimentacion.md` (fila de U1 y lista de alternativas): lo mismo.
- `docs/diseno/estudio-coste.md`: l. 54 (stock de U1) y fila 8.9 de §9 (aceptada y aplicada). No estaba en los entregables; sin el cambio decía «sin alternativa».
- `hardware/v2/esp-riego.kicad_sch`: texto de BUS_24V «24 V tras U1, ≤ 4,57 A (ALI-13)», mismo UUID y posición. Imagen: `scratchpad\s36\raiz.png` y `raiz_bus.png`.
- `herramientas/kicad/hoja.py`: `extraer` lee el `justify` de los textos (`""` si no hay, centrado) y `generar` omite el `justify` cuando es `""`. Sin la clave, sigue con `left bottom`. README: formato de `textos`, la ida y vuelta, y que el giro de los textos no se lee.
- Prueba: `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\s36\prueba\`: `fragmento_test_raiz_ida_y_vuelta.py` (método para la clase `Hoja`, tras `test_raiz`), `test_kicad.py` (la batería con el método ya insertado, antes de `test_netlist_plan`) y `correr_fragmento.py` (lo corre sin tocar el repositorio).

## Decisiones y desviaciones

- RGER = RGET: SLVSE94G, *Package Option Addendum* pp. 1-2 (pp. 43-44 del PDF): el mismo encapsulado RGE-24, NIPDAU, MSL 1, −40…125 °C y marcado «TPS 26632»; 3000 frente a 250 por bobina. *Pack Materials* p. 1 (p. 47 del PDF): la misma cavidad y el pin 1 en Q2. Pulso 2× de la 26631/26633: tabla de comparación, p. 2.
- `jlc.py`, 2026-11-27: C1850278 37 uds, 3,5334 $ (3,0057 a 10); C2862529 34, 3,5792 $ (3,0466 a 10); C1850275 4, 14,53 $; C1850273 161, 10,92 $. RGER bajó de 93 a 37 desde VAL-0032-01: entre las dos suman 71.

## Verificación

- `verificar.py hardware/v2`: ERC 0; DRC 0, con 448 sin conectar aparte; paridad 0; `[auto]` 23 OK y 2 N/A.
- Ida y vuelta sin UUID, con el `hoja.py` nuevo: raíz, alimentacion, conectores, sensores, mcu y salidas, 0 líneas distintas. canal: 90, solo `#PWR` renumeradas (límite ya conocido del README). Antes del cambio, la raíz daba 3 líneas (`left` → `left bottom`).
- Fragmento sobre el repositorio: OK. Mutación (`extraer` sin `justify`, en un repositorio falso `scratchpad\s36\falso`): falla la comparación del archivo, elemento 648 (`left bottom` ≠ `left`); salida en `prueba\mutacion.txt`.
- `python -m unittest herramientas/pruebas/test_kicad.py` sin el método, 70 OK; con el método, 71 OK (`prueba\correr_todo.py`, 432 s).

## Para validación

- La raíz cambia en una sola línea, el texto. El cajetín sigue con la fecha 2026-11-19.

## Pendiente

- Coordinador: añadir el método a `herramientas/pruebas/test_kicad.py` (está fuera de mi zona), desde el fragmento o copiando `prueba\test_kicad.py`.
- Fase 5: reservar el stock de U1 (RGER y RGET) antes del pedido. La BOM de `fabricacion/` sigue con RGER, que no cambia.
