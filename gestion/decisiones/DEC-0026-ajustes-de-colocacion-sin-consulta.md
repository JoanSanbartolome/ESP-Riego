---
id: DEC-0026
titulo: Ajustes de pocos milímetros sin consultar al usuario
fecha: 2026-12-03
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0046]
requisitos: [FAB-02]
---

# DEC-0026 · Ajustes de pocos milímetros sin consultar al usuario

## Contexto

El usuario aprueba la colocación con una imagen antes del rutado (DEC-0001, DEC-0016). En SPEC-0046 se le consultaron dos movimientos pequeños que pedía el datasheet: C3 junto a IN_SYS de U1 y C9 junto a BOOT de U2, con L1 desplazada 1 mm. Las specs solo permitían ajustes de ≤ 1 mm.

## Decisión

El usuario decide el 2026-12-03 que no hace falta preguntarle por cambios de pocos milímetros en los componentes que sirvan para ajustar la red de desacoplo o para cumplir lo que piden los datasheets de las piezas.

- **Sin consulta.** Desplazar o girar hasta 3 mm (cifra del coordinador para «pocos milímetros»):
  - un pasivo de desacoplo, de *bootstrap*, de filtro o de realimentación hacia el pin al que sirve;
  - o una pieza vecina que estorbe.

  Sirve para cumplir el *layout* recomendado del datasheet, la tabla de restricciones o una regla de colocación.
- **Condiciones:**
  - el parte cita cada pieza movida, con su desplazamiento y su motivo (página del datasheet o regla);
  - `colocacion.py evaluar` no da obligatorias nuevas;
  - el cambio se ve en la imagen del rutado.
- **Se sigue consultando:**
  - mover un CI, un conector, un elemento de fabricación (taladros, bordes) o una pieza del *floorplan* más allá de 1 mm;
  - cualquier movimiento de más de 3 mm;
  - todo lo que cambie el coste, un requisito o una decisión.

## Consecuencias

- Las specs de rutado permiten estos ajustes sin ampliar el alcance; el coordinador informa de ellos al usuario en el resumen del paso.
- Las aprobaciones de colocación con imagen (DEC-0016) siguen igual para el resto.
