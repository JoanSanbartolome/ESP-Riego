---
id: DEC-0023
titulo: v3.0 con 5 salidas: se quita el canal 6
fecha: 2026-12-02
estado: modificada
modificada_por: [DEC-0029, DEC-0040]
decide: usuario
specs: []
requisitos: [REL-01, REL-05, REL-06, REL-09, EXP-03, FAB-07, ALI-12]
---

# DEC-0023 · v3.0 con 5 salidas: se quita el canal 6

## Contexto

D1 se cerró con 6 salidas ampliables (DEC-0002) y EXP-03 con 6 pulsadores (DEC-0011). Con la colocación b4 aplicada y las reglas de diseño hechas (SPEC-0040, SPEC-0041), el usuario estudia la aplicación y ve que le bastan 5 salidas. La placa va justa de cobre para disipar (+10 % de margen) y de sitio en el borde inferior, junto a la entrada.

## Opciones consideradas

1. Seguir con 6 salidas.
2. 5 salidas, quitando el canal 6 (borne J9, en el borde inferior junto a J1): un BTT menos, más cobre para los que quedan en la fila de abajo y sitio libre junto a la entrada. Las 5 salidas siguen ampliables con el módulo de expansión (EXP-04).
3. 5 salidas quitando otro canal: deja el hueco lejos de la entrada, donde no hace falta.

## Decisión

El usuario elige la 2 el 2026-12-01 («no necesito 6 salidas, solo 5»), con el desglose que aprueba el 2026-12-02:

- Se quita el **canal 6** con todo lo suyo: borne, *high-side*, pulsador, LED, rueda libre, R_OL, C_OUT, R_SENSE, R_IS, C_IS, R_IN, R_DEN, R_PD y sus redes y GPIO.
- La alimentación y la entrada no se redimensionan: el límite de uso de 3,5 A es de la suma de las salidas (ALI-12) y el limitador común (ALI-13) no depende del número de canales.
- La placa pasa a llamarse **v3.0**. Se sigue trabajando en `hardware/v2`; el estado con 6 salidas queda en la etiqueta de git `v2.0`.
- La colocación parte de b4 sin el canal 6 y aprovecha el hueco donde ayude; el usuario aprueba la imagen antes de aplicarla.

## Consecuencias

- `docs/02`: §1, §2, §3, REL-01, REL-05, REL-06, REL-09 (canales 1–3 arriba y 4–5 abajo), EXP-03 (5 pulsadores), FAB-07 (6 polos en el superior y 4 en el inferior), ALI-12, §6 y D1 y D4 de §7. ALI-13 no cambia.
- `docs/diseno/` (`salidas.md`, `mcu.md`, `conectores.md`, `sensores.md` si cita los canales), el esquema, la PCB, `restricciones.csv`, `colocacion-reglas.csv` y la BOM, en las specs de la v3.0.
- El rutado se hace sobre la v3.0.
