---
spec: SPEC-0048
agente: ing-diseno
n: 02
fecha: 2026-12-08
estado: parcial
---

# SPEC-0048 · 02 · ing-diseno

## Hecho

- `herramientas/kicad/rutado.py`: `estilo` (F1–F7 y F10; incluye lo de `angulos`), `generar` (rutas, pares, serpentina; geometría en `_forma.py`, nuevo), `longitud`, `capas4`, `margen --plano` y `aplicar` con In1/In2 y nombres locales. README con sus filas.
- `docs/diseno/rutado-diagnostico.md` §7 Forma: inventario (301 fallos: 146 de SPEC-0046 y 155 de SPEC-0047), pila de 4 capas, impedancia por dos métodos y muestra. Guía v1.1: §1 (notas), §3.1, §3.2, §3.4, §3.5, §3b y §4.
- Muestra (`docs/diseno/rutado/muestra-estilo.gen.json` → `muestra-estilo.json`) e imagen `docs/diseno/rutado-estilo.png`, que el usuario aprueba antes del paso 3. `hardware/v2` no se ha tocado.

## Decisiones y desviaciones

- Par a 0,30 / 0,20 mm: 91,1 Ω (diferencias finitas) y 89,9 Ω (Hammerstad-Jensen + IPC-2141A). Igualación con 1 onda de h 1,925 entre J2 y U6, porque la ventana de las dos orientaciones es de 0,19 mm (§7.4).
- **DEC-0038, 4, «uniones iguales»:** no cabe con el orden B7-A6-A7-B6 y talones ≤ 3,5 (D+ 3,0 mm, D− 5,78). Sí se cumple ± 1 mm en las dos orientaciones (+0,906 / −0,901).
- 3 F3 aceptados en la muestra: la vuelta de D+ en J2 (2 × 0,354, por geometría) y USB_DM junto a U5.13 (0,495; se va al alinear R21 en el paso 3).

## Verificación

- `verificar.py` de la copia de 4 capas con la muestra: ERC 0, DRC 0 errores, 1 aviso (`via_dangling` de VBUS, que ya estaba) y 174 sin conectar, paridad 0. Igual que la copia sin muestra.
- `estilo` en USB_* e IS1: de 41 a 3. `margen` de IS1 sobre In1: mínimo 0,77 mm y 0 mm por debajo, igual que antes. Sobre B.Cu, por debajo de 0,75 pasa de 9,46 a 10,71 mm (§7.4).
- `test_kicad` (Rutado y ayuda): OK; `--help` de las subórdenes ≤ 29 líneas. Memoria: `gestion.py comprobar` da 0 incidencias (119 líneas).

## Casos de prueba de `estilo` (`hardware/v2` en b935180, `--redes <red>`, `--json-salida`: `regla`, `x`, `y`, `detalle`)

- F1: BUS_24V, F.Cu (150,4; 135,9), «tramo a 3.58°». F2: +5V_BUCK (166,8; 120,0), «giro de 90°». F3: +3V3 (110,775; 107,975), «tramo de 0.672 mm … (mín. 0.750)». F4: IS2 (132,55; 96,65), «cambio de carril de 0.250 mm … (diente)».
- F5: +3V3 (111,51; 101,3), «vértice dentro de U5.2 a 250.0 µm». F6: +3V3 (132,5; 108,9), «vía a -0.053 mm de C21.1». F7: EN (113,3; 102,42), «fuera de la rejilla».
- **F10, sintético** (en `hardware/v2` no hay ninguno): en una copia, I2C_SDA de 0,25 en F.Cu, de (112; 114) a (118; 114), más una rama de (115; 114) a (116,7321; 113). Da F10 «unión de 3 tramos en ángulo agudo (30°)», F1 y F7, con código 1. Sin la rama, 0 fallos y código 0.

## Pendiente

- Usuario: calculadora de JLCPCB (JLC04161H-7628, diferencial, L1 sobre L2, 90 Ω, S 0,20; vale W 0,28–0,32). No tiene API y la consulta automática no está permitida.
- Coordinador o usuario: sustituir «uniones iguales» (DEC-0038, 4) por «± 1 mm en las dos orientaciones», y la excepción de F3 en la vuelta de D+ en J2.
- Paso 3: isla del SHT40 en L2 (corte o plano continuo); mover C39 0,05 mm; alinear R20/R21 y llevar USB_DM/DP a 0,30; escape de CC1 por detrás de J2.
