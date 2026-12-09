"""Puntos `[auto]` de las checklists de esquema, layout y librerías, sobre un proyecto KiCad.

Uso:
    python herramientas/kicad/comprobar.py hardware/v2
    python herramientas/kicad/comprobar.py hardware/v2 --punto esquema.campos
    python herramientas/kicad/comprobar.py --lista

Una línea por punto: OK, FALLA, N/A (aún no hay con qué comprobarlo) o ERROR, con el número de
incidencias y la primera; --punto da todas las de uno y --lista, qué mira cada punto. Lee, al lado
del proyecto, `../libraries`, `../componentes` (fichas y `campos-<hoja>.csv`), la tabla de
restricciones (`restricciones.csv` o `../../docs/diseno/restricciones.csv`) y el `.gitattributes`
del repositorio. Solo lee archivos y no lanza kicad-cli. Sale con 1 si algún punto falla.
`herramientas/verificar.py` lo llama con `para_verificar()` y añade las líneas a su informe.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import (Fallo, dentro, emitir, es_pieza, hijos, hojas, leer, modelo_de_respaldo, parse,  # noqa: E402
                    por_instancia, principal, proyecto, raiz_repo, ruta_huella, simbolos_hoja, tabla_libs, trozos,
                    uno, val)
import _estilo  # noqa: E402
import campos as _campos  # noqa: E402
import huella as _huella  # noqa: E402
import restricciones as _restricciones  # noqa: E402

SEIS = ("Value", "Footprint", "LCSC Part#", "MPN", "Datasheet", "Description")
ANTIGUOS = (".json", ".lib", ".dcm", ".mod", ".lbr", ".epl", ".elibz", ".wrl")
MODELOS_3D = ("step", "stp", "wrl", "igs", "iges")
NA = "N/A"


class Proyecto:
    """Lo que leen los puntos, cargado una sola vez."""

    def __init__(self, ruta):
        self.carpeta, self.nombre = proyecto(ruta)
        self.sch = self.carpeta / f"{self.nombre}.kicad_sch"
        self.pcb = self.carpeta / f"{self.nombre}.kicad_pcb"
        self.libs = self.carpeta.parent / "libraries"
        self.componentes = self.carpeta.parent / "componentes"
        self._hojas = self._piezas = self._pcb = self._huellas = None

    def hojas(self):
        if self._hojas is None:
            self._hojas = hojas(self.sch) if self.sch.is_file() else []
        return self._hojas

    def piezas(self):
        """[(archivo de hoja, símbolo)] de las piezas reales, cada archivo una vez."""
        if self._piezas is None:
            self._piezas, vistos = [], set()
            for h in self.hojas():
                if h["archivo"].is_file() and h["archivo"] not in vistos:
                    vistos.add(h["archivo"])
                    self._piezas += [(h["archivo"], s) for s in por_instancia(simbolos_hoja(leer(h["archivo"]))) if es_pieza(s)]
        return self._piezas

    def huellas_pcb(self):
        """Huellas de la PCB: dict con ref, fpid, capa, attr, modelos y dnp."""
        if self._pcb is None:
            self._pcb = []
            if self.pcb.is_file():
                texto = leer(self.pcb)
                self.texto_pcb = texto
                for nombre, i, j in trozos(texto):
                    if nombre == "footprint":
                        n = parse(texto[i:j])
                        props = {p[1]: p[2] for p in hijos(n, "property") if len(p) > 2 and isinstance(p[2], str)}
                        attr = uno(n, "attr", ["attr"])[1:]
                        self._pcb.append({"ref": props.get("Reference", "?"), "fpid": n[1], "capa": val(n, "layer"),
                                          "attr": attr, "modelos": [m[1] for m in hijos(n, "model")],
                                          "pads": _huella.leer_pads(n)})
        return self._pcb

    def analisis(self, fpid):
        """Cotas de una huella «Lib:Nombre» (None si no existe)."""
        if self._huellas is None:
            self._huellas = {}
        if fpid not in self._huellas:
            archivo = ruta_huella(fpid, self.carpeta)
            self._huellas[fpid] = _huella.analizar(archivo, self.carpeta) if archivo and archivo.is_file() else None
        return self._huellas[fpid]

    def huellas_propias(self):
        return sorted(f"{apodo}:{p.stem}" for apodo, carpeta in tabla_libs(self.carpeta, "fp").items()
                      if carpeta.is_dir() for p in carpeta.glob("*.kicad_mod"))

    def huellas_usadas(self):
        return sorted({s["props"].get("Footprint", "") for _, s in self.piezas() if s["props"].get("Footprint")})


# ------------------------------------------------------------------ esquema

def esquema_hojas(p):
    if not p.sch.is_file():
        return NA, ["no hay esquema"]
    hs, malas = p.hojas(), []
    if len(hs) < 2:
        malas.append("la raíz no tiene hojas jerárquicas")
    malas += [f"{h['nombre']}: falta {h['archivo'].name}" for h in hs if not h["archivo"].is_file()]
    usados = {h["archivo"] for h in hs}
    malas += [f"{f.name}: hoja huérfana (no cuelga de la raíz)" for f in sorted(p.carpeta.glob("*.kicad_sch")) if f.resolve() not in usados]
    malas += [f"{s['ref']}: pieza en la hoja raíz" for a, s in p.piezas() if a == p.sch.resolve()]
    return ("FALLA" if malas else "OK"), malas or [f"{len(hs) - 1} hojas bajo la raíz"]


def esquema_campos(p):
    malas = [f"{s['ref']} ({a.name}): falta {c}" for a, s in p.piezas() if s["in_bom"]
             for c in SEIS if _campos.vacio(c, s["props"].get(c, ""))]
    malas += [f"{s['ref']} ({a.name}): falta {c}" for a, s in p.piezas() if not s["in_bom"]
              for c in _campos.SIN_PIEZA if _campos.vacio(c, s["props"].get(c, ""))]
    return ("FALLA" if malas else "OK"), malas or [f"{len(p.piezas())} piezas"]


def esquema_huellas(p):
    malas = [f"{s['ref']}: no existe la huella «{s['props'].get('Footprint', '')}»" for _, s in p.piezas()
             if s["on_board"] and p.analisis(s["props"].get("Footprint", "")) is None]
    return ("FALLA" if malas else "OK"), malas or [f"{len(p.huellas_usadas())} huellas distintas"]


def esquema_vias(p):
    con_vias = [(f, p.analisis(f)) for f in p.huellas_usadas() if p.analisis(f) and p.analisis(f)["n_vias"]]
    malas = [f"{f}: vías {a['vias_tipos']} por debajo de 0,3/0,6" for f, a in con_vias if not a["vias_fab02"]]
    return ("FALLA" if malas else "OK"), malas or [f"{len(con_vias)} huellas con vías"]


def esquema_dnp(p):
    archivos = sorted({a for a, _ in p.piezas()})
    tablas = _campos.tablas_por_defecto(archivos)
    malas = []
    en_pcb = {h["ref"]: "dnp" in h["attr"] for h in p.huellas_pcb()}
    for a, s in p.piezas():
        fila = tablas.get(a.name, {}).get(s["ref"])
        if fila and fila.get("DNP") is not None and fila["DNP"] != s["dnp"]:
            malas.append(f"{s['ref']}: DNP {'sí' if s['dnp'] else 'no'} en la hoja y {'sí' if fila['DNP'] else 'no'} en la tabla")
        if s["ref"] in en_pcb and en_pcb[s["ref"]] != s["dnp"]:
            malas.append(f"{s['ref']}: DNP {'sí' if s['dnp'] else 'no'} en la hoja y {'sí' if en_pcb[s['ref']] else 'no'} en la PCB")
        texto = s["props"].get("Value", "") + " " + s["props"].get("Description", "")
        if not s["dnp"] and re.search(r"\bDNP\b|no montar|no se monta|sin montar", texto, re.I):
            malas.append(f"{s['ref']}: el texto dice que no se monta y no está marcado DNP")
    dnp = [s["ref"] for _, s in p.piezas() if s["dnp"]]
    return ("FALLA" if malas else "OK"), malas or [f"{len(dnp)} DNP ({_campos.rangos(dnp) or '—'}); tablas de campos: {len(tablas)}"]


# ------------------------------------------------------------------ esquema: estilo (KIC-06, DEC-0015)

def hojas_estilo(p):
    """[(nombre del archivo, análisis)] de las hojas a las que se aplica el estilo: todas las del proyecto (cada
    archivo una vez), sin la raíz."""
    if getattr(p, "_estilo", None) is None:
        vistos, p._estilo = set(), []
        for h in p.hojas()[1:]:
            if h["archivo"].is_file() and h["archivo"] not in vistos:
                vistos.add(h["archivo"])
                p._estilo.append((h["archivo"].name, _estilo.analizar(h["archivo"])))
    return p._estilo


def _punto_estilo(p, funcion, que):
    if not p.sch.is_file():
        return NA, ["no hay esquema"]
    hs = hojas_estilo(p)
    if not hs:
        return NA, ["no hay hojas bajo la raíz"]
    malas = [f"{n}: {m}" for n, a in hs for m in funcion(a)]
    return ("FALLA" if malas else "OK"), malas or [f"{len(hs)} hojas sin {que}"]


def esquema_cruces(p):
    return _punto_estilo(p, _estilo.cruces, "cables que crucen símbolos o textos ni textos solapados")


def esquema_sueltas(p):
    return _punto_estilo(p, _estilo.sueltas, "etiquetas sueltas")


def esquema_recuadros(p):
    return _punto_estilo(p, _estilo.fuera_de_recuadro, "piezas fuera de un recuadro con título")


def esquema_etiquetas(p):
    return _punto_estilo(p, _estilo.etiquetas_repetidas, "etiquetas repetidas dentro de un recuadro")


def _git(raiz, *args):
    import subprocess
    r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else None


def pcb_de_referencia(p):
    """(texto de la PCB en `main`, rama actual), o None si no hay repositorio, se está en main o la PCB no está en main."""
    raiz = raiz_repo(p.carpeta)
    if raiz is None or not p.pcb.is_file() or not dentro(p.pcb, raiz):
        return None
    rama = (_git(raiz, "branch", "--show-current") or "").strip()
    if not rama or rama == "main":
        return None
    texto = _git(raiz, "show", f"main:{p.pcb.resolve().relative_to(raiz).as_posix()}")
    return (texto, rama) if texto else None


def textos_de_la_spec(p, rama):
    """Texto de la SPEC de la rama (`spec/SPEC-NNNN-…`) y de sus partes; '' si no se encuentra."""
    m = re.search(r"SPEC-\d{4}", rama)
    raiz = raiz_repo(p.carpeta)
    if not m or raiz is None:
        return ""
    archivos = sorted((raiz / "gestion" / "specs").glob(f"{m.group(0)}*.md")) + sorted((raiz / "gestion" / "logs" / m.group(0)).glob("*.md"))
    return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in archivos)


MARCA_HUELLAS = re.compile(r"Huellas que cambian frente a `?main`?(?:\s*\([^)\n]*\))?\s*:", re.I)


def seccion_huellas(texto):
    """Lo declarado tras la marca «Huellas que cambian frente a `main`:» (con un paréntesis opcional antes de los dos
    puntos): el resto de esa línea hasta el primer punto y aparte o, si la marca termina la línea, las líneas siguientes
    hasta una en blanco o un título. Las referencias citadas en otro contexto no cuentan (VAL-0035-01-06)."""
    trozos_ = []
    lineas = texto.splitlines()
    for k, linea in enumerate(lineas):
        m = MARCA_HUELLAS.search(linea)
        if not m:
            continue
        resto = linea[m.end():].strip()
        if resto:
            trozos_.append(re.split(r"\.(?:\s|$)", resto)[0])
            continue
        empezado = False
        for siguiente in lineas[k + 1:]:
            if not siguiente.strip() and not empezado:      # líneas en blanco entre la marca y la lista
                continue
            if not siguiente.strip() or siguiente.lstrip().startswith("#"):
                break
            empezado = True
            trozos_.append(re.split(r"\.(?:\s|$)", siguiente)[0])
    return "\n".join(trozos_)


def refs_citadas(texto):
    """Referencias que cita un texto, con los rangos expandidos («U7–U12», «D12-D17»)."""
    refs = set()
    for m in re.finditer(r"\b([A-Z]{1,3})(\d+)(?:\s*[–-]\s*(?:\1)?(\d+))?\b", texto):
        a = int(m.group(2))
        b = int(m.group(3)) if m.group(3) and int(m.group(3)) >= a and int(m.group(3)) - a < 100 else a
        refs |= {f"{m.group(1)}{n}" for n in range(a, b + 1)}
    return refs


def _huellas_por_ref(texto):
    salida = {}
    for nombre, i, j in trozos(texto):
        if nombre == "footprint":
            m = re.search(r'\(property\s+"Reference"\s+"((?:\\.|[^"\\])*)"', texto[i:j])
            salida[m.group(1) if m else f"?{i}"] = " ".join(texto[i:j].split())
    return salida


def esquema_pcb_main(p):
    """Huellas de la PCB que cambian frente a `main`: cada una declarada tras «Huellas que cambian frente a `main`:»."""
    ref = pcb_de_referencia(p)
    if ref is None:
        return NA, ["sin repositorio, en main o sin la PCB en main"]
    texto_main, rama = ref
    a, b = _huellas_por_ref(texto_main), _huellas_por_ref(leer(p.pcb))
    cambiadas = sorted((r for r in set(a) | set(b) if a.get(r) != b.get(r)), key=_campos.clave_ref)
    if not cambiadas:
        return "OK", ["ninguna huella cambia frente a main"]
    citadas = refs_citadas(seccion_huellas(textos_de_la_spec(p, rama)))
    malas = [f"{r}: huella {'nueva' if r not in a else 'borrada' if r not in b else 'cambiada'} frente a main y no "
             "declarada en «Huellas que cambian frente a `main`:» de la spec ni de sus partes" for r in cambiadas if r not in citadas]
    return ("FALLA" if malas else "OK"), malas or [f"{len(cambiadas)} huellas cambian frente a main, todas declaradas: "
                                                   f"{_campos.rangos(cambiadas)}"]


# ------------------------------------------------------------------ layout

def _zonas(p):
    p.huellas_pcb()
    return [parse(p.texto_pcb[i:j]) for n, i, j in trozos(p.texto_pcb) if n == "zone"]


def _capas_cobre(p):
    """Capas de cobre de la placa, de la sección `layers` de la PCB."""
    p.huellas_pcb()
    for n, i, j in trozos(p.texto_pcb):
        if n == "layers":
            return [c[1] for c in parse(p.texto_pcb[i:j])[1:] if isinstance(c, list) and len(c) > 1 and c[1].endswith(".Cu")]
    return ["F.Cu", "B.Cu"]


def capas_zona(z, cobre):
    capas = [val(z, "layer")] if val(z, "layer") else uno(z, "layers", ["layers"])[1:]
    salida = []
    for c in capas:
        salida += cobre if c == "*.Cu" else ["F.Cu", "B.Cu"] if c == "F&B.Cu" else [c]
    return [c for c in salida if c.endswith(".Cu")]


def layout_zonas(p):
    """Cada capa de cada zona de cobre tiene relleno guardado (`filled_polygon` en esa capa)."""
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    cobre_placa = _capas_cobre(p)
    cobre = [z for z in _zonas(p) if not uno(z, "keepout")]
    if not cobre:
        return NA, ["la PCB no tiene zonas de cobre todavía"]
    malas = []
    for z in cobre:
        rellenas = {val(f, "layer") for f in hijos(z, "filled_polygon")}
        nombre = val(z, "net_name") or val(z, "net") or "sin red"
        malas += [f"zona de {nombre} en {c}: sin rellenar" for c in capas_zona(z, cobre_placa) if c not in rellenas]
    return ("FALLA" if malas else "OK"), malas or [f"{len(cobre)} zonas rellenadas en todas sus capas"]


# Pila de 4 capas (DEC-0038): JLC04161H-7628, espesores de cobre y dieléctrico en mm (rutado.py capas4).
PILA_4 = {"F.Cu": 0.035, "dielectric 1": 0.2104, "In1.Cu": 0.0152, "dielectric 2": 1.065, "In2.Cu": 0.0152,
          "dielectric 3": 0.2104, "B.Cu": 0.035}
CORTES_L2 = ("Antena U5", "Isla SHT40")


def layout_capas(p):
    """4 capas (DEC-0038, DEC-0039): pila JLC04161H-7628, zona de GND en In1.Cu sobre el contorno y rellena, sin otra
    zona en In1.Cu ni más cortes que las áreas de la antena y de la isla del SHT40 (y la de la antena de la huella de
    U5), y ninguna pista en In1.Cu. Solo lee el texto de la PCB."""
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    cobre = _capas_cobre(p)
    if "In1.Cu" not in cobre:
        return NA, [f"{len(cobre)} capas de cobre: el punto es de la placa de 4 capas"]
    malas = []
    if cobre != ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]:
        malas.append(f"capas de cobre {cobre}: se esperan F.Cu, In1.Cu, In2.Cu y B.Cu")
    pila = {}
    for n, i, j in trozos(p.texto_pcb):
        if n == "setup":
            for st in hijos(parse(p.texto_pcb[i:j]), "stackup"):
                for c in hijos(st, "layer"):
                    t = val(c, "thickness")
                    pila[c[1]] = (float(t) if t else None, val(c, "material"))
    for capa, esp in PILA_4.items():
        t, mat = pila.get(capa, (None, None))
        if t is None or abs(t - esp) > 1e-4:
            malas.append(f"pila: {capa} de {t} mm (JLC04161H-7628: {esp})")
        if capa in ("dielectric 1", "dielectric 3") and mat != "7628":
            malas.append(f"pila: {capa} de material {mat} (prepreg 7628)")
    zonas = _zonas(p)
    gnd = [z for z in zonas if not uno(z, "keepout") and "In1.Cu" in capas_zona(z, cobre)]
    if not gnd:
        malas.append("no hay zona de cobre en In1.Cu (L2 GND)")
    for z in gnd:
        red = val(z, "net_name") or str(val(z, "net"))
        if red != "GND":
            malas.append(f"zona de {red} en In1.Cu: L2 es solo GND")
        elif "In1.Cu" not in {val(f, "layer") for f in hijos(z, "filled_polygon")}:
            malas.append("la zona de GND de In1.Cu no está rellena")
    huecos = []
    for z in zonas:
        k = uno(z, "keepout")
        if not k or "In1.Cu" not in capas_zona(z, cobre) or val(k, "copperpour") != "not_allowed":
            continue
        nombre = val(z, "name") or ""
        if not nombre.startswith(CORTES_L2):
            huecos.append(nombre or "(área sin nombre)")
    malas += [f"área de regla «{h}» corta L2 (solo «Antena U5» e «Isla SHT40»)" for h in huecos]
    pistas = sum(1 for n, i, j in trozos(p.texto_pcb) if n in ("segment", "arc")
                 and '(layer "In1.Cu")' in p.texto_pcb[i:j])
    if pistas:
        malas.append(f"{pistas} pistas en In1.Cu (L2 sin pistas)")
    return ("FALLA" if malas else "OK"), malas or [f"4 capas JLC04161H-7628; L2 de GND rellena, sin pistas ni más cortes "
                                                   f"que {', '.join(CORTES_L2)}"]


def layout_incrustados(p):
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    p.huellas_pcb()
    malas = []
    for n, i, j in trozos(p.texto_pcb):
        if n == "embedded_files":
            malas += [f"archivo incrustado: {val(f, 'name')}" for f in hijos(parse(p.texto_pcb[i:j]), "file")]
    return ("FALLA" if malas else "OK"), malas or ["sin archivos incrustados"]


def layout_salida(p):
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    p.huellas_pcb()
    m = re.search(r'\(outputdirectory "((?:\\.|[^"\\])*)"\)', p.texto_pcb)
    carpeta = m.group(1).replace("\\\\", "/").replace("\\", "/") if m else ""
    if not carpeta:
        return "OK", ["outputdirectory vacío"]
    raiz = raiz_repo(p.carpeta) or p.carpeta.parent.parent
    fabricacion = raiz / "fabricacion"
    if _absoluta(carpeta):
        return "FALLA", [f"outputdirectory «{carpeta}»: ruta absoluta; tiene que ser relativa al proyecto"]
    destino = (p.carpeta / carpeta).resolve()
    if not dentro(destino, fabricacion) or destino == fabricacion.resolve():
        return "FALLA", [f"outputdirectory «{carpeta}»: fuera de fabricacion/<versión> del repositorio ({destino})"]
    return "OK", [f"outputdirectory «{carpeta}» → fabricacion/{destino.relative_to(fabricacion.resolve()).as_posix()}"]


def tabla_restricciones(p):
    for candidata in (p.carpeta / "restricciones.csv", p.carpeta.parent.parent / "docs" / "diseno" / "restricciones.csv"):
        if candidata.is_file():
            return candidata
    return None


def layout_restricciones(p):
    tabla = tabla_restricciones(p)
    if not p.pcb.is_file() or tabla is None:
        return NA, ["no hay tabla de restricciones (restricciones.csv) todavía"]
    r = _restricciones.comprobar(p.pcb, _restricciones.leer_tabla(tabla), p.carpeta, p.nombre)
    malas = [f"{f['red']}: {'; '.join(f['motivos'])}" for f in r["filas"] if f["estado"] == "FALLA"]
    if r["vias_bajo_fab02"]:
        malas.append(f"{r['vias_bajo_fab02']} vías por debajo de FAB-02")
    if not malas and r["sin_datos"] == len(r["filas"]):
        return NA, [f"{tabla.name}: ninguna de las {len(r['filas'])} filas tiene pistas todavía"]
    return ("FALLA" if malas else "OK"), malas or [f"{tabla.name}: {len(r['filas'])} filas, {r['sin_datos']} sin datos"]


def _pads_smd(h):
    """Pads SMD de cobre que se sueldan (sin disipadores, fiduciales ni mecánicos)."""
    return [x for x in h["pads"] if x["tipo"] == "smd" and any(c.endswith(".Cu") for c in x["capas"])
            and not _huella.PADS_NEUTROS & set(x["props"])]


def layout_smd_cara(p):
    """Por los pads, no por el atributo: huella en B.Cu con pads SMD, o pad SMD en B.Cu con pasta.
    No cuenta lo que está fuera de los archivos de posición (puntos de prueba, puentes)."""
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    con_smd = [h for h in p.huellas_pcb() if _pads_smd(h) and "exclude_from_pos_files" not in h["attr"]]
    malas = [f"{h['ref']}: pads SMD en la cara inferior" for h in con_smd
             if h["capa"] == "B.Cu" or any("B.Cu" in x["capas"] and "B.Paste" in x["capas"] for x in _pads_smd(h))]
    return ("FALLA" if malas else "OK"), malas or [f"{len(con_smd)} huellas con pads SMD, todas arriba"]


def _montada(h):
    return not ({"board_only", "exclude_from_bom"} & set(h["attr"]))


def layout_3d(p):
    if not p.pcb.is_file():
        return NA, ["no hay PCB"]
    malas = []
    for h in p.huellas_pcb():
        if not _montada(h):
            continue
        if not h["modelos"]:
            malas.append(f"{h['ref']}: sin modelo 3D")
        malas += [f"{h['ref']}: no existe {m}" for m in h["modelos"] if not _huella.resolver_modelo(m, p.carpeta).is_file()]
    return ("FALLA" if malas else "OK"), malas or [f"{sum(_montada(h) for h in p.huellas_pcb())} huellas montadas con modelo"]


# ------------------------------------------------------------------ librerías

def librerias_formato(p):
    malas = []
    for tipo in ("sym", "fp"):
        archivo = p.carpeta / f"{tipo}-lib-table"
        if archivo.is_file():
            malas += [f"{tipo}-lib-table: {val(lib, 'name')} es de tipo {val(lib, 'type')}"
                      for lib in hijos(parse(leer(archivo)), "lib") if val(lib, "type") != "KiCad"]
    if p.libs.is_dir():
        for f in sorted(p.libs.rglob("*")):
            if f.is_file() and f.suffix.lower() in ANTIGUOS and "3d" not in f.relative_to(p.libs).parts[:1]:
                malas.append(f"{f.relative_to(p.libs).as_posix()}: formato no nativo")
            elif f.is_file() and f.parent.suffix == ".pretty" and f.suffix != ".kicad_mod":
                malas.append(f"{f.relative_to(p.libs).as_posix()}: no es .kicad_mod")
            elif f.suffix == ".kicad_sym" and not leer(f).lstrip().startswith("(kicad_symbol_lib"):
                malas.append(f"{f.name}: no es una librería de símbolos de KiCad")
    return ("FALLA" if malas else "OK"), malas or ["librerías en formato nativo"]


def _absoluta(ruta):
    return bool(re.match(r"^([A-Za-z]:[\\/]|/|\\\\)", ruta))


def librerias_rutas(p):
    malas, n = [], 0
    for tipo in ("sym", "fp"):
        archivo = p.carpeta / f"{tipo}-lib-table"
        if archivo.is_file():
            for lib in hijos(parse(leer(archivo)), "lib"):
                n += 1
                if not val(lib, "uri").startswith("${KIPRJMOD}"):
                    malas.append(f"{tipo}-lib-table: {val(lib, 'name')} → {val(lib, 'uri')}")
    malas += [f"{h['ref']} (PCB): modelo con ruta absoluta {m}" for h in p.huellas_pcb() for m in h["modelos"] if _absoluta(m)]
    for fpid in p.huellas_propias():
        malas += [f"{fpid}: modelo con ruta absoluta {m['ruta']}" for m in p.analisis(fpid)["modelos"] if m["absoluta"]]
    return ("FALLA" if malas else "OK"), malas or [f"{n} librerías en las tablas, todas con ${{KIPRJMOD}}"]


def librerias_campos(p):
    malas, n = [], 0
    for apodo, archivo in tabla_libs(p.carpeta, "sym").items():
        if not archivo.is_file():
            malas.append(f"{apodo}: no existe {archivo.name}")
            continue
        texto = leer(archivo)
        for nombre, i, j in trozos(texto):
            if nombre != "symbol":
                continue
            nodo = parse(texto[i:j])
            props = {c[1]: c[2] for c in hijos(nodo, "property") if len(c) > 2 and isinstance(c[2], str)}
            n += 1
            faltan = [c for c in SEIS if _campos.vacio(c, props.get(c, ""))]
            if faltan:
                malas.append(f"{apodo}:{nodo[1]}: falta {', '.join(faltan)}")
    return ("FALLA" if malas else "OK"), malas or [f"{n} símbolos propios"]


def librerias_patio(p):
    malas = []
    for fpid in p.huellas_propias():
        a = p.analisis(fpid)
        if not a["patio"]:
            malas.append(f"{fpid}: sin patio")
        elif a["patio_margen"] is not None and a["patio_margen"] < _huella.MARGEN_PATIO - 1e-9:
            malas.append(f"{fpid}: margen del patio {a['patio_margen']:g} mm")
    return ("FALLA" if malas else "OK"), malas or [f"{len(p.huellas_propias())} huellas propias"]


def librerias_serigrafia(p):
    malas = []
    for fpid in p.huellas_propias():
        a = p.analisis(fpid)
        if a["serigrafia_sobre_pads"]:
            textos = f" (textos: {', '.join(a['serigrafia_textos'])})" if a["serigrafia_textos"] else ""
            malas.append(f"{fpid}: {a['serigrafia_sobre_pads']} gráficos o textos de serigrafía sobre pads{textos}")
    return ("FALLA" if malas else "OK"), malas or [f"{len(p.huellas_propias())} huellas propias"]


def librerias_attr(p):
    """Atributo smd / through_hole de cada huella propia y de cada huella de la PCB, frente a sus pads."""
    malas = [f"{fpid}: {p.analisis(fpid)['attr_incoherente']}" for fpid in p.huellas_propias()
             if p.analisis(fpid)["attr_incoherente"]]
    for h in p.huellas_pcb():
        motivo = _huella.atributo_incoherente(h["attr"], h["pads"])
        if motivo:
            malas.append(f"{h['ref']} (PCB, {h['fpid']}): {motivo}")
    return ("FALLA" if malas else "OK"), malas or [f"{len(p.huellas_propias())} huellas propias y {len(p.huellas_pcb())} de la PCB"]


def librerias_3d(p):
    malas, respaldo, fuera_bom = [], [], {s["props"].get("Footprint") for _, s in p.piezas() if not s["in_bom"]}
    en_bom = {s["props"].get("Footprint") for _, s in p.piezas() if s["in_bom"]}
    todas = sorted(set(p.huellas_propias()) | set(p.huellas_usadas()))
    for fpid in todas:
        a = p.analisis(fpid)
        if a is None:
            continue
        if not a["modelos"]:
            if fpid in en_bom or fpid not in fuera_bom and fpid not in p.huellas_usadas():
                malas.append(f"{fpid}: sin modelo 3D")
            continue
        for m in a["modelos"]:
            if not m["existe"]:
                if modelo_de_respaldo(m["ruta"], p.libs / "3d") and m["ext"].lower() in (".step", ".stp"):
                    respaldo.append(fpid)   # el oficial falta y libraries/3d tiene el de respaldo (sincronizar.py lo enlaza)
                else:
                    malas.append(f"{fpid}: no existe {m['ruta']}")
            elif m["ext"].lower() not in (".step", ".stp"):
                malas.append(f"{fpid}: el modelo no es STEP ({m['ext']})")
    nota = f"; respaldo en libraries/3d: {', '.join(respaldo)}" if respaldo else ""
    return ("FALLA" if malas else "OK"), malas or [f"{len(todas)} huellas usadas o propias{nota}"]


def librerias_gitattributes(p):
    raiz = next((c for c in p.carpeta.parents if (c / ".gitattributes").is_file()), None)
    if raiz is None or not (p.libs / "3d").is_dir():
        return NA, ["no hay .gitattributes o carpeta libraries/3d"]
    binarias = set(re.findall(r"^\*\.(\S+)\s+.*\bbinary\b", (raiz / ".gitattributes").read_text(encoding="utf-8"), re.M))
    usadas = {f.suffix[1:] for f in (p.libs / "3d").rglob("*") if f.is_file() and f.suffix[1:].lower() in MODELOS_3D}
    malas = [f"*.{ext} no está como binary en .gitattributes" for ext in sorted(usadas - binarias)]
    for ext in MODELOS_3D:
        malas += [f"*.{v} no está como binary en .gitattributes" for v in (ext, ext.upper())
                  if (ext in binarias or ext.upper() in binarias) and v not in binarias]
    return ("FALLA" if malas else "OK"), sorted(set(malas)) or [f"extensiones en uso: {', '.join(sorted(usadas)) or '—'}"]


FECHA = re.compile(r"20\d\d-\d\d-\d\d")
TIPO = re.compile(r"\b(basic|extended)\b", re.I)


def codigos_lcsc(texto):
    """Códigos LCSC de un campo o una celda, sin los que van entre paréntesis (alternativas)."""
    return re.findall(r"(?<![A-Za-z0-9])C\d{3,}(?!\d)", re.sub(r"\([^)]*\)", " ", texto))


def fuentes_fichas(carpeta):
    """{código LCSC: [(archivo, tiene tipo, tiene fecha, tiene datasheet)]} de las fichas de componentes.

    Ficha de pieza (`<MPN>.md` con cabecera YAML): el código está en `lcsc:`, y el tipo, la fecha y el
    datasheet en `tipo_jlcpcb`, `stock_consultado` y `datasheet*` de esa cabecera. Ficha de bloque
    (tabla con columna «LCSC»): el código está en esa columna; el tipo, en la fila; la fecha, en la
    fila o en el archivo; el datasheet, en el archivo. Una cita en otro sitio no cuenta."""
    fuentes = {}
    for f in sorted(Path(carpeta).glob("*.md")):
        texto = f.read_text(encoding="utf-8", errors="replace")
        cab = re.match(r"---\r?\n(.*?)\r?\n---", texto, re.S)
        if cab:
            campos_ = dict(re.findall(r"^([A-Za-z_]+):[ \t]*(.*)$", cab.group(1), re.M))
            hay = (bool(TIPO.search(campos_.get("tipo_jlcpcb", ""))), bool(FECHA.search(campos_.get("stock_consultado", ""))),
                   any(v.strip() for k, v in campos_.items() if k.startswith("datasheet")))
            for c in codigos_lcsc(campos_.get("lcsc", "")):
                fuentes.setdefault(c, []).append((f.name,) + hay)
        col = None
        for linea in texto.splitlines():
            if not linea.lstrip().startswith("|"):
                col = None
                continue
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if col is None:
                col = next((k for k, c in enumerate(celdas) if c.strip("*` ").upper() == "LCSC"), -1)
                continue
            if col < 0 or col >= len(celdas) or set(linea.replace("|", "").strip()) <= set("-: "):
                continue
            hay = (any(TIPO.search(c) for c in celdas), bool(FECHA.search(linea) or FECHA.search(texto)),
                   "datasheet" in texto.lower())
            for c in codigos_lcsc(celdas[col]):
                fuentes.setdefault(c, []).append((f.name,) + hay)
    return fuentes


def librerias_fichas(p):
    if not p.componentes.is_dir():
        return NA, ["no hay carpeta ../componentes"]
    fuentes = fuentes_fichas(p.componentes)
    codigos = {}
    for _, s in p.piezas():
        if s["in_bom"] and s["props"].get("LCSC Part#", "").strip():
            codigos.setdefault(s["props"]["LCSC Part#"].strip(), []).append(s["ref"])
    malas = []
    for codigo, refs in sorted(codigos.items()):
        if codigo not in fuentes:
            malas.append(f"{codigo} ({_campos.rangos(refs)}): sin ficha (campo lcsc de una ficha o columna LCSC de una ficha de bloque)")
            continue
        mejor = max(fuentes[codigo], key=lambda x: sum(x[1:]))
        faltan = [que for que, hay in zip(("tipo Basic/Extended", "fecha", "datasheet"), mejor[1:]) if not hay]
        if faltan:
            malas.append(f"{codigo} ({_campos.rangos(refs)}): a su ficha ({mejor[0]}) le falta {', '.join(faltan)}")
    return ("FALLA" if malas else "OK"), malas or [f"{len(codigos)} códigos LCSC con ficha"]


LISTA = [
    ("esquema.hojas", esquema_hojas, "todo cuelga de la raíz, sin piezas en ella ni hojas huérfanas"),
    ("esquema.campos", esquema_campos, "los seis campos en lo que va al BOM; Value, Footprint y Description en el resto"),
    ("esquema.huellas", esquema_huellas, "la huella asignada existe (librerías del proyecto u oficiales de KiCad 10)"),
    ("esquema.vias", esquema_vias, "las huellas con vías cumplen FAB-02 (taladro ≥ 0,3, corona ≥ 0,6)"),
    ("esquema.dnp", esquema_dnp, "DNP igual en la hoja, en la tabla de campos y en la PCB; texto «no montar» con DNP"),
    ("esquema.cruces", esquema_cruces, "ningún cable cruza un símbolo, un pin o un texto; ningún texto se solapa (KIC-06)"),
    ("esquema.sueltas", esquema_sueltas, "cada etiqueta o símbolo de alimentación, en un pin o sobre un cable (KIC-06)"),
    ("esquema.recuadros", esquema_recuadros, "cada pieza, dentro de un recuadro de trazo y punto con título (KIC-06)"),
    ("esquema.etiquetas", esquema_etiquetas, "ninguna etiqueta repetida dentro de un recuadro: ahí se usan cables (KIC-06)"),
    ("esquema.pcb_main", esquema_pcb_main, "huellas que cambian frente a main, declaradas en la sección marcada de los partes"),
    ("layout.zonas", layout_zonas, "cada zona de cobre tiene relleno guardado en cada una de sus capas"),
    ("layout.capas", layout_capas, "4 capas JLC04161H-7628; L2 (In1.Cu) de GND rellena, sin pistas ni más cortes que la antena y la isla"),
    ("layout.incrustados", layout_incrustados, "la PCB no lleva archivos incrustados"),
    ("layout.salida", layout_salida, "`outputdirectory` vacío o relativo y dentro de <repo>/fabricacion/<versión>"),
    ("layout.restricciones", layout_restricciones, "anchos, separaciones y vías de la tabla de restricciones (restricciones.py)"),
    ("layout.smd_cara", layout_smd_cara, "por los pads: ninguna huella con pads SMD en la cara inferior"),
    ("layout.3d", layout_3d, "todas las huellas montadas tienen modelo 3D y el archivo existe"),
    ("librerias.formato", librerias_formato, "formato nativo, sin JSON de EasyEDA ni formatos antiguos"),
    ("librerias.rutas", librerias_rutas, "tablas de librerías y modelos 3D con ${KIPRJMOD}, sin rutas absolutas"),
    ("librerias.campos", librerias_campos, "los símbolos propios llevan los seis campos"),
    ("librerias.patio", librerias_patio, "las huellas propias tienen patio con margen ≥ 0,1 mm"),
    ("librerias.serigrafia", librerias_serigrafia, "sin gráficos ni textos (caja aproximada) de serigrafía sobre pads"),
    ("librerias.attr", librerias_attr, "atributo smd / through_hole coherente con los pads (huellas propias y PCB)"),
    ("librerias.3d", librerias_3d, "modelo 3D de cada huella usada o propia: existe y es STEP"),
    ("librerias.gitattributes", librerias_gitattributes, "las extensiones de los modelos 3D están como `binary`"),
    ("librerias.fichas", librerias_fichas, "cada código LCSC del BOM tiene ficha (campo lcsc o columna LCSC) con tipo, fecha y datasheet"),
]
PUNTOS = [(clave, funcion) for clave, funcion, _ in LISTA]


def resumen(ruta, solo=None):
    """Resultado de los puntos: {'puntos': [...], 'lineas': [...], 'fallan': n}. No lanza excepciones."""
    try:
        p = Proyecto(ruta)
    except Exception as e:  # el informe de verificar.py no debe caerse por esto
        return {"puntos": [], "lineas": [f"Puntos [auto]: no se pudieron comprobar ({e})"], "fallan": 0}
    puntos = []
    for clave, funcion in PUNTOS:
        if solo and clave != solo:
            continue
        try:
            estado, detalle = funcion(p)
        except Exception as e:
            estado, detalle = "ERROR", [f"{type(e).__name__}: {e}"]
        puntos.append({"punto": clave, "estado": estado, "n": len(detalle) if estado == "FALLA" else 0, "detalle": detalle})
    cuenta = {e: sum(x["estado"] == e for x in puntos) for e in ("OK", "FALLA", NA, "ERROR")}
    lineas = [f"Puntos [auto] {len(puntos):>3}  (OK {cuenta['OK']}, fallan {cuenta['FALLA']}, no aplican {cuenta[NA]}"
              + (f", error {cuenta['ERROR']}" if cuenta["ERROR"] else "") + ")"]
    for x in puntos:
        primero = x["detalle"][0] if x["detalle"] else ""
        cuantas = f"{x['n']} · " if x["estado"] == "FALLA" else ""
        lineas.append(f"  {x['estado']:<5} {x['punto']:<24} {cuantas}{primero}"[:150])
    return {"puntos": puntos, "lineas": lineas, "fallan": cuenta["FALLA"] + cuenta["ERROR"]}


def para_verificar(carpeta):
    """Lo que `herramientas/verificar.py` añade a su resumen: no cambia su resultado ni puede hacerlo fallar."""
    r = resumen(carpeta)
    return {"fallan": r["fallan"], "puntos": {x["punto"]: x["estado"] for x in r["puntos"]}, "lineas": r["lineas"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proyecto", nargs="?", help="carpeta del proyecto o .kicad_pro")
    ap.add_argument("--punto", help="enseña todas las incidencias de un punto")
    ap.add_argument("--lista", action="store_true", help="los puntos y lo que mira cada uno")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--detalle", metavar="ARCHIVO", help="guarda todas las incidencias de todos los puntos")
    args = ap.parse_args()
    if args.lista:
        emitir([f"{clave:<24} {que}" for clave, _, que in LISTA])
        return 0
    if not args.proyecto:
        raise Fallo("falta el proyecto (o --lista)")
    if args.punto and args.punto not in dict(PUNTOS):
        raise Fallo(f"no existe el punto {args.punto}: {', '.join(k for k, _ in PUNTOS)}")
    r = resumen(args.proyecto, args.punto)
    if args.json:
        print(json.dumps({"puntos": r["puntos"], "fallan": r["fallan"]}, ensure_ascii=False))
    elif args.punto:
        x = r["puntos"][0]
        emitir([f"{x['punto']}: {x['estado']} ({len(x['detalle'])} líneas)"] + x["detalle"], detalle=args.detalle)
    else:
        if args.detalle:
            Path(args.detalle).write_text("\n".join(f"{x['punto']}\t{x['estado']}\t{d}" for x in r["puntos"] for d in x["detalle"]) + "\n",
                                          encoding="utf-8")
        emitir(r["lineas"], pista="--punto NOMBRE")
    return 1 if r["fallan"] else 0


if __name__ == "__main__":
    principal(main)
