---
spec: SPEC-0046
agente: ing-diseno
n: 02
fecha: 2026-12-03
estado: parcial
---

# SPEC-0046 · 02 · ing-diseno

## Hecho

- Paro antes de rutar porque U4 no llega con 1 oz (regla de la spec). `hardware/v2` está sin cambios.
- `herramientas/kicad/rutado.py`, nueva: `aplicar` (pistas, vías, rejillas de vías y zonas desde un JSON, sobre una copia, y rellena las zonas) y `cobre` (cobre de Q01–Q05 en F.Cu y B.Cu, con el método de `evaluar` y el margen de Q13/Q14). `--limpiar` cerraba Python sin mensaje con `Remove`; ahora usa `Delete`. `--help`: 25 líneas. README con dos filas.
- `docs/diseno/alimentacion.md` §10, riesgo 4: cobre medido de U4 y curva de R_θJA con su fuente.

## Decisiones y desviaciones

- **Cobre de U4** (copia, zonas de prueba sin tapar los pasillos que hay que rutar): F.Cu 168 mm² y B.Cu 532 (isla +3V3 en x 121,5–146, y 103–125), frente a 440 por cara (Q05 × Q13). Con todo F.Cu en +3V3 serían 602, pero lo impiden los pasillos de IS1–IS5, USB y VBUS (x 113–128), U3, C22, TP2 y los GND de C14–C21. Imagen: `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\s46_u4real.png`.
- **2 oz no cumple el criterio literal**, porque no cambia el área. Lo que se exige es R_θJA ≤ 80 °C/W (§3.9).
  - onsemi NCP1117 Rev. 31, fig. 21, p. 8 (SOT-223, 2 oz, una cara): 400 mm² → ≈ 76 °C/W, o sea T_J ≈ 122 °C; 625 mm² → ≈ 71.
  - Los 60 °C/W de §3.9 vienen de una placa JEDEC de 4 capas: son optimistas en 2 capas.
- **Coste de 2 oz:** JLCPCB no publica el recargo (*Copper Weight* y *In what cases will there be charged extra*, actualizadas el 2026-11-10). Solo pide pista y separación ≥ 0,16 mm, y la v2 tiene 0,2 como mínimo. El precio sale del presupuesto del pedido.
- **Resto, estimado sobre el plan:** BTT ≈ 350/330 mm² con islas BUS_24V en B.Cu; Q1 ≈ 320/275 con VIN_F en B.Cu; U1 y U2 llegan con el plano GND de B.Cu.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (415 sin conectar, sin rutar), paridad 0; `[auto]` 23 OK y 2 N/A.
- `rutado.py cobre hardware/v2`: las 9 fuentes FALTAN (placa sin rutar). Prueba del fragmento de `rutado.py` + `Generales.test_ayuda_y_compilacion`: 2 OK.
- `restricciones.py` y `colocacion.py evaluar`: no se han corrido, porque `hardware/v2` no ha cambiado.

## Pendiente

- **Usuario, U4. Elegir una opción** (las tres cambian D6 o DEC-0016, así que van a DEC):
  - (a) 2 oz con presupuesto, más la isla de B.Cu: T_J ≈ 120 °C según la curva.
  - (b) Q05 como área total F + B ≥ 4,4 cm² con vías y 1 oz (hoy 700 mm²); la T_J se mide en el prototipo.
  - (c) Mover U3, C22, TP2 y la columna de IS: queda fuera de esta spec.
- **Coordinador:** añadir a `test_kicad.py` la clase `Rutado` de `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37\scratchpad\frag_rutado.py` y `"rutado"` a `HERRAMIENTAS`.
- **Plan del paso 2** cuando se decida: C3 rot 270 en (184,75; 118,55); C2 rot 90 en (180,7; 110,9); D3 girada 180° en su sitio; islas BUS en B.Cu.
