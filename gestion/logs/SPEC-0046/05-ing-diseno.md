---
spec: SPEC-0046
agente: ing-diseno
n: 05
fecha: 2026-12-03
estado: completado
---

# SPEC-0046 · 05 · ing-diseno (correcciones de VAL-0046-01)

## Hecho

- -01: GND en F.Cu y vías de cosido de 0,3 / 0,6 junto al pad 2. En J4–J6, 2 × 2 vías entre el pad 2 y el ánodo de D12–D14, fuera de «B BUS arriba». En J7, J8 y J1, zonas nuevas «F GND borne 4/5» y «F GND J1» con 3, 3 y 4 vías. Todas a 2,1–3,9 mm del centro del pad.
- -03: opción 1, ensanchar. «F VIN_PROT C2» (prioridad 7) va de la región A a C2-1, y la vía GND de C2-2 pasa arriba. «F BUS C45» y «F BUS C46» crecen a 3,0 × 4,6 mm, con 2 vías centradas cada uno. Motivo: §8 y la tabla ya ponen C2 en el nodo de entrada, y así C2 queda a baja inductancia de IN de U1 en el *fast-trip* (§3.13). No cambia ningún documento.
- -04: `rutado.py cobre` cuenta solo las islas unidas al pad mayor, con F y B unidas por las vías y los pads THT (`_unido`). Parche de la prueba `Rutado`: `…/scratchpad/parche_tests_paso3.py <test_kicad.py> <salida>`. Sin vías da `FALTA U4 … B 0`; con 8 vías en la pestaña, B 532. La mutación del validador ahora da U4 99/440, FALTA.
- -05: 3 × 3 vías a 1,0 mm en el EP de U1 (SLVSE94G p. 39). -06: nota en Q13 de `colocacion-reglas.csv` («tras rutar manda `rutado.py cobre`»). -08: «F SW» empieza en x 158,025, a 0,45 mm del EP.
- -07: con el cobre unido, U4 bajaba a 440/440, porque 3 mm² de +3V3 en F son pads sin rutar. Lo arregla «F +3V3 U4 norte», de 136,0–140,6 × 100,8–104,3, junto a TP2.
- «B VIN_F Q1» queda como estaba (DEC-0027). No se ha movido ninguna huella. `rutado-potencia.png` rehecha.

## Verificación

- `verificar.py`: ERC 0; DRC 0, con 255 sin conectar fuera del alcance; paridad 0; [auto] 25 OK. `restricciones.py`: 53 filas, 0 fallan.
- `rutado.py cobre` (solo el cobre unido), 9/9:

  | U7 | U8 | U9 | U10 | U11 | Q1 | U1 | U2 | U4 |
  |---|---|---|---|---|---|---|---|---|
  | 339/330 | 395/330 | 455/330 | 354/330 | 418/330 | 326/275 | 441/330 | 556/315 | 455/440 |

- Ancho útil con `a13_maxw.py` del validador: hasta C2.1 2,45 mm, hasta C45.1 2,51 mm y de U11 a C46.1 2,51 mm. El tronco a U10/U11 sigue en 2,01 mm.
- `evaluar`: 0 solapes, serigrafía sin fallos y 43 objetivos, como antes. Queda Q13 U1 326/330, ya anotada.
- `disparo.py`: 73 casos, 0 fallan. `test_kicad.py` con el parche: 83 OK (los pasó el coordinador: el agente se paró antes de completarlo).

## Pendiente

- Coordinador: aplicar `parche_tests_paso3.py` a `herramientas/pruebas/test_kicad.py`, que está fuera de mi zona.
