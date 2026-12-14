---
id: DEC-0040
titulo: Sin pulsadores manuales en la placa: se retira EXP-03 y se quitan SW3–SW7, U18, R79 y C52
fecha: 2026-12-14
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0047]
requisitos: [EXP-03, FAB-07, MCU-05, FW-04]
---

# DEC-0040 · Sin pulsadores manuales en la placa

## Contexto

EXP-03 (prioridad S; DEC-0011 y DEC-0023) pedía 5 pulsadores en la placa, uno por salida y en fila en el centro, leídos por el firmware a través de un TCA9554 (U18, DEC-0013). En el rutado de SPEC-0047, la fila central y U18 ocupan sitio, y `BTN_INT` es uno de los cruces que no caben bajo U5 (nudo N2, `docs/diseno/rutado/paso6c-pendiente.md` §1). Los pulsadores solo se alcanzan con la caja abierta, y las salidas se accionan igual desde Home Assistant.

## Opciones consideradas

- **Quitar los pulsadores y su lector (elegida).** Quita SW3–SW7, U18 (TCA9554PWR), R79 (10 kΩ, *pull-up* de `BTN_INT`) y C52 (100 nF). Las redes BTN1–BTN5 y `BTN_INT` desaparecen y GPIO39 queda libre.
- **Quitar los pulsadores y dejar U18** como expansor de E/S libre: conserva el coste de U18 y su sitio sin ningún uso definido.
- **Mantenerlos** y resolver N2 moviendo R34: es lo que el usuario había decidido ese mismo día, antes de esta decisión.

## Decisión

Decidida por el usuario el 2026-12-14: **se retira EXP-03 y se quitan SW3–SW7, U18, R79 y C52, con las redes BTN1–BTN5 y `BTN_INT`.** Se quedan los pulsadores RESET y BOOT (SW1 y SW2, MCU-04), y R13/D4, que no son de este bloque. El cambio se hace dentro de SPEC-0047, antes de seguir con el grupo 4 del rutado.

## Consecuencias

- **Requisitos:** `docs/02` v0.14. EXP-03 pasa a §9, «Requisitos retirados». Cambian §1, §2, §3, §6 (se quita la prueba de los pulsadores) y D4 de §7, que queda «sin pulsadores». En FAB-07 se quita la frase de los pulsadores, y H9 se queda solo con KIC-02.
- **Coste:** baja en ≈ 1,5 $ por placa con 5 uds (U18 y su línea *Extended*, DEC-0013) y en los 5 pulsadores TS-1187A.
- **Pines:** GPIO39 queda libre. Quedan libres GPIO1, 2, 8, 17, 18, 37 y 39.
- **Bus I²C de la placa:** queda solo el SHT40 (0x44). R24 y R25 no cambian.
- **Firmware (FW-04):** sin componente `pca9554` ni `binary_sensor` de pulsadores. El accionamiento manual se hace desde Home Assistant.
- **Layout:**
  - Se borran las huellas y sus pistas de los pasos 6c, `u18`, y del paso 5.
  - R13/D4 se quedan donde las dejó el parte 14.
  - N2 pierde el cruce de `BTN_INT`, así que hay que volver a comprobar si R34 todavía tiene que moverse.
- **Sustituye** a DEC-0013 y **modifica** DEC-0011 y DEC-0023 en la parte de EXP-03.
