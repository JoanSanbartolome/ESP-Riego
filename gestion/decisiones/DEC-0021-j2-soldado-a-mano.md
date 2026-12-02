---
id: DEC-0021
titulo: J2 (USB-C) fuera del montaje de JLCPCB, soldado a mano por el usuario
fecha: 2026-11-30
estado: modificada
modificada_por: [DEC-0024]
decide: usuario
specs: []
requisitos: [FAB-02, FAB-06]
---

# DEC-0021 · J2 (USB-C) fuera del montaje de JLCPCB, soldado a mano por el usuario

## Contexto

DEC-0019 deja sin rieles la placa y aplaza a la revisión DFM la confirmación para J2 y U5, que JLCPCB montaría al ras del borde (los términos del montaje piden 2,5 mm del cuerpo al borde, `estudio-coste.md` §7). J2 es el HRO TYPE-C-31-M-12 (C165948, Extended), SMD de 16 pines con 4 patas THT de la carcasa.

## Opciones consideradas

1. Que lo monte JLCPCB y confirmarlo en la revisión DFM (DEC-0019).
2. Sacarlo del montaje y soldarlo a mano: sin la pregunta de los rieles por J2 y sin el recargo de pieza Extended de JLCPCB. Inconveniente: los pads de señal son muy finos y hacen falta flux, punta fina y revisar puentes.

## Decisión

El usuario elige la 2 el 2026-11-27: «el conector J2 lo puedo soldar yo a mano».

## Consecuencias

- La regla de los rieles de DEC-0019 queda solo para U5. Las opciones para U5 sin rieles (Economic tal cual con nota en el pedido, U5 2,5 mm hacia dentro o soldarlo a mano) están consultadas al usuario el 2026-11-30, sin respuesta todavía.
- La BOM y el CPL de fabricación marcan J2 «a mano» y fuera del montaje; se aplica al preparar el paquete de fabricación (fase 5). La huella y la colocación no cambian.
- El coste por placa baja en el recargo de pieza Extended de J2; se recalcula con la BOM de la fase 5.
