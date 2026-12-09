"""Anchos, separaciones y vías por red de la PCB frente a una tabla de restricciones.

Uso:
    python herramientas/kicad/restricciones.py hardware/v2 docs/diseno/restricciones.csv
    python herramientas/kicad/restricciones.py placa.kicad_pcb tabla.md --json

Tabla: CSV (coma o punto y coma) o Markdown con `Red | Corriente | Ancho mín. | Separación | …` y, opcionales,
`Vía` (taladro/corona, «0,3/0,6»), `Tramo` y `Separación por red`. `Red`: nombres separados por comas, con
comodines (`OUT*`), frente al nombre completo y a su último tramo (`/Salidas/OUT1` → `OUT1`). Cotas en mm.
  - ancho: la pista más estrecha de la fila frente a «Ancho mín.»;
  - separación: la regla que aplicará el DRC (clase o .kicad_dru) y la distancia medida entre pistas y vías
    de redes distintas en la misma capa (pads y zonas los mide el DRC);
  - vías: taladro y corona frente a «Vía» o, sin columna, a FAB-02 (0,3 / 0,6).
`Tramo` («U7-U12 J4-J9.1»): la fila mide solo las pistas que unen esos pads en cada red (las ramas que no llevan
a ellos quedan fuera). `Separación por red` («USB_D* = 0,2; OUT* = 1»; sin cifra, exenta): otra separación frente
a esas redes. Formato y límites en el README. Una fila sin pistas da «sin datos». Solo lee; sale con 1 si alguna
fila falla.
"""
import argparse
import csv
import fnmatch
import io
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import Fallo, emitir, hijos, leer, parse, principal, proyecto, trozos, uno, val  # noqa: E402

FAB02 = (0.3, 0.6)
EPS = 1e-4      # mm: margen de las comparaciones (coordenadas en nm redondeadas: 128,45 puede ser 128,449999)
TOL = 1e-4      # mm: tolerancia de conexión (anclas de KiCad)


def numero(celda):
    """Primer número de una celda («≥ 1,2 mm» → 1.2); None si no hay."""
    m = re.search(r"\d+(?:[.,]\d+)?", celda or "")
    return float(m.group(0).replace(",", ".")) if m else None


def _vacia(celda):
    return not (celda or "").strip() or (celda or "").strip() in ("—", "-", "–")


def leer_tramo(celda):
    """Pads del tramo: lista de (prefijo, primero, último, pad o None). «U7-U12 J4-J9.1 U1.2» ; vacía → None."""
    if _vacia(celda):
        return None
    pads = []
    for t in re.split(r"[\s,;]+", celda.replace("`", "").strip()):
        m = re.fullmatch(r"([A-Za-z_#]+)(\d+)(?:-(?:[A-Za-z_#]+)?(\d+))?(?:\.(\S+))?", t)
        if not m:
            raise Fallo(f"Tramo «{celda}»: no se entiende «{t}» (REF, REF1-REF2 o REF.pad)")
        pads.append((m.group(1), int(m.group(2)), int(m.group(3) or m.group(2)), m.group(4)))
    return pads


def leer_sep_red(celda):
    """Grupos de `Separación por red`: [(patrones, separación o None = exenta)]. «A, B = 0,2; C»."""
    grupos = []
    for g in (celda or "").replace("`", "").split(";"):
        if _vacia(g):
            continue
        patrones, cifra = (g.rsplit("=", 1) + [""])[:2] if "=" in g else (g, "")
        patrones = [p.strip() for p in patrones.split(",") if p.strip()]
        if not patrones:
            raise Fallo(f"Separación por red «{celda}»: grupo sin redes")
        grupos.append((patrones, numero(cifra)))
    return grupos


def leer_tabla(ruta):
    """Filas: dict con redes (patrones), ancho, separacion, via (taladro, corona), tramo, sep_red, texto y elemento."""
    texto = Path(ruta).read_text(encoding="utf-8-sig")
    lineas = [l for l in texto.splitlines() if l.strip()]
    md = [l for l in lineas if l.strip().startswith("|")]
    if md:
        celdas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in md]
        celdas = [f for f in celdas if not all(re.fullmatch(r":?-{2,}:?", c) for c in f)]
    else:
        sep = ";" if lineas[0].count(";") > lineas[0].count(",") else ","
        celdas = [[c.strip() for c in f] for f in csv.reader(io.StringIO(texto), delimiter=sep) if f]
    if not celdas:
        raise Fallo(f"{ruta}: tabla vacía")
    cab = [re.sub(r"[^a-záéíóúñ]", "", c.lower()) for c in celdas[0]]

    def col(*nombres, salvo=None):
        return next((i for i, c in enumerate(cab) if i != salvo and any(c.startswith(n) for n in nombres)), None)

    i_red, i_ancho, i_via, i_tramo = col("red", "net"), col("ancho"), col("vía", "via"), col("tramo")
    i_elem = col("elemento")
    i_sred = col("separaciónporred", "separacionporred")
    i_sep = col("separaci", "clearance", salvo=i_sred)
    if i_red is None or (i_ancho is None and i_sep is None):
        raise Fallo(f"{ruta}: faltan las columnas Red y Ancho mín. o Separación")
    filas = []
    for f in celdas[1:]:
        f = f + [""] * (len(cab) - len(f))
        redes = [re.sub(r"^\*\*(.*)\*\*$", r"\1", r.strip()) for r in re.split(r"[,;]\s*", f[i_red].replace("`", "")) if r.strip()]
        if not redes:
            continue
        via = None
        if i_via is not None and numero(f[i_via]) is not None:
            nums = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", f[i_via])]
            via = (nums[0], nums[1] if len(nums) > 1 else FAB02[1])
        filas.append({"redes": redes, "ancho": numero(f[i_ancho]) if i_ancho is not None else None,
                      "separacion": numero(f[i_sep]) if i_sep is not None else None, "via": via, "texto": f[i_red],
                      "tramo": leer_tramo(f[i_tramo]) if i_tramo is not None else None,
                      "sep_red": leer_sep_red(f[i_sred]) if i_sred is not None else [],
                      "elemento": f[i_elem] if i_elem is not None else ""})
    return filas


def _rotar(x, y, grados):
    """Giro de KiCad (positivo = antihorario en pantalla, con y hacia abajo)."""
    a = math.radians(grados)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def _puntos(nodo):
    pts = uno(nodo, "pts") or []
    return [(float(p[1]), float(p[2])) for p in pts[1:] if isinstance(p, list) and p and p[0] == "xy"]


def leer_pcb(pcb, con_pads=False):
    """Pistas (con arcos, por su cuerda) y vías: listas de dict con red, ancho, capa y extremos; redes.
    Con `con_pads`, también pads (centro, giro, tamaño, capas) y zonas de cobre (islas rellenas por capa)."""
    texto = leer(pcb)
    pistas, vias, pads, zonas = [], [], [], []
    redes = set(re.findall(r'\(net "((?:\\.|[^"\\])*)"\)', texto))
    for nombre, i, j in trozos(texto):
        if nombre in ("segment", "arc"):
            n = parse(texto[i:j])
            a, b = uno(n, "start"), uno(n, "end")
            pistas.append({"red": val(n, "net"), "ancho": float(val(n, "width", "0")), "capa": val(n, "layer"),
                           "a": (float(a[1]), float(a[2])), "b": (float(b[1]), float(b[2]))})
        elif nombre == "via":
            n = parse(texto[i:j])
            at = uno(n, "at")
            vias.append({"red": val(n, "net"), "corona": float(val(n, "size", "0")), "taladro": float(val(n, "drill", "0")),
                         "a": (float(at[1]), float(at[2])), "b": (float(at[1]), float(at[2]))})
        elif con_pads and nombre == "footprint":
            n = parse(texto[i:j])
            ref = next((c[2] for c in hijos(n, "property") if len(c) > 2 and c[1] == "Reference"), "")
            at = uno(n, "at") or ["at", "0", "0"]
            fx, fy, fa = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
            for p in hijos(n, "pad"):
                red = val(p, "net")
                if not red:
                    continue
                pat, tam = uno(p, "at"), uno(p, "size") or ["size", "0", "0"]
                dx, dy = _rotar(float(pat[1]), float(pat[2]), fa)
                w, h = float(tam[1]), float(tam[2] if len(tam) > 2 else tam[1])
                giro = float(pat[3]) if len(pat) > 3 else 0.0       # en la PCB, el giro del pad ya incluye el de la huella
                for prim in hijos(uno(p, "primitives") or [], "gr_poly"):   # pad custom: caja de sus polígonos
                    xs, ys = zip(*_puntos(prim)) if _puntos(prim) else ((0,), (0,))
                    w, h = max(w, 2 * max(map(abs, xs))), max(h, 2 * max(map(abs, ys)))
                pads.append({"ref": ref, "num": p[1], "red": red, "c": (fx + dx, fy + dy), "giro": giro, "w": w, "h": h,
                             "capas": (uno(p, "layers") or ["layers"])[1:]})
        elif con_pads and nombre == "zone":
            n = parse(texto[i:j])
            red = val(n, "net")
            if not red or uno(n, "keepout"):
                continue
            capas = (uno(n, "layers") or uno(n, "layer") or ["layer"])[1:]
            islas = [(val(f, "layer"), _puntos(f)) for f in hijos(n, "filled_polygon")]
            if not islas:      # sin rellenar: el contorno, en cada capa
                islas = [(c, _puntos(uno(n, "polygon") or [])) for c in capas]
            for capa, pts in islas:
                if len(pts) >= 3:
                    xs, ys = zip(*pts)
                    zonas.append({"red": red, "capa": capa, "pts": pts, "caja": (min(xs), min(ys), max(xs), max(ys))})
    if con_pads:
        return pistas, vias, redes - {""}, pads, zonas
    return pistas, vias, redes - {""}


def casa(patron, red):
    return fnmatch.fnmatchcase(red, patron) or fnmatch.fnmatchcase(red.rsplit("/", 1)[-1], patron)


def pad_del_tramo(tramo, pad):
    m = re.fullmatch(r"([A-Za-z_#]+)(\d+)", pad["ref"])
    return bool(m) and any(m.group(1) == pre and a <= int(m.group(2)) <= b and (num is None or num == pad["num"])
                           for pre, a, b, num in tramo)


def reglas_separacion(carpeta, nombre):
    """Función red → (separación que aplicará el DRC, origen) según el .kicad_pro y el .kicad_dru."""
    clases, patrones, asignadas, por_clase, por_red = {"Default": 0.0}, [], {}, {}, {}
    pro = Path(carpeta) / f"{nombre}.kicad_pro"
    if pro.is_file():
        ns = json.loads(pro.read_text(encoding="utf-8")).get("net_settings") or {}
        clases = {c["name"]: float(c.get("clearance", 0)) for c in ns.get("classes") or []} or clases
        patrones = [(p.get("pattern", ""), p.get("netclass", "")) for p in ns.get("netclass_patterns") or []]
        asignadas = ns.get("netclass_assignments") or {}
    dru = Path(carpeta) / f"{nombre}.kicad_dru"
    if dru.is_file():
        texto = leer(dru)
        for n, i, j in trozos("(x " + texto + ")"):
            if n != "rule":
                continue
            regla = parse(("(x " + texto + ")")[i:j])
            cond = val(regla, "condition")
            minimo = next((numero(val(c, "min")) for c in regla if isinstance(c, list) and c[:2] == ["constraint", "clearance"]), None)
            if minimo is None or re.match(r"\s*A\.Type\s*==\s*'Via'\s*&&", cond or ""):
                continue        # una regla solo de vías (vías frente a analógicas, SPEC-0047) no es la separación de la red
            for clase in re.findall(r"[AB]\.NetClass\s*==\s*'([^']+)'", cond):
                por_clase[clase] = max(por_clase.get(clase, 0), minimo)
            for red in re.findall(r"[AB]\.NetName\s*==\s*'([^']+)'", cond):
                por_red[red] = max(por_red.get(red, 0), minimo)

    def de(red):
        mias = list(asignadas.get(red) or [])
        for patron, clase in patrones:
            try:
                if fnmatch.fnmatchcase(red, patron) or re.fullmatch(patron, red):
                    mias.append(clase)
            except re.error:
                pass
        mias = mias or ["Default"]
        mejor, origen = max(((clases.get(c, 0.0), f"clase {c}") for c in mias), key=lambda t: t[0])
        for c in mias:
            if por_clase.get(c, 0) > mejor:
                mejor, origen = por_clase[c], f"regla .kicad_dru de la clase {c}"
        if por_red.get(red, 0) > mejor:
            mejor, origen = por_red[red], "regla .kicad_dru de la red"
        return mejor, origen

    return de


def _proyeccion(p, a, b):
    """(distancia de p al segmento ab, parámetro 0…1 del punto más cercano)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy), t


def _dist_punto(p, a, b):
    return _proyeccion(p, a, b)[0]


def _cortan(a, b, c, d):
    def lado(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return lado(a, b, c) * lado(a, b, d) < 0 and lado(c, d, a) * lado(c, d, b) < 0


def distancia(s, t):
    """Separación entre cobres de dos pistas o vías (negativa si se solapan)."""
    if _cortan(s["a"], s["b"], t["a"], t["b"]):
        centro = 0.0
    else:
        centro = min(_dist_punto(s["a"], t["a"], t["b"]), _dist_punto(s["b"], t["a"], t["b"]),
                     _dist_punto(t["a"], s["a"], s["b"]), _dist_punto(t["b"], s["a"], s["b"]))
    return centro - s.get("ancho", s.get("corona", 0)) / 2 - t.get("ancho", t.get("corona", 0)) / 2


def _en_pad(p, pad, margen=TOL):
    dx, dy = p[0] - pad["c"][0], p[1] - pad["c"][1]
    a = math.radians(pad["giro"])
    lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return abs(lx) <= pad["w"] / 2 + margen and abs(ly) <= pad["h"] / 2 + margen


def _en_capa(pad, capa):
    c = pad["capas"]
    return capa in c or "*.Cu" in c or ("F&B.Cu" in c and capa in ("F.Cu", "B.Cu"))


def _dentro(p, zona):
    x0, y0, x1, y1 = zona["caja"]
    if not (x0 - TOL <= p[0] <= x1 + TOL and y0 - TOL <= p[1] <= y1 + TOL):
        return False
    pts, dentro = zona["pts"], False
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        if (ya > p[1]) != (yb > p[1]) and p[0] < xa + (p[1] - ya) * (xb - xa) / (yb - ya):
            dentro = not dentro
    return dentro


def tramo_de_red(pistas, vias, pads, zonas, terminales):
    """Pistas (índices) y vías (índices) del subárbol mínimo que une los pads `terminales` (índices en `pads`).

    Grafo con las conexiones de KiCad (un extremo de pista dentro de otra pista, de una vía, de un pad o del relleno
    de una zona; el centro de una vía o de un pad sobre una pista la parte en dos). Se podan una y otra vez las hojas
    que no son pads del tramo: lo que queda une esos pads. Un lazo no se poda (sus pistas cuentan como tramo)."""
    padre = []

    def nuevo():
        padre.append(len(padre))
        return len(padre) - 1

    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    def unir(x, y):
        padre[raiz(x)] = raiz(y)

    n_pad, n_via, n_zona = [nuevo() for _ in pads], [nuevo() for _ in vias], [nuevo() for _ in zonas]
    extremos = [(nuevo(), nuevo()) for _ in pistas]
    ataduras = [[(0.0, a), (1.0, b)] for a, b in extremos]
    for k, z in enumerate(zonas):
        x0, y0, x1, y1 = z["caja"]
        for j, pad in enumerate(pads):
            r, (cx, cy) = max(pad["w"], pad["h"]), pad["c"]
            if not (_en_capa(pad, z["capa"]) and x0 - r <= cx <= x1 + r and y0 - r <= cy <= y1 + r):
                continue
            if _dentro(pad["c"], z) or any(_en_pad(q, pad, 0.01) for q in z["pts"]):    # radios del alivio térmico
                unir(n_pad[j], n_zona[k])
        for j, v in enumerate(vias):
            if _dentro(v["a"], z):
                unir(n_via[j], n_zona[k])
    for i, s in enumerate(pistas):
        for lado, p in enumerate((s["a"], s["b"])):
            nodo = extremos[i][lado]
            for j, pad in enumerate(pads):
                if _en_capa(pad, s["capa"]) and _en_pad(p, pad):
                    unir(nodo, n_pad[j])
            for j, v in enumerate(vias):
                if math.hypot(p[0] - v["a"][0], p[1] - v["a"][1]) <= v["corona"] / 2 + TOL:
                    unir(nodo, n_via[j])
            for k, z in enumerate(zonas):
                if z["capa"] == s["capa"] and _dentro(p, z):
                    unir(nodo, n_zona[k])
        for j, t in enumerate(pistas):
            if j != i and t["capa"] == s["capa"]:
                for lado, p in enumerate((t["a"], t["b"])):
                    d, u = _proyeccion(p, s["a"], s["b"])
                    if d <= s["ancho"] / 2 + TOL:
                        ataduras[i].append((u, extremos[j][lado]))
        for j, v in enumerate(vias):
            d, u = _proyeccion(v["a"], s["a"], s["b"])
            if d <= s["ancho"] / 2 + TOL:
                ataduras[i].append((u, n_via[j]))
        for j, pad in enumerate(pads):
            d, u = _proyeccion(pad["c"], s["a"], s["b"])
            if _en_capa(pad, s["capa"]) and d <= s["ancho"] / 2 + TOL:
                ataduras[i].append((u, n_pad[j]))
    aristas = []
    for i, s in enumerate(pistas):
        largo = math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]) or 1.0
        grupo = None
        for u, nodo in sorted(ataduras[i]):
            if grupo is not None and (u - grupo[0]) * largo <= 0.001:
                unir(nodo, grupo[1])
                continue
            if grupo is not None:
                aristas.append((grupo[1], nodo, i))
            grupo = (u, nodo)
    aristas = [(raiz(a), raiz(b), i) for a, b, i in aristas]
    aristas = [e for e in aristas if e[0] != e[1]]
    term = {raiz(n_pad[j]) for j in terminales}
    incid = defaultdict(set)
    for k, (a, b, _) in enumerate(aristas):
        incid[a].add(k)
        incid[b].add(k)
    cola = [n for n, ks in incid.items() if len(ks) == 1 and n not in term]
    while cola:
        n = cola.pop()
        if len(incid[n]) != 1 or n in term:
            continue
        k = incid[n].pop()
        a, b, _ = aristas[k]
        otro = b if a == n else a
        incid[otro].discard(k)
        if len(incid[otro]) == 1 and otro not in term:
            cola.append(otro)
    vivas = {k for ks in incid.values() for k in ks}
    nodos = {raiz(x) for k in vivas for x in aristas[k][:2]}
    return {aristas[k][2] for k in vivas}, {j for j in range(len(vias)) if raiz(n_via[j]) in nodos}


def fuera_de_pads(pistas, pads):
    """Pistas sin el trozo que queda dentro de un pad de su red y capa: ese trozo es cobre del pad, y la separación
    a otras redes no se mide desde los pads (paso fino de J2, U6 o U5). Una pista entera dentro de pads desaparece."""
    por_red = defaultdict(list)
    for pad in pads:
        por_red[pad["red"]].append(pad)
    salida = []
    for s in pistas:
        suyos = [pad for pad in por_red.get(s["red"], ()) if _en_capa(pad, s["capa"])]
        if not suyos:
            salida.append(s)
            continue
        a, b = s["a"], s["b"]

        def dentro(u):
            q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            return any(_en_pad(q, pad, 0.0) for pad in suyos)

        def borde(u_in, u_out):     # bisección hasta el borde del pad
            for _ in range(30):
                m = (u_in + u_out) / 2
                u_in, u_out = (m, u_out) if dentro(m) else (u_in, m)
            return u_out
        u0 = borde(0.0, 1.0) if dentro(0.0) else 0.0
        u1 = borde(1.0, u0) if dentro(1.0) else 1.0
        if u1 - u0 <= 1e-6 or (dentro(0.0) and dentro(1.0) and dentro((u0 + u1) / 2)):
            continue
        salida.append({**s, "a": (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0),
                       "b": (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)})
    return salida


def separacion_medida(mias, otras, limite, exigida=None):
    """Peor separación entre los elementos `mias` y los de otras redes en la misma capa, buscando hasta `limite` + 1 mm.
    `exigida(red)` da la separación pedida frente a cada red (None: exenta); sin ella, `limite`. Devuelve
    (distancia, red propia, otra red, separación pedida) de la pareja con menos margen, o None."""
    celda, rejilla = 2.0, {}
    for k, t in enumerate(otras):
        for cx in range(int(min(t["a"][0], t["b"][0]) // celda) - 1, int(max(t["a"][0], t["b"][0]) // celda) + 2):
            for cy in range(int(min(t["a"][1], t["b"][1]) // celda) - 1, int(max(t["a"][1], t["b"][1]) // celda) + 2):
                rejilla.setdefault((cx, cy), []).append(k)
    menor = None
    alcance = int((limite + 1.0) // celda) + 1
    for s in mias:
        cerca = set()
        for cx in range(int(min(s["a"][0], s["b"][0]) // celda) - alcance, int(max(s["a"][0], s["b"][0]) // celda) + alcance + 1):
            for cy in range(int(min(s["a"][1], s["b"][1]) // celda) - alcance, int(max(s["a"][1], s["b"][1]) // celda) + alcance + 1):
                cerca.update(rejilla.get((cx, cy), ()))
        for k in cerca:
            t = otras[k]
            if t["red"] == s["red"] or (s.get("capa") and t.get("capa") and s["capa"] != t["capa"]):
                continue
            pedida = exigida(t["red"]) if exigida else limite
            if pedida is None:
                continue
            d = distancia(s, t)
            if menor is None or d - pedida < menor[0] - menor[3]:
                menor = (d, s["red"], t["red"], pedida)
    return menor


def _exigida(fila):
    def de(red):
        for patrones, cifra in fila["sep_red"]:
            if any(casa(p, red) for p in patrones):
                return cifra
        return fila["separacion"]
    return de


def comprobar(pcb, tabla, carpeta=None, nombre=None):
    """Resultado por fila y global: dict con 'filas' y 'vias_bajo_fab02'."""
    pistas, vias, redes, pads, zonas = leer_pcb(pcb, con_pads=True)
    regla = reglas_separacion(carpeta or Path(pcb).parent, nombre or Path(pcb).stem)
    recortadas = fuera_de_pads(pistas, pads)
    todo = recortadas + vias
    por_red = defaultdict(lambda: ([], [], [], []))
    for lista, k in ((pistas, 0), (vias, 1), (pads, 2), (zonas, 3)):
        for x in lista:
            por_red[x["red"]][k].append(x)
    filas = []
    for fila in tabla:
        fila = {"tramo": None, "sep_red": [], **fila}
        mias = sorted(r for r in redes if any(casa(p, r) for p in fila["redes"]))
        r = {"red": fila["texto"], "redes": mias, "estado": "OK", "motivos": []}
        mis_pistas = [p for p in pistas if p["red"] in mias]
        mis_vias = [v for v in vias if v["red"] in mias]
        if fila["tramo"]:
            r["pistas_red"] = len(mis_pistas)
            mis_pistas, mis_vias = [], []
            for red in mias:
                ps, vs, pd, zs = por_red[red]
                term = [j for j, pad in enumerate(pd) if pad_del_tramo(fila["tramo"], pad)]
                if len(term) < 2:
                    r["motivos"].append(f"tabla: el tramo toca {len(term)} pad(s) de {red} y necesita dos")
                    continue
                en_p, en_v = tramo_de_red(ps, vs, pd, zs, term)
                mis_pistas += [ps[i] for i in sorted(en_p)]
                mis_vias += [vs[i] for i in sorted(en_v)]
        r["pistas"], r["vias"] = len(mis_pistas), len(mis_vias)
        if not mias:
            r["estado"], r["motivos"] = "SIN DATOS", ["ninguna red de la PCB casa con la fila"]
            filas.append(r)
            continue
        if fila["ancho"] is not None and mis_pistas:
            r["ancho_min"] = min(p["ancho"] for p in mis_pistas)
            estrechas = sum(p["ancho"] < fila["ancho"] - EPS for p in mis_pistas)
            if estrechas:
                r["motivos"].append(f"{estrechas} pistas de menos de {fila['ancho']:g} (mín. {r['ancho_min']:g})")
        cifras = [c for c in [fila["separacion"]] + [c for _, c in fila["sep_red"]] if c is not None]
        if fila["separacion"] is not None:
            peor = min((regla(red) + (red,) for red in mias), key=lambda t: t[0])
            r["separacion_regla"] = peor[0]
            if peor[0] < fila["separacion"] - EPS:
                r["motivos"].append(f"el DRC aplicará {peor[0]:g} a {peor[2]} ({peor[1]}) y se piden {fila['separacion']:g}")
        for patrones, cifra in fila["sep_red"]:
            if cifra is None or (fila["separacion"] is not None and cifra <= fila["separacion"] + EPS):
                continue
            otras = sorted(o for o in redes if o not in mias and any(casa(p, o) for p in patrones))
            if not otras:
                r["motivos"].append(f"tabla: ninguna red de la PCB casa con «{', '.join(patrones)}»")
                continue
            peor = min((max(regla(a)[0], regla(b)[0]), a, b) for a in mias for b in otras)
            if peor[0] < cifra - EPS:
                r["motivos"].append(f"el DRC aplicará {peor[0]:g} entre {peor[1]} y {peor[2]} y se piden {cifra:g}")
        if cifras:
            medida = separacion_medida(fuera_de_pads(mis_pistas, pads) + mis_vias, todo, max(cifras), _exigida(fila))
            if medida:
                r["separacion_medida"] = round(medida[0], 4)
                if medida[0] < medida[3] - EPS:
                    r["motivos"].append(f"{medida[1]} queda a {medida[0]:.3f} de {medida[2]} y se piden {medida[3]:g}")
        taladro, corona = fila["via"] or FAB02
        malas = [v for v in mis_vias if v["taladro"] < taladro - EPS or v["corona"] < corona - EPS]
        if malas:
            r["motivos"].append(f"{len(malas)} vías de menos de {taladro:g}/{corona:g}")
        if r["motivos"]:
            r["estado"] = "FALLA"
        elif not mis_pistas and not mis_vias:
            r["estado"], r["motivos"] = "SIN DATOS", ["tramo sin pistas todavía" if fila["tramo"] else "redes sin pistas todavía"]
        filas.append(r)
    fuera = [v for v in vias if v["taladro"] < FAB02[0] - EPS or v["corona"] < FAB02[1] - EPS]
    return {"filas": filas, "pistas": len(pistas), "vias": len(vias), "vias_bajo_fab02": len(fuera),
            "fallan": sum(f["estado"] == "FALLA" for f in filas), "sin_datos": sum(f["estado"] == "SIN DATOS" for f in filas)}


def informe(r):
    lineas = [f"{len(r['filas'])} filas · fallan {r['fallan']} · sin datos {r['sin_datos']} · PCB con {r['pistas']} pistas y "
              f"{r['vias']} vías ({r['vias_bajo_fab02']} por debajo de FAB-02 0,3/0,6)"]
    for f in r["filas"]:
        datos = []
        if "ancho_min" in f:
            datos.append(f"ancho mín. {f['ancho_min']:g}")
        if "separacion_regla" in f:
            datos.append(f"regla {f['separacion_regla']:g}")
        if "separacion_medida" in f:
            datos.append(f"medida {f['separacion_medida']:g}")
        datos.append(f"{f['pistas']} de {f['pistas_red']} pistas (tramo), {f['vias']} vías" if "pistas_red" in f
                     else f"{f['pistas']} pistas, {f['vias']} vías")
        lineas.append(f"{f['estado']:<9} {f['red'][:28]:<28} {' · '.join(datos)}" + (f" — {'; '.join(f['motivos'])}" if f["motivos"] else ""))
    return lineas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pcb", help=".kicad_pcb, .kicad_pro o carpeta del proyecto")
    ap.add_argument("tabla", help="tabla de restricciones (CSV o Markdown)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--detalle", metavar="ARCHIVO", help="guarda todas las filas")
    args = ap.parse_args()
    carpeta, nombre = proyecto(args.pcb)
    pcb = carpeta / f"{nombre}.kicad_pcb"
    if not pcb.is_file():
        raise Fallo(f"no existe {pcb}")
    r = comprobar(pcb, leer_tabla(args.tabla), carpeta, nombre)
    if args.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        emitir(informe(r), detalle=args.detalle)
    return 1 if r["fallan"] or r["vias_bajo_fab02"] else 0


if __name__ == "__main__":
    principal(main)
