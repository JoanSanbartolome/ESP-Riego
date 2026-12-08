---
name: freerouting
description: Cómo correr Freerouting 2.6 sin interfaz sobre una copia de la PCB y qué medir de su resultado (SPEC-0048)
metadata:
  type: reference
---

- Freerouting 2.6.0 pide Java ≥ 21 y no hay en el sistema: JRE portable Temurin 25 (zip de Adoptium) y el jar de GitHub en la carpeta temporal; `java -jar freerouting-2.6.0.jar --gui.enabled=false -de placa.dsn -do placa.ses -mp 30 -l en > fr.log 2>&1` (el progreso solo sale en el log). Antes del DSN se bloquean pistas y huellas (`SetLocked(True)`); `pcbnew.ExportSpecctraDSN`/`ImportSpecctraSES` funcionan, y luego relleno y DRC JSON (`unconnected_items`). Por qué: el primer arranque perdió tiempo instalando Java y el *router* rehacía lo existente. Fuente: SPEC-0048 paso 1.
- Sin una capa: `(layer B.Cu (type power))` en el DSN; penalizarla: `-dr reglas.rules` con `(postroute off)` (con `on` el optimizador sigue tras `-mp` y el `timeout` lo mata sin SES); con B.Cu a coste 20 se estanca en ≈ 60 y cada pase tarda ≈ 100 s. No ve el `.kicad_dru`, la banda de 0,75 ni el margen al borde: da una cota de factibilidad, no un rutado; las «violations» del log son de la colocación. Por qué: un optimizador que no acababa. Fuente: SPEC-0048 paso 1.
- Clase de red en pcbnew 10: `GetEffectiveNetClass()` da un SwigPyObject inservible; se usa `item.GetNetClassName()` y las separaciones del `.kicad_pro`. `m_DRCEngine` no está expuesto: las reglas del `.kicad_dru` se reproducen (`rutado.py`, `separacion_dru`). Tampoco el `stackup` (descriptor sin métodos): `rutado.py capas4` parchea `(layers)` y `(stackup)` en el texto, y las áreas de regla de las huellas también pasan a In1/In2 (si no, `lib_footprint_mismatch`). Por qué: costó en SPEC-0048 pasos 1 y 2. Fuente: SPEC-0048; [[pcbnew-colocacion]], [[drc-reglas]].
