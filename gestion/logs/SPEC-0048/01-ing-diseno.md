---
spec: SPEC-0048
agente: ing-diseno
n: 01
fecha: 2026-12-08
estado: completado
---

# SPEC-0048 · 01 · ing-diseno

## Hecho

- `docs/diseno/rutado-diagnostico.md`: mapa de 53 cortes con capacidad y demanda (§2), 11 cuellos con su causa (§3), cruces pendientes de los partes 04–06 frente a los cuellos (§4) y Freerouting en 3 variantes (§5).
- `docs/diseno/rutado-diagnostico.png`: regiones, barreras y cortes coloreados por saldo, con C1–C11.
- `docs/diseno/rutado/diagnostico-cortes.json`: los cortes y su demanda, para volver a medir tras cada cambio.
- `herramientas/kicad/rutado.py pasillos` (+ fila del README): cuenta los carriles libres de cada corte con la separación de clase y del `.kicad_dru`, y devuelve el código 1 si a alguno le faltan.

## Decisiones y desviaciones

- La demanda se fija por regiones (pads a cada lado de una barrera), no por *airwires* (§1). Es un criterio mío, y es lo que más pesa en los saldos.
- Las reglas del `.kicad_dru` están copiadas en `separacion_dru`, porque pcbnew no expone el motor del DRC en Python. Si cambia el `.kicad_dru`, hay que cambiarla.

## Verificación

- `rutado.py pasillos`: 53 cortes, 9 con saldo negativo. hardware/v2 sin cambios: `diff` vacío; la M del `.kicad_pro` en el estado es solo de fecha, y ya estaba antes de empezar.
- Freerouting sobre copias en la carpeta temporal (`s48_fr/`), importado con `ImportSpecctraSES` y pasado por el DRC de `kicad-cli`. A: 14 sin conectar; F: 69; C: parado sin SES (§5).
- Checklist de layout v12, «Señales»: los 3 puntos `[juicio]` no aplican, porque este paso no ruta.

## Para validación

- Casos de prueba para `pasillos` en `herramientas/pruebas`: VP3 en x 119,425 da 0 huecos y en 119,40 da 4 (USB 0,5, error hacia fuera); C03 da 0 (Power_In); W01 en B.Cu con `ignorar: ["GND"]` da 43; N09, limitado por «F BUS tronco» (0,6).
- No comprobado: la demanda de C7 y C10 depende del camino que se elija en el paso 3.

## Pendiente

- Para el usuario, en el paso 3 y con su DEC si se aceptan: C5 y C6 (D4 ≤ 3 mm no deja cruzar la columna, de 3,7 mm, a +3V3 ni a +5V); C2 (R33/R34 en la banda IS); C4 (intercambiar LIM_EN y LIM_FLT, MCU-05); C1 y C8 (ramales del filtro de DEC-0031); C3 (rellenos de SPEC-0046).
- El JRE y el jar de Freerouting y el script de la imagen superpuesta están solo en la carpeta temporal. Si el paso 3 los necesita, se pasan a `herramientas/kicad/`.
