# Checklist de revisión de layout

**Versión:** v14 (2026-12-09). Cada informe cita la versión usada. Cualquier cambio sube la versión y se anota en el historial.

`[auto: X]`: lo comprueba X y nadie lo repasa a mano. `comprobar.py <punto>` es un punto de `herramientas/kicad/comprobar.py`, que `verificar.py` añade a su informe. `layout.restricciones` compara la PCB con la tabla, no calcula anchos, y no aplica hasta que exista la tabla de restricciones (`docs/diseno/restricciones.csv`, fase 4). `[juicio]`: lo repasan el autor, antes de entregar, y validación.

## Reglas y verificación

- [ ] [juicio] `.kicad_dru` y clases de red según FAB-02, FAB-03 y KIC-04.
- [ ] [auto: verificar.py] DRC sin errores y sin elementos sin conectar.
- [ ] [auto: verificar.py] Paridad esquema↔PCB sin incidencias (KIC-03, H1).
- [ ] [juicio] Si la PCB se sincroniza con un script (`sincronizar.py`) en lugar del actualizador de KiCad, se cruza la red de cada pad con la netlist de `kicad-cli` (VAL-0019-02). `sync_schematic_to_board` del MCP no sirve en proyectos jerárquicos.
- [ ] [auto: comprobar.py layout.zonas] Zonas con relleno en cada una de sus capas; `verificar.py` las rellena antes del DRC.
- [ ] [juicio] Cajetín comprobado en el PDF exportado (`kicad-cli pcb export pdf --include-border-title`, sobre una copia).
- [ ] [auto: comprobar.py layout.incrustados] La PCB no lleva `embedded_files` con hojas de dibujo u otros archivos ajenos al diseño actual.
- [ ] [auto: comprobar.py layout.salida] `pcbplotparams/outputdirectory` vacío o dentro de `fabricacion/<versión>/`.

## Floorplan

- [ ] [juicio] Salidas 1–3 en el borde superior y 4–5 en el inferior, con la entrada y la expansión en el inferior; USB-C accesible desde un lateral (REL-09, FAB-07).
- [ ] [juicio] Antena del módulo en el borde con zona libre de cobre en todas las capas (MCU-02).
- [ ] [juicio] Buck junto a la entrada con bucle de conmutación mínimo.
- [ ] [juicio] Sensor de temperatura y humedad en un borde, con ranuras y sin cobre debajo, lejos del buck, del LDO, del módulo ESP32-S3 y de las salidas (AMB-02).
- [ ] [juicio] Divisor de VIN alejado del buck y de las salidas.
- [ ] [juicio] Pistas de entrada, limitador común y bus de las salidas (`Power_In`) para 5,1 A, y retornos GND de los bornes de salida para la corriente máxima del limitador, 4,9 A (FAB-03): el «Ancho mín.» de la tabla de restricciones sale de la corriente y del ΔT (IPC-2152), y las zonas de retorno no tienen cuellos.
- [ ] [juicio] Dimensiones dentro del objetivo (FAB-08) y 4 taladros M3.
- [ ] [juicio] Presupuesto de longitud de cada borde con los taladros M3 y todos los conectores de FAB-07.

## Potencia y cargas

- [ ] [auto: comprobar.py layout.restricciones] Anchos de pista según la tabla de restricciones de layout del esquema.
- [ ] [juicio] Pistas de las salidas para la carga máxima de REL-05 con ΔT ≤ 10 °C y para la corriente máxima del limitador (4,9 A) con ΔT ≤ 40 °C (≈ 1,2 mm con 1 oz), y separación de la clase `Salidas` (FAB-03).
- [ ] [juicio] Número de vías suficiente en cada cambio de capa de potencia.

## Señales

Criterio y fuentes: `docs/diseno/guia-rutado.md` (DEC-0037). El parte cita la sección de la guía en cada decisión que no fija VIGENTES.

- [ ] [auto: rutado.py estilo] Forma según la guía §1 (DEC-0033, DEC-0037): tramos a 45°, giros de 45°, tramo entre giros ≥ 1,5·W y ≥ 0,5 mm, salida por el eje del pad, vías fuera de los pads y rejilla de 0,025 mm. Hasta que exista la herramienta (SPEC-0048), `rutado.py angulos` y revisión a ojo.
- [ ] [auto: rutado.py margen] Analógicas sobre GND continuo con ≥ 0,75 mm de margen (FAB-04, DEC-0039): en F.Cu, sobre L2 (`--plano In1`); en L3, sobre B.Cu (`--pistas In2 --plano B`).
- [ ] [juicio] Cada red digital clasificada con Lc ≈ 3·t_t (guía §2), con el origen de t_t; las críticas siguen el §3: retorno continuo o cosido por F.Cu, sin ramas más largas que Lc, vía de GND en cada cambio de capa, ancho constante y lejos de las agresoras.
- [ ] [juicio] Par USB según la guía §3b: simétrico, giros concéntricos, igualación con serpentina en el extremo desigualado (no con un desvío a mitad), piezas simétricas.
- [ ] [juicio] Cada cruce por L3, dentro de VIGENTES y argumentado con la guía §3.2 y §4: qué red baja, por qué y cómo se cierra el retorno (vía de GND junto a la de señal).

## Masa

- [ ] [auto: comprobar.py layout.capas] L2 de GND continuo, sin pistas ni cortes salvo la antena y la isla del SHT40 (FAB-04, DEC-0038).
- [ ] [juicio] GND de B.Cu bajo las señales de L3, salvo las islas de SPEC-0046 (FAB-04, DEC-0039).
- [ ] [juicio] Cosido de vías.
- [ ] [auto: verificar.py] Ninguna conexión térmica incompleta ni isla aislada (H10).

## Fabricación y montaje

- [ ] [auto: verificar.py] Separación cobre-borde ≥ 0,5 mm (FAB-02).
- [ ] [juicio] Fiduciales si el montaje es Standard (Economic no los pide: JLCPCB *PCB Assembly Capabilities*).
- [ ] [auto: comprobar.py layout.smd_cara] Componentes SMD solo en la cara superior, salvo justificación.
- [ ] [juicio] Serigrafía legible (alto ≥ 1,0 mm y trazo ≥ 0,15 mm: JLCPCB *PCB Capabilities*, Legend; DEC-0016), fuera de pads, con función de cada borne, polaridades, tensión máxima, versión y fecha (FAB-09).

## 3D y mecánica

- [ ] [auto: comprobar.py layout.3d] Modelo 3D en todos los componentes (FAB-11).
- [ ] [juicio] Encaje en la caja ventilada y acceso a los bornes y al USB-C (D5).

## Historial

| Versión | Fecha | Cambio |
|---|---|---|
| v1 | 2026-11-03 | Versión inicial |
| v2 | 2026-11-04 | Requisitos v0.2 (DEC-0002): bornes en dos bordes, sensor aislado térmicamente, sin zona del lazo 4–20 mA; ajustes de VAL-0004-01. Se ajustó antes del merge de SPEC-0004 (VAL-0004-02-10) |
| v3 | 2026-11-04 | Requisitos v0.3 (DEC-0003) y propuestas de VAL-0004-02: bus de salidas y retornos para 4–5 A, presupuesto de los bordes |
| v4 | 2026-11-05 | Requisitos v0.4 (DEC-0004): pistas y retornos de salida para la corriente máxima del limitador. Se ajustó antes del merge de SPEC-0011 (VAL-0011-01) |
| v5 | 2026-11-05 | Propuestas de VAL-0013-01 y VAL-0013-02: cajetín en el PDF, `embedded_files` ajenos y directorio de trazado |
| v6 | 2026-11-11 | DEC-0009: cada punto marcado `[auto]` o `[juicio]` |
| v7 | 2026-11-12 | SPEC-0027: los ocho `[auto: pendiente]` pasan a `comprobar.py`; los tres de anchos y corriente dependen de la tabla de restricciones |
| v8 | 2026-11-12 | VAL-0027-01-01 y -03: la corriente y el ΔT de las pistas vuelven a `[juicio]` (el script solo compara con la tabla); zonas con relleno en cada capa |
| v9 | 2026-11-16 | SPEC-0028: cruce pad ↔ netlist cuando se sincroniza por script (VAL-0019-02) |
| v10 | 2026-11-23 | SPEC-0037: fiduciales solo en montaje Standard y serigrafía ≥ 1,0 mm de alto y 0,15 mm de trazo (JLCPCB; `estudio-coste.md` §8.7) |
| v11 | 2026-12-02 | v3.0 (DEC-0023, VAL-0044-01): salidas 4–5 en el borde inferior |
| v12 | 2026-12-07 | DEC-0037: sección «Señales» con la guía de rutado (forma, criticidad por Lc, par USB y cruces) |
| v13 | 2026-12-09 | DEC-0039: 4 capas; margen de las analógicas sobre L2 y B.Cu, cruces por L3 y planos L2 y B.Cu |
| v14 | 2026-12-09 | SPEC-0047, paso 3: L2 continuo pasa a `[auto: comprobar.py layout.capas]`; GND de B.Cu bajo L3 sigue en `[juicio]` |
