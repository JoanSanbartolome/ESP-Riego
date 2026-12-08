---
name: freerouting
description: Cómo correr Freerouting 2.6 sin interfaz sobre una copia de la PCB y qué medir de su resultado (SPEC-0048)
metadata:
  type: reference
---

- Java: no hay en el sistema. Freerouting 2.6.0 pide Java ≥ 21: JRE portable Temurin 25 (zip de Adoptium) y el jar de las *releases* de GitHub, todo en la carpeta temporal. Orden: `java -jar freerouting-2.6.0.jar --gui.enabled=false -de placa.dsn -do placa.ses -mp 30 -l en > fr.log 2>&1`; el progreso solo sale en el log («Auto-routing pass #N … (X unrouted …)»).
- Antes del DSN se bloquean las pistas y las huellas existentes (`SetLocked(True)`) en la copia; si no, el *router* las rehace. `pcbnew.ExportSpecctraDSN` y `ImportSpecctraSES` funcionan; tras importar, rellenar zonas y DRC de `kicad-cli` en JSON para contar `unconnected_items`.
- Para no usar una capa: `(layer B.Cu (type power))` en el DSN. Para penalizarla: `-dr reglas.rules` con `(postroute off)`; con `postroute on` el optimizador sigue tras el `-mp` y el `timeout` lo mata sin SES. Con B.Cu a coste 20 se estanca en ≈ 60 y cada pase tarda ≈ 100 s, más cada vez: se para a los 5 pases.
- Freerouting no ve el `.kicad_dru` (USB 0,5, IS_HS…), ni la banda de 0,75 de las analógicas, ni el margen al borde: su resultado es una cota de factibilidad, no un rutado. Las 83 «violations» del log son pin a pin de la colocación y no cuentan.
- Clase de red en pcbnew 10: `GetEffectiveNetClass()` devuelve un SwigPyObject inservible; se usa `item.GetNetClassName()` y las separaciones del `.kicad_pro` (JSON). El motor del DRC (`m_DRCEngine`) no está expuesto: las reglas del `.kicad_dru` hay que reproducirlas (`rutado.py`, `separacion_dru`).

Por qué: el primer arranque de SPEC-0048 perdió tiempo en instalar Java, en un optimizador que no acababa y en la clase de red. Relacionado: [[pcbnew-colocacion]], [[drc-reglas]].
