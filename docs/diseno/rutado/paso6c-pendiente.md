# Paso 6, resto (parte 14): lo que no se ha rutado y por qué

SPEC-0047 · ing-diseno · 2026-12-14 · base: `hardware/v2` tras `paso6c-canales45`, `paso6c-u18` y `paso6c-sur`.


> **DEC-0040 (2026-12-14):** sin pulsadores. Ya no existen U18, R79, C52, SW3–SW7, BTN1–BTN5 ni `BTN_INT`: lo que este documento dice de ellos (P1, P5, el grupo 5, el cruce de `BTN_INT` bajo U5 y la rama de SDA/SCL a U18) ya no se aplica. Tras quitarlos, la PCB queda con 106 sin conectar.

## 1. N2: las cuerdas bajo U5 no caben con los 4 cruces de P2

El plan (§3, fila «Bajo U5 → P1») sacaba por el borde inferior de U5, por L3, ocho redes que salen de la columna este y de la fila superior. Al ordenarlas sobre el contorno salen estos cruces obligados:

| Par que se cruza | Por qué es obligado |
|---|---|
| SDA-E, SCL-E, BTN_INT, OUT_DEN-S (al este) frente a EXP_EN (29), EXP_INT (28), I2C_EXP_SCL (25), I2C_EXP_SDA (24) (al S, a la ventana x 114–120) | Es el cruce de P2: 4 pistas de F bajo el cuerpo |
| OUT_DEN-S (pin 31, arriba) frente a BTN_INT, SDA, SCL e IN5 | En el bus P1-este, OUT_DEN-S tiene que ir al S de IN5 (la bajada sur es IN4, OUT_DEN, IN5 de O a E); su pin está al N de todos |
| IN3→R34 frente a los 6 carriles al este | R34 (131,6; 100,4) queda al S del bus P1-este, y la vía de IN3 (130,6; 102,0) al N |
| IN4-E e IN5-E (pines 8 y 9, abajo) frente a la pared D-SO | La cruzan en P1, fuera del cuerpo: 2 puentes de F |
| SDA y SCL | Cada una se parte en una rama S (isla) y otra E (U18): un cruce entre ellas |

Cota: al menos 5 tramos de F bajo el cuerpo de U5 (los 4 de P2 y el de IN3), 2 puentes de F en P1 y el reparto de carriles que eso pide. P2 aprobó 4.

Alternativas (para el usuario):

- **(a)** 5 tramos de F bajo U5 (P2 + 1) y 2 puentes de F en P1. Sin piezas ni reglas nuevas; hay que comprobar que caben con `generar`.
- **(b)** Mover R34 al N del bus P1-este, junto a la vía de IN3: quita el 5.º cruce. Es mover una pieza: decide el usuario.
- **(c)** Freerouting (`s47r/frA`) pasa las redes que van al S por F, al O, bajo el cuerpo. No cumple las reglas; sirve solo como pista.

## 2. Isla del SHT40 y +5V de la expansión

- Las 4 pistas de la isla salen del puente (x 100–103) por debajo de y 146,5. El plan las lleva a L3 por x 108,9–110,1. Entre la ranura (x 108,4) y la vía de +5V (109,85; 141,15) cabe un solo carril, y el plan daba las vías de +5V en x ≥ 110,75. Hay que mover esa vía 1 mm al E, o rehacer ese tramo de +5V, que es de SPEC-0046 y se puede tocar sin bajar ningún ancho.
- U16 (x 102,5–105,4; y 147,45–149,9) queda junto a la salida del puente. Las 4 pistas pasan al O de U16, en x ≤ 102,0.
- El plan no cuenta un carril de IN5 hacia R36 (122,575; 108,3), el *pull-down* que hay junto a U5. Tampoco cuenta las ramas de IN4 a R66 (125,6; 140,4) ni de IN5 a R67, que salen del sur.

## 3. Sin conectar: 122 (GND 70, señal 52)

| Red | n | Bloque |
|---|---|---|
| +3V3 | 7 | Isla (U13, C47), expansión (R77, C49, U15), TP3 |
| +3V3_EXP 5 · +5V_EXP 3 · EXP_SCL_J 4 · EXP_SDA_J 4 · EXP_INT_J 3 · EXP_EN_J 3 · ILIM_3V3 1 · ILIM_5V 1 | 24 | Expansión, local (J10, U14–U17, R69–R78) |
| EXP_EN 2 · EXP_INT 4 · I2C_EXP_SCL 1 · I2C_EXP_SDA 1 | 8 | D-SO (N2) |
| I2C_SDA 2 · I2C_SCL 2 · BTN_INT 1 | 5 | U5 → U18 e isla (N2) |
| IN3 1 · IN4 3 · IN5 3 · OUT_DEN 1 | 8 | P1-este y bajada sur (N2) |

Todas dependen de N2 o de §2. Para U18 quedan reservadas las vías de SDA (180,6; 102,875) y SCL (179,95; 103,525), y BTN_INT sube por L3 en x 181,3. En el sur, OUT_DEN-S llega a la T de (147,05; 127,375). IN4 va por L3 a y 126,925 hasta la vía (129,475; 129,1). IN5 baja por x 147,5 y sigue por L3 a y 127,375 hasta la vía (153,975; 129,4): cruza por debajo la rama F de OUT_DEN (y 128,7).
