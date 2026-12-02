# Plan de diseño

Hoja de ruta para pasar de la PCB del TFG (v1) a la v2 definida en [02-especificaciones-v2.md](02-especificaciones-v2.md).

## Fases e hitos

| Fase | Contenido | Entregable | Etiqueta |
|---|---|---|---|
| 0 | Repositorio, análisis de la v1, especificaciones y plan | `docs/` | — |
| 1 | Importar el proyecto del TFG y migrarlo a KiCad 10 | `hardware/v1-tfg/` abre sin librerías rotas | `v1.1-tfg` |
| 2 | Arquitectura y selección de componentes | Diagrama de bloques, presupuesto de potencia, BOM preliminar con LCSC, pinout | — |
| 3 | Esquema v2 | Esquema jerárquico con ERC limpio y revisado | `v2.0-sch` |
| 4 | Layout v2 | PCB con DRC y paridad limpios, comprobada en 3D dentro de la caja | `v3.0-layout` (DEC-0023) |
| 5 | Fabricación | Gerber, taladros, BOM/CPL para JLCPCB, revisión DFM y pedido | `v3.0` (la etiqueta `v2.0` guarda la placa de 6 salidas antes de la v3.0) |
| 6 | Firmware y validación | YAML de ESPHome v2 e informe de pruebas | `v3.0-validada` |

## Fase 1: importación de la v1

La v1 se conserva **tal como se fabricó**: solo se arreglan las rutas de librería y el formato de archivo, sin tocar el diseño.

- [ ] Copiar del TFG, sin modificar el original, solo los fuentes: `.kicad_pro`, las 5 hojas de la jerarquía y `.kicad_pcb`. Se excluyen backups, `fp-info-cache`, `.kicad_prl` y los `.rar`.
- [ ] Guardar `Panel_Control.kicad_sch` como referencia (no está en la jerarquía). No se importa `untitled.kicad_sch`, que es un duplicado del Wemos.
- [ ] Pasar las librerías usadas a formato nativo (`.kicad_sym` / `.pretty`) en `hardware/libraries/`, incluidas las que hoy se leen de JSON de EasyEDA.
- [ ] Reescribir `sym-lib-table` y `fp-lib-table` con rutas `${KIPRJMOD}/../libraries/...`.
- [ ] Abrir y guardar en KiCad 10 para migrar el formato.
- [ ] Comprobar que ERC, DRC y paridad dan las mismas incidencias que el análisis, es decir, que la migración no ha cambiado nada.
- [ ] Commit y etiqueta `v1.1-tfg`.

## Fase 2: arquitectura y selección de componentes

> Forma de trabajo acordada con el usuario (2026-11-05): la v2 parte de una copia de trabajo de la v1 (`hardware/v2`, SPEC-0013) y se avanza **bloque a bloque**. Cada bloque (entrada y limitador, MCU, salidas, sensores, conectores) es una spec que hace su parte de esta fase (selección y cálculos) y sustituye su hoja en el esquema (fase 3). Las tareas de esta fase que afectan a toda la placa (presupuesto de potencia, GPIO, bordes) se cierran a medida que llegan los bloques.

- [ ] Cerrar las decisiones abiertas D3–D6 y D9 (cerradas D3, D4 y D9; D5 se aplaza hasta terminar la PCB y D6 queda en 1 oz provisional, DEC-0019); D9 (módulo de expansión) con el informe de SPEC-0006. D2 y D8 ya están cerradas (DEC-0003: salidas alimentadas con *high-side* inteligente y limitador común).
- [x] Diagrama de bloques definitivo y presupuesto de potencia por raíl (24 V, 5 V, 3,3 V) con las 6 salidas activas (ALI-12; v2.0, 5 en la v3.0 por DEC-0023).
- [ ] Fuente real: comprobar en su etiqueta o su modelo que es de tensión constante y que sus protecciones cuadran con las supuestas en DEC-0004, antes de elegir el limitador.
- [x] Limitador común (ALI-13): pieza cuya banda de corriente, con la tolerancia, cabe en 3,5–4,9 A (DEC-0004).
- [x] Presupuesto de longitud de cada borde (FAB-07) con los taladros M3 y las pistas de salida de ≈ 1,2 mm (REL-05).
- [x] Seleccionar componentes con disponibilidad en JLCPCB/LCSC y una alternativa para cada pieza crítica: protecciones de entrada, buck, LDO, etapa de salida, sensor de temperatura y humedad, y conectores. U1: TPS26632RGET (SPEC-0036); el stock de las dos variantes es bajo y se reserva antes del pedido.
- [x] Tabla de asignación de GPIO según MCU-05.
- [x] Cálculos: TVS y tensiones nominales del nodo de entrada, UVLO, divisor de VIN, protección de las salidas, corriente de los LED y anchura de pistas (IPC-2152).
- [x] Documentar todo en `docs/diseno/arquitectura.md` (SPEC-0032) y en el documento de cada bloque.

## Fase 3: esquema v2

- [x] Copia de trabajo `hardware/v2/` (proyecto `esp-riego`) a partir de `v1.1-tfg`, con las hojas `alimentacion`, `mcu`, `salidas` y `conectores` (SPEC-0013); `sensores` llega con su bloque.
- [x] Sustituir cada hoja por el bloque de la v2, una spec por bloque.
- [x] Campos en cada símbolo: `Value`, `Footprint`, `LCSC Part#`, `MPN` y `Datasheet`.
- [x] ERC sin errores.
- [x] Revisión: pines de arranque, estado de las salidas en el reset, polaridades, ESD en todos los conectores de campo, test points.

## Fase 4: layout v2

El esquema está estable desde SPEC-0038. El resto de la fase sigue el orden de DEC-0019. Tras las reglas (SPEC-0041), la placa pasa a la **v3.0 con 5 salidas** (DEC-0023): el estado con 6 salidas queda en la etiqueta `v2.0` y el rutado se hace sobre la v3.0.

- [x] Colocación en texto con sus criterios (DEC-0016, DEC-0017): `docs/diseno/colocacion-b4.csv`, con 0 obligatorias sobre `hardware/v2` (SPEC-0037, SPEC-0038).
- [x] Estudio de coste y sus cambios en `hardware/v2` (DEC-0018; SPEC-0037, SPEC-0038).
- [x] *Floorplan* y colocación en la PCB (SPEC-0040): aplicar b4 con la imagen aprobada por el usuario. Salidas 1–3 en el borde superior y 4–6 en el inferior (v2.0; 4–5 en la v3.0), junto con la entrada y la expansión (REL-09, FAB-07); antena en un lateral, lejos de las salidas; buck junto a la entrada; sensor de temperatura y humedad en un borde, aislado térmicamente (AMB-02). Incluye FAB-08 a 100 × 100 mm, la zona de U5 y la isla y las ranuras del SHT40.
- [x] Clases de red y `.kicad_dru` (FAB-02, FAB-03, KIC-04; SPEC-0041).
- [ ] v3.0 con 5 salidas (DEC-0023): requisitos (SPEC-0043); quitar el canal 6 del esquema, la documentación de diseño y la PCB, con la colocación aprobada por el usuario; BOM y coste.
- [ ] Rutado: primero potencia y salidas, después analógica y por último señales. Planos de GND con cosido de vías. Diseño térmico con 1 oz (D6).
- [ ] DRC sin errores y paridad esquema↔PCB limpia.
- [ ] Revisión en 3D. Con la caja ventilada (D5), cuando se diseñe, tras la PCB (DEC-0019).

## Fase 5: fabricación

- [ ] Exportar con `kicad-cli` a `fabricacion/v3.0/`: Gerber, taladros, BOM, CPL y PDF de esquema y PCB.
- [ ] Revisión DFM en JLCPCB y comprobación de la rotación de los componentes en el CPL.
- [ ] Pedido y registro de coste.

## Fase 6: firmware y validación

- [ ] `firmware/control-riego.yaml` con el pinout v2 y `secrets.yaml` fuera del repositorio.
- [ ] Ejecutar los criterios de aceptación de las especificaciones (§6).
- [ ] Informe de validación en `docs/validacion/` y lista de mejoras para una v3.1.

## Organización del trabajo

Cada fase se divide en specs atómicas (`SPEC-NNNN`) que ejecutan los agentes de Claude Code bajo la dirección del coordinador. Cada spec tiene su propia rama y solo se integra en `main` con un informe de validación aprobado. Cada hito se marca con una etiqueta. Roles, ciclo de vida, formato de los commits y consultas de auditoría: [gestion/README.md](../gestion/README.md).

## Herramientas

- KiCad 10 y `kicad-cli` (`herramientas/verificar.py` para ERC, DRC y paridad).
- Servidor MCP de KiCad (edición, análisis y búsqueda de piezas JLCPCB) usado por los agentes desde Claude Code.
- `herramientas/gestion.py` para specs, tablero y trazabilidad.
- JLCPCB / LCSC para la fabricación y los componentes.
