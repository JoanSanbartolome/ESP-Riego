---
id: DEC-0022
titulo: Interpretación de FAB-04 y enfoque de capas del rutado
fecha: 2026-12-01
estado: sustituida
modificada_por: [DEC-0027, DEC-0028, DEC-0030, DEC-0032, DEC-0034, DEC-0035, DEC-0036, DEC-0039]
decide: usuario
specs: []
requisitos: [FAB-04, FAB-01, MCU-02, AMB-02, REL-05]
---

# DEC-0022 · Interpretación de FAB-04 y enfoque de capas del rutado

## Contexto

FAB-04 pide «plano de GND continuo en ambas caras con cosido de vías; sin cortes bajo el buck ni bajo las señales analógicas». En 2 capas, los cálculos térmicos piden cobre de otras redes en la cara inferior: ≥ 300 mm² de BUS_24V en la pestaña VS de cada BTT, con sus vías térmicas a un polígono BUS_24V (`salidas.md` §11), y ≥ 4 cm² por cara en la pestaña de U4 (`alimentacion.md` §8). Con esos polígonos, FAB-04 no se cumple al pie de la letra.

## Opciones consideradas

1. FAB-04 literal: GND en toda la cara inferior. Incompatible con el cobre térmico de los BTT y de U4 con 1 oz.
2. FAB-04 interpretado: plano de GND continuo bajo el buck y bajo las señales analógicas, con franjas de potencia en los bordes.

## Decisión

El usuario elige la 2 el 2026-12-01, junto con el enfoque de rutado que le explicó el coordinador:

- **B.Cu:** plano de GND de referencia, con pocas pistas y cortas. Excepciones: los polígonos BUS_24V bajo cada fila de BTT (franjas de los bordes superior e inferior) y el cobre de la pestaña de U4.
- **F.Cu:** componentes y casi todo el rutado; los huecos, rellenos de GND y cosidos a B.Cu con vías.
- Un solo GND, sin separar potencia y analógica; cada bucle de corriente se cierra en local y baja al plano junto a su pieza.
- Sin cortes del plano bajo el buck (U2, L1, C7, C8, C11, C12, C22), bajo las señales analógicas (VIN_SENSE, LIM_IMON, IS1–IS6, con su camino al módulo) ni bajo el par USB.
- Sin cobre en la zona de la antena de U5 (todas las capas) ni relleno o vías en la isla del SHT40 y su puente.
- Cosido de vías alrededor de la zona de la antena, a lo largo del borde, junto a J1, D2, U1 y U2 y en el retorno de cada borne de salida.

## Consecuencias

- FAB-04 se lee como «plano de GND continuo bajo el buck y bajo las señales analógicas, con cosido de vías; la cara inferior es GND salvo las franjas de potencia de los BTT y el cobre de U4». El texto de `docs/02` no cambia.
- Las specs de rutado y su validación comprueban FAB-04 con esta lectura.
