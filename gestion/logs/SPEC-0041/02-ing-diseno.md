---
spec: SPEC-0041
agente: ing-diseno
n: 02
fecha: 2026-12-01
estado: completado
---

# SPEC-0041 · 02 · ing-diseno

Corrección de VAL-0041-01, hallazgos 01 a 04.

## Hecho

- `hardware/v2/esp-riego.kicad_dru`. (-01) Las excepciones de Salidas, de Power_In en U1 y U2 y de USB se aplican ahora solo a pads: `X.Type == 'Pad' && X.memberOfFootprint(...)` en lugar de `intersectsCourtyard`. El comentario explica por qué no se escribe «o está en su patio» de DEC-0008. (-02) «U2_SW: 0,3 mm» pasa a «Q1_G, U2_SW y U2_BOOT: 0,6 mm», con el cálculo. (-03) La cabecera lleva la URL y la fecha de JLCPCB y la tabla del tablero frente a JLCPCB.
- `docs/diseno/alimentacion.md` §8 (-02): la fila SW pasa a 0,6 mm. Filas nuevas, con el criterio de Power_In e IS_HS (IPC-2221 B2, 0,6 mm de 31 a 100 V): U2_BOOT ≤ 53,3 + 5,0 = 58,3 V (VCC = 5 V, p. 21) y Q1_G ≤ 53,3 − 14,25 = 39,1 V (D1, V_Z mín., p. 2).
- `docs/diseno/restricciones.csv` (68 filas): filas U2_BOOT y Q1_G, y SW a 0,6 mm. I2C_EXP cita las reglas nuevas y OUT_n añade «solo frente a esos pads». USB respeta la preferencia de §12 por el par de 90 Ω y marca lo que es del autor de la tabla (-04).
- `docs/diseno/mcu.md` §12 (-04): nota tras la tabla con las dos diferencias de la fila USB del CSV y su porqué.

## Decisiones y desviaciones

- Excepción por huella (-02): los pads 7 (BOOT) y 8 (SW) de U2 quedan a 0,45 mm del EP (GND). Quitando las dos redes de la excepción salen exactamente esos 2 errores. Quedan bajo «la de la huella», como el pin 2 (VIN). Q1, D1, R1, C9 y L1 cumplen 0,6 mm sin excepción.
- U2_BOOT frente a SW (5 V) también pide 0,6 mm: el DRC no distingue esa pareja, y el lazo BOOT–C9–SW cabe así.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (448 sin conectar, aparte), paridad 0. Puntos `[auto]`: 23 OK y 2 N/A. `restricciones.py`: 48 filas, 0 fallan, 48 sin datos.
- Disparo: 50 casos, 0 fallan, sobre una copia del repositorio (`…\scratchpad\s41_disparo.py`, salida en `s41_disparo2.txt`). Casos nuevos:
  - `exc_larga_U7`: OUT1 entra 0,2 mm en el patio de U7 y sigue 11 mm fuera; la GND paralela a 0,8 mm da «Salidas: 1 mm».
  - `zona_U7`: el relleno GND que entra en el patio queda a 0,999 mm de OUT1.
  - `zona_U1`: la pista VIN_PROT que sale de U1 queda a 0,598 mm del relleno; `pista_U1_gnd_0.2`: la pista GND a 0,2 mm da error.
  - Q1_G, U2_BOOT y U2_SW: error a 0,5 mm y nada a 0,6. Siguen exentos `powerin_U1_0.25`, `usb_pad_J2_0.3` y los pads de C33 y U7 a 0,65–0,7 mm.
- Control con el `.kicad_dru` de d7b51e0: fallan `exc_larga_U7`, `zona_U7` (0,598), `zona_U1` (0,199) y los tres de 0,5 mm.
- El script relee la PCB guardada y avisa si pcbnew cambia la red de una pista. La pista de `s_pista_u1b.py` pisa el pad GND de C4 y pasa a GND al guardar: se cambió por una salida desde el pad 1. El DRC va con `--all-track-errors`. `…` = `C:\Users\josan\AppData\Local\Temp\claude\2c54f79e79dd3002\95104936-c849-4b28-b780-77f9a4d8ac37`.

## Pendiente

- Sigue el pendiente del parte 01: `restricciones.py` tiene que admitir tramos antes de rutar, y conviene llevar el script de disparo a `herramientas/kicad/`.
