---
id: DEC-0037
titulo: Convención de forma del rutado, guía de criterio, generador de pistas y corrección de lo rutado
fecha: 2026-12-07
estado: aceptada
modificada_por: []
decide: usuario
specs: [SPEC-0047, SPEC-0048]
requisitos: [FAB-02, FAB-04]
---

# DEC-0037 · Convención de forma del rutado, guía de criterio, generador de pistas y corrección de lo rutado

## Contexto

El usuario ve que el rutado de SPEC-0047 no tiene forma de CAD. En `hardware/v2`, el 2026-12-07:

- chaflanes de 0,2–0,35 mm en pistas de 0,25 mm, que parecen esquinas de 90° recortadas;
- escalones de 0,25–0,6 mm con dos giros seguidos (IS1, IS2, D−);
- D− separado de D+ con un desvío rectangular a mitad del par, en vez de compensar junto a J2;
- tramos a ángulos libres en la salida de U5, vías pegadas a pads y vértices fuera de rejilla (117,4075).

La causa es que `ing-diseno` escribe cada vértice a mano en el JSON de `rutado.py aplicar`, sin router y sin una regla de forma. `rutado.py angulos` (DEC-0033) solo mira si un ángulo es de 90° o menos.

El usuario pidió revisar su libro de EMC (pp. 35–53) y buscar guías de rutado. Lo que sale de ahí está en `docs/diseno/guia-rutado.md` v1:

- el libro: camino de retorno, longitud crítica Lc ≈ 3·t_t y reflexiones;
- TI SPRAAR7 y Espressif ESP32-S3 HDG: pares diferenciales, giros y cortes del plano.

## Opciones consideradas

- **Forma de los giros:**
  - 45° con tramo mínimo (elegida);
  - arcos en las redes críticas y 45° en el resto;
  - arcos en todas las señales.
- **Redes críticas:**
  - una lista cerrada (USB, I2C, UART, EXP);
  - el criterio Lc del libro, con una guía a la que remitirse (elegida). El usuario, literalmente: «No quiero una regla absoluta porque genera confusión e iteraciones. Quiero una fuente a la que remitirse para hacer de forma autónoma decisiones de diseño».
- **Método:**
  - generador y comprobador (elegida);
  - el usuario ruta en KiCad las redes críticas;
  - solo comprobador;
  - Freerouting.
- **Lo ya rutado:**
  - corregir lo que no pase el comprobador y rehacer el par USB (elegida);
  - rehacer todo SPEC-0047;
  - mantenerlo.

## Decisión

El usuario decide, el 2026-12-07:

1. **Forma.** Todo octilineal, con giros de 45°. Cada tramo a 45° mide ≥ 1,5·W y ≥ 0,5 mm (TI SPRAAR7), sin escalones.
2. **Criterio, no lista.** Las decisiones de rutado que no fija una regla de VIGENTES se toman con `docs/diseno/guia-rutado.md`, que cita sus fuentes. Ejemplos: si una red es crítica (Lc ≈ 3·t_t: toda red digital más larga que su Lc), qué hacer con ella, y cómo elegir un cruce. No hay lista cerrada de redes críticas.
3. **Método.**
   - Las pistas las dibuja un generador de `rutado.py` a partir de los pads y los puntos de paso, sin escribir cada vértice.
   - `rutado.py estilo` comprueba la forma.
4. **Lo ya rutado.**
   - Lo de SPEC-0046 y SPEC-0047 que no pase `rutado.py estilo` se corrige.
   - El par USB se rehace entero.

**Detalles que fija el coordinador** para que la regla sea comprobable (guía §1). Se cambian con una versión de la guía:

- el tramo mínimo vale para todo tramo entre dos giros, recto o a 45°, porque es lo que impide los escalones;
- la salida va por el eje del pad;
- las vías, fuera de los pads;
- la rejilla es de 0,025 mm, que contiene los carriles de 0,45 mm ya rutados;
- el ancho es constante en cada tramo de una red;
- las ramas se unen a 90° o a 45°.

## Consecuencias

- **Guía.** `docs/diseno/guia-rutado.md` v1 es la fuente de criterio del rutado. La cita la sección «Señales» de `gestion/checklists/layout.md` (v12).
- **DEC-0033.** Queda `modificada`: su regla de 45° se amplía con la forma del §1 de la guía. La fila de VIGENTES cita las dos.
- **SPEC-0048:**
  - paso 2 nuevo, con el generador, `rutado.py estilo`, el inventario de forma de `hardware/v2` y una imagen de antes y después, que aprueba el usuario;
  - las soluciones pasan al paso 3 y se argumentan con la guía;
  - una de las alternativas expresa las filas de FAB-04 con límites por cruce (≤ 3; 3,5; 3,6; 3,7 mm…) como criterio de la guía §3.2 y §4. Decide el usuario.
- **SPEC-0047, al reanudarse:**
  - rutado con el generador;
  - corrección de lo que falle `estilo`;
  - el par USB, rehecho.
  - Si una esquina de potencia de SPEC-0046 no admite el tramo mínimo sin bajar ancho ni cobre, va a PENDIENTE.
- **Pendiente.** Una terminación serie en una red crítica cambia el esquema. Si la guía §3.6 la pide, se propone al usuario con el cálculo.
