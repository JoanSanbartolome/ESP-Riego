---
id: DEC-0035
titulo: Puentes de VBUS sobre el cobre de U4 y de EN_BUCK hasta R9
fecha: 2026-12-07
estado: sustituida
modificada_por: [DEC-0039]
decide: usuario
specs: [SPEC-0047]
requisitos: [FAB-04]
---

# DEC-0035 · Puentes de VBUS sobre el cobre de U4 y de EN_BUCK hasta R9

## Contexto

En el segundo arranque del paso 3 de SPEC-0047 (parte `04-ing-diseno.md`, filas C14 y C15b del §4 del plan) quedan dos redes sin camino en F.Cu:

- **VBUS hasta C15 y U3-6.** El +5V sale de U3 por y 110,3 y baja por el único pasillo (x 137–138,9) hasta U4.3, C16, C17 y TP2. VBUS tiene que pasar por el mismo pasillo y cruza dos ramas de +5V. Todo queda sobre «B +3V3 U4», el cobre de disipación de U4, donde la spec no deja pistas.
- **EN_BUCK hasta R9.2.** La VIN_PROT de 0,25 mm que alimenta R9.1 y R14.1 encierra R9.2. C20 impide mover R14 y R15.

## Decisión

El usuario elige, el 2026-12-07:

- **VBUS.**
  - Cruza las dos ramas de +5V con dos puentes de B.Cu de 0,6 × ≈ 2 mm sobre «B +3V3 U4».
  - Antes de dejarlos se mide con `rutado.py cobre`: U4 sigue llegando a 440 mm² (Q05, Q13). Hoy tiene 451.
  - No se mueve ninguna pieza.
- **EN_BUCK.** Llega a R9.2 con un puente de B.Cu de 0,25 × ≈ 2,4 mm bajo esa VIN_PROT (y ≈ 121,5; x 148,8–151,2), fuera de la caja del buck y lejos de VIN_SENSE, con vías de GND junto a él.

## Consecuencias

- Modifica DEC-0022 (FAB-04): dos puentes más sobre el cobre de U4 y uno junto al buck.
- La fila FAB-04 de VIGENTES cambia en consecuencia.
- El §4 del plan pasa C14 y C15b de propuesta a cruce aprobado.
