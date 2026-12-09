---
id: DEC-0027
titulo: Cobre de Q1 en B.Cu como excepción al plano GND
fecha: 2026-12-03
estado: modificada
modificada_por: [DEC-0039]
decide: usuario
specs: [SPEC-0046]
requisitos: [FAB-04, AMB-02, ALI-01]
---

# DEC-0027 · Cobre de Q1 en B.Cu como excepción al plano GND

## Contexto

DEC-0022 deja B.Cu como plano GND, con dos excepciones: los polígonos BUS_24V bajo los BTT y el cobre de U4. En SPEC-0046, Q1 (MOSFET de entrada) solo tiene 85 mm² de VIN_F en F.Cu, frente a los 275 que pide su margen térmico (DEC-0016). Por eso el rutado añade el polígono «B VIN_F Q1» en B.Cu (244 mm², x 178,6–192,2, y 141,5–159,5). La spec lo permitía, pero DEC-0022 no (VAL-0046-01-02).

## Decisión

El usuario acepta el 2026-12-03 añadir el cobre de VIN_F bajo Q1 en B.Cu a las excepciones de DEC-0022. La isla no puede quedar bajo el buck ni bajo las señales analógicas.

## Consecuencias

- Modifica DEC-0022: B.Cu es GND, salvo los polígonos BUS_24V bajo los BTT y el cobre de U4 y de Q1.
- La fila FAB-04 de VIGENTES cambia en consecuencia.
- Las validaciones del rutado comprueban que la isla de Q1 sigue lejos del buck y de las señales analógicas.
