---
spec: SPEC-0045
agente: ing-diseno
n: 02
fecha: 2026-12-02
estado: completado
---

# SPEC-0045 · 02 · ing-diseno

## Hecho

- `herramientas/kicad/_comun.py`: `SOLO_TABLA = ("Stock", "Fecha")`.
- `campos.py`: `leer_tabla` no lee esas columnas (ni `aplicar` ni `revisar` ni `hoja.py generar --campos` las ven); `aplicar` las quita de todas las piezas de la hoja (inversa exacta de insertarlas); `revisar` da `solo_tabla` (símbolos que las llevan) y sale con 1. `sincronizar.py`: las quita de las huellas (`RemoveNative`: pcbnew 10 no tiene `RemoveField`). README (tabla y «Tabla de campos») al día.
- `hardware/v2`: 6 hojas sin `Stock` ni `Fecha` (232 campos fuera) y PCB sincronizada (344 campos fuera). Frente a `main`, sin `\r`, solo cambian los bloques `Tipo`: 116 en las hojas y 172 en la PCB.
- `docs/diseno/estudio-coste-bom.csv`: los datos de `bom-v3.0.csv` (172 filas), ordenados por bloque y ref. como la v2.0 (que sigue en la etiqueta `v2.0`).
- `docs/diseno/estudio-coste.md`: nota de cabecera, §0 (fila de la v3.0, pesos), §3 con 5 canales (BTT6050, cobre de b5) y §9.1 (coste, desglose y U1).

## Decisiones y desviaciones

- Modelo de §1 comprobado: reproduce 209,79 / 1 197,31 $ de la v2.0 desde su CSV. Las piezas «a mano» se cuentan en piezas y no en juntas ni en carga Extended.
- v3.0: **42,34 $/placa con 5 uds y 24,23 $ con 50** (211,68 / 1 211,73 $ por pedido; 19 Extended con cargo, 525 juntas SMT). +0,378 / +0,288 frente a la v2.0: canal 6 −1,394 / −1,266; J2 a mano −0,640 / −0,087; precios +2,412 / +1,641 (U1 +1,990 / +1,517; BTT6050 +0,352 con 5 uds por caer 25 piezas al tramo de 10–29). Tabla en §9.1.
- `Tipo` se queda en el esquema y en la PCB, como pide la spec.

## Verificación

- `verificar.py hardware/v2`: ERC 0, DRC 0 (415 sin conectar, sin rutar), paridad 0; 23 puntos `[auto]` OK y 2 N/A (sin zonas ni pistas).
- `campos.py revisar hardware/v2`: 182 piezas, 0 faltan, 0 distintos, 0 diferencias con la tabla, 0 campos solo de la tabla en los símbolos (código 0).
- Pruebas (fragmentos del anexo, con `exec` sobre `test_kicad`): `Campos.test_solo_tabla`, `Pcb.test_sincronizar_quita_solo_tabla`, `Campos.test_aplicar_y_revisar`, `Hoja.test_campos_subhoja`, `Generales.test_ayuda_y_compilacion` (--help de `campos` y `sincronizar`: 28 y 29 líneas), `Generales.test_no_modifican_lo_que_leen_y_salida_corta` y `Pcb.test_sincronizar_deja_la_paridad_a_cero`: OK.

## Para validación

- Total por placa: `estudio-coste-bom.csv` con el modelo de §1 (§9.1 da cada término).

## Pendiente

- Coordinador: integrar en `herramientas/pruebas/test_kicad.py` el anexo (el primer método en la clase `Campos`, el segundo en `Pcb`).
- Coordinador: `gestion/checklists/esquema.md` l. 42 dice «con las 6 salidas activas (ALI-12)»; con la v3.0 son 5.

## Anexo: fragmento para `test_kicad.py`

```python
    def test_solo_tabla(self):
        """SPEC-0045: Stock y Fecha son columnas solo de la tabla: leer_tabla no las da, revisar avisa si un símbolo
        las lleva y aplicar las quita (la inversa exacta de insertarlas); Tipo sí va al símbolo."""
        origen = BASE / "v2" / "mcu.kicad_sch"
        texto = _comun.leer(origen)
        s = next(s for s in _comun.simbolos_hoja(texto) if s["ref"] == "R16")
        tabla, destino = TMP / "campos_solo.csv", TMP / "mcu_solo.kicad_sch"
        tabla.write_text(f"Refs,Tipo,Stock,Fecha\nR16,{s['props']['Tipo']},123,2026-12-02\n", encoding="utf-8")
        self.assertEqual(campos.leer_tabla(tabla), {"R16": {"Tipo": s["props"]["Tipo"]}})
        k = texto.index('(property "Tipo"', s["i"], s["j"])
        m = _comun.fin_bloque(texto, k)
        sangria = texto[texto.rindex("\n", 0, k):k]
        _comun.escribir(destino, texto[:m] + sangria + texto[k:m].replace('"Tipo"', '"Stock"', 1) + texto[m:])
        codigo, salida, _ = correr("campos", "revisar", destino, "--json")
        self.assertEqual(codigo, 1)
        self.assertEqual(json.loads(salida)["solo_tabla"], {"Stock": "R16"})
        codigo, salida, error = correr("campos", "aplicar", tabla, destino, "-o", destino)
        self.assertEqual(codigo, 0, error)
        self.assertIn("1 campos cambiados", salida)
        self.assertEqual(_comun.leer(destino), texto)
        codigo, salida, _ = correr("campos", "revisar", destino, "--json")
        self.assertEqual((codigo, json.loads(salida)["solo_tabla"]), (0, {}))
```

```python
    def test_sincronizar_quita_solo_tabla(self):
        """SPEC-0045: sincronizar.py quita Stock y Fecha de una huella que los lleve; Tipo se queda y la paridad es 0."""
        proy = copia("v2_solo_tabla")
        pcb = proy / "esp-riego.kicad_pcb"
        texto = _comun.leer(pcb)
        i, j = bloque(texto, "R16")
        k = texto.index('(property "Tipo"', i, j)
        m = _comun.fin_bloque(texto, k)
        sangria = texto[texto.rindex("\n", 0, k):k]
        _comun.escribir(pcb, texto[:m] + sangria + texto[k:m].replace('"Tipo"', '"Fecha"', 1) + texto[m:])
        codigo, salida, error = correr("sincronizar", proy, "-o", TMP / "sync_solo.kicad_pcb")
        self.assertEqual(codigo, 0, salida + error)
        self.assertIn("campos cambiados 1", salida)
        self.assertIn("R16: Fecha quitado", salida)
        self.assertIn("Paridad 0", salida)
        nueva = _comun.leer(TMP / "sync_solo.kicad_pcb")
        self.assertNotIn('(property "Fecha"', nueva)
        i, j = bloque(nueva, "R16")
        self.assertIn('(property "Tipo"', nueva[i:j])
```
