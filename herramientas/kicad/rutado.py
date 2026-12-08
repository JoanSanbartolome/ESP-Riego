"""Rutado por descripción, cobre de disipación, margen de GND, esquinas y pasillos, sobre una copia de la PCB.

Uso: python herramientas/kicad/rutado.py <orden> …
aplicar <copia>/v2 a.json [b.json …] -o <copia>/v2/esp-riego.kicad_pcb [--limpiar]: añade pistas, vías,
  rejillas y zonas, rellena y escribe solo -o (--limpiar quita antes el cobre rutado). JSON (mm; capa F/B):
  {"via": [0.6, 0.3], "pistas": [[red, ancho, capa, [[x, y], …]]], "vias": [[red, x, y(, diám, taladro)]],
   "rejillas": [[red, x0, y0, x1, y1, paso]], "zonas": [{"red", "capa", "puntos", "prioridad",
   "conexion": "solida"|"alivio", "grosor_min", "alivio": [hueco, radio], "nombre"}], "quitar": [[red, x0, y0,
   x1, y1]] (pistas y vías de la red con los dos extremos en la caja), "quitar_zonas": [nombre]}; quita antes de añadir.
cobre hardware/v2: cobre unido al pad mayor de cada fuente `calor` (F.Cu y B.Cu unidos por vías, anillo de
  √A/2 del patio, lo compartido a medias) frente a A × margen. Código 1 si alguna no llega.
margen hardware/v2 --redes IS1,IS2 (o --json plan.json --capa User.1): eje al borde del relleno GND de
  B.Cu menos medio ancho, cada 0,05 mm; código 1 si algún tramo baja de --minimo (0,75 mm, FAB-04).
angulos hardware/v2: esquinas de ≤ 90° entre dos tramos consecutivos de una pista (misma red y capa,
  DEC-0033); las uniones de 3 o más tramos se cuentan aparte. Código 1 si hay alguna esquina.
pasillos hardware/v2 cortes.json: carriles libres de cada corte {nombre, capa, p, demanda, ignorar} con la
  separación de cada vecino (clase y .kicad_dru) frente a su demanda; código 1 si a alguno le faltan.
"""
import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import Fallo, con_python_kicad, emitir, no_tfg, principal  # noqa: E402

CAPAS = {"f": "F.Cu", "f.cu": "F.Cu", "b": "B.Cu", "b.cu": "B.Cu"}


def _nm(v):
    return int(round(float(v) * 1_000_000))


def _pcb(ruta):
    p = Path(ruta).resolve()
    if p.is_dir():
        pcbs = sorted(p.glob("*.kicad_pcb"))
        if len(pcbs) != 1:
            raise Fallo(f"se esperaba un único .kicad_pcb en {p} y hay {len(pcbs)}")
        p = pcbs[0]
    if not p.is_file():
        raise Fallo(f"no existe {p}")
    return p


def leer_descripcion(rutas):
    """Une los JSON en un solo dict con listas."""
    total = {"via": [0.6, 0.3], "pistas": [], "vias": [], "rejillas": [], "zonas": [], "quitar": [], "quitar_zonas": []}
    for r in rutas:
        try:
            d = json.loads(Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Fallo(f"{r}: {e}")
        if "via" in d:
            total["via"] = d["via"]
        for k in ("pistas", "vias", "rejillas", "zonas", "quitar", "quitar_zonas"):
            total[k] += d.get(k, [])
    return total


def _capa(pcbnew, texto):
    nombre = CAPAS.get(str(texto).lower())
    if not nombre:
        raise Fallo(f"capa «{texto}»: F o B")
    return pcbnew.F_Cu if nombre == "F.Cu" else pcbnew.B_Cu


def aplicar(board, desc, limpiar=False):
    """Añade lo de `desc` a `board` y rellena las zonas. Devuelve un resumen (dict)."""
    import pcbnew
    if limpiar:
        for t in list(board.GetTracks()):
            board.Delete(t)
        for z in list(board.Zones()):
            if not z.GetIsRuleArea():
                board.Delete(z)
    redes = board.GetNetsByName()
    n = {"pistas": 0, "vias": 0, "zonas": 0, "quitados": 0}
    for nombre, x0, y0, x1, y1 in desc.get("quitar", []):
        caja = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        dentro = lambda p: caja[0] <= p.x / 1e6 <= caja[2] and caja[1] <= p.y / 1e6 <= caja[3]   # noqa: E731
        for t in list(board.GetTracks()):
            if t.GetNetname() == nombre and dentro(t.GetStart()) and dentro(t.GetEnd()):
                board.Delete(t)
                n["quitados"] += 1
    for nombre in desc.get("quitar_zonas", []):
        zonas = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetZoneName() == nombre]
        if not zonas:
            raise Fallo(f"no hay ninguna zona «{nombre}» que quitar")
        for z in zonas:
            board.Delete(z)
            n["quitados"] += 1

    def red(nombre):
        if not redes.has_key(nombre):
            raise Fallo(f"la red «{nombre}» no existe en la PCB")
        return redes[nombre]

    for item in desc["pistas"]:
        nombre, ancho, capa, puntos = item
        net, ly = red(nombre), _capa(pcbnew, capa)
        if len(puntos) < 2:
            raise Fallo(f"pista de {nombre} con menos de dos puntos")
        for a, b in zip(puntos, puntos[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(_nm(a[0]), _nm(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(_nm(b[0]), _nm(b[1])))
            t.SetWidth(_nm(ancho))
            t.SetLayer(ly)
            t.SetNet(net)
            board.Add(t)
            n["pistas"] += 1
    d0, t0 = desc["via"]
    vias = [list(v) for v in desc["vias"]]
    for nombre, x0, y0, x1, y1, paso in desc["rejillas"]:
        nx, ny = int(round(abs(x1 - x0) / paso)) + 1, int(round(abs(y1 - y0) / paso)) + 1
        for i in range(nx):
            for j in range(ny):
                vias.append([nombre, min(x0, x1) + i * paso, min(y0, y1) + j * paso])
    for v in vias:
        nombre, x, y = v[:3]
        diam, tal = (v[3], v[4]) if len(v) >= 5 else (d0, t0)
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(pcbnew.VECTOR2I(_nm(x), _nm(y)))
        via.SetWidth(_nm(diam))
        via.SetDrill(_nm(tal))
        via.SetNet(red(nombre))
        board.Add(via)
        n["vias"] += 1
    for z in desc["zonas"]:
        zona = pcbnew.ZONE(board)
        zona.SetLayer(_capa(pcbnew, z["capa"]))
        zona.SetNet(red(z["red"]))
        contorno = zona.Outline()
        contorno.NewOutline()
        for x, y in z["puntos"]:
            contorno.Append(_nm(x), _nm(y))
        zona.SetAssignedPriority(int(z.get("prioridad", 0)))
        zona.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if z.get("conexion", "solida") == "solida"
                              else pcbnew.ZONE_CONNECTION_THERMAL)
        zona.SetMinThickness(_nm(z.get("grosor_min", 0.25)))
        hueco, radio = z.get("alivio", [0.5, 0.5])
        zona.SetThermalReliefGap(_nm(hueco))
        zona.SetThermalReliefSpokeWidth(_nm(radio))
        zona.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        if z.get("nombre"):
            zona.SetZoneName(z["nombre"])
        board.Add(zona)
        n["zonas"] += 1
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    vacias = [f"{z.GetNetname()}@{z.GetLayerName()}" for z in board.Zones()
              if not z.GetIsRuleArea() and z.GetFilledArea() <= 0]
    n["vacias"] = vacias
    return n


def _poly_red(board, pcbnew, red, capa):
    """Cobre de una red en una capa: pads, pistas, vías y relleno de zonas (SHAPE_POLY_SET)."""
    err = pcbnew.FromMM(0.005)
    s = pcbnew.SHAPE_POLY_SET()
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == red and p.IsOnLayer(capa):
                p.TransformShapeToPolygon(s, capa, 0, err, pcbnew.ERROR_INSIDE)
    for t in board.GetTracks():
        if t.GetNetname() == red and t.IsOnLayer(capa):
            t.TransformShapeToPolygon(s, capa, 0, err, pcbnew.ERROR_INSIDE)
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == red and z.IsOnLayer(capa) and z.HasFilledPolysForLayer(capa):
            s.BooleanAdd(z.GetFilledPolysList(capa))
    s.Simplify()
    return s


def _unido(board, pcbnew, red, pad, polys):
    """Del cobre de `red` por capa (dict {"F": poly, "B": poly}), solo las islas unidas a `pad`: las capas se
    unen por las vías y los pads THT de la red (VAL-0046-01-04, DEC-0025 «unidos por vías»)."""
    capas = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}
    padre = {}

    def raiz(x):
        while padre.setdefault(x, x) != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    def donde(k, pt):
        s = polys[k]
        for i in range(s.OutlineCount()):
            if s.Contains(pt, i):
                return (k, i)
        return None

    pasantes = [t for t in board.GetTracks() if t.GetNetname() == red and t.GetClass() == "PCB_VIA"]
    pasantes += [p for fp in board.GetFootprints() for p in fp.Pads()
                 if p.GetNetname() == red and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    for o in pasantes:
        ids = [d for k, ly in capas.items() if o.IsOnLayer(ly) for d in [donde(k, o.GetPosition())] if d]
        for a, b in zip(ids, ids[1:]):
            padre[raiz(a)] = raiz(b)
    semillas = set()
    for k, ly in capas.items():
        if not pad.IsOnLayer(ly):
            continue
        forma = pcbnew.SHAPE_POLY_SET()
        pad.TransformShapeToPolygon(forma, ly, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        for i in range(polys[k].OutlineCount()):
            s = polys[k].UnitSet(i)
            s.BooleanIntersection(forma)
            if s.Area() > 0:
                semillas.add(raiz((k, i)))
    res = {}
    for k in capas:
        s = pcbnew.SHAPE_POLY_SET()
        for i in range(polys[k].OutlineCount()):
            if raiz((k, i)) in semillas:
                s.BooleanAdd(polys[k].UnitSet(i))
        res[k] = s
    return res


def medir_cobre(board, pcbnew, modelo, reglas):
    """Fuentes con área de las reglas `calor`: cobre de su red en F.Cu y B.Cu dentro de su anillo."""
    import colocacion as col
    margen = {}
    for r in reglas:
        if r["tipo"] == "margen":
            for ref, _, _ in col.expandir(r["piezas"]):
                margen[ref] = (r["mm"], r["id"])
    fuentes = []
    for r in reglas:
        if r["tipo"] != "calor" or not r["aux"]:
            continue
        for ref, _, _ in col.expandir(r["piezas"]):
            fp = board.FindFootprintByReference(ref)
            if fp is None:
                raise Fallo(f"{r['id']}: {ref} no existe en la PCB")
            pad = max(fp.Pads(), key=lambda p: p.GetSizeX() * p.GetSizeY())
            reg = pcbnew.SHAPE_POLY_SET(modelo["huellas"][ref]["cuerpo_poly"])
            reg.Inflate(pcbnew.FromMM(math.sqrt(r["aux"]) / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,
                        pcbnew.FromMM(0.05))
            reg.BooleanIntersection(modelo["contorno_poly"])
            m, id_m = margen.get(ref, (1.0, "—"))
            fuentes.append({"ref": ref, "red": pad.GetNetname(), "A": r["aux"], "regla": r["id"], "margen": m,
                            "regla_margen": id_m, "region": reg, "pad": pad,
                            "por_cara": "por cara" in (r["origen"] + " " + r["nota"]).lower()})
    cache = {}
    for f_ in fuentes:
        if f_["red"] not in cache:
            cache[f_["red"]] = {"F": _poly_red(board, pcbnew, f_["red"], pcbnew.F_Cu),
                                "B": _poly_red(board, pcbnew, f_["red"], pcbnew.B_Cu)}
        unido = _unido(board, pcbnew, f_["red"], f_.pop("pad"), cache[f_["red"]])
        for nombre in ("F", "B"):
            s = pcbnew.SHAPE_POLY_SET(unido[nombre])
            s.BooleanIntersection(f_["region"])
            f_[nombre] = s.Area() / 1e12
            f_["poly" + nombre] = s
    for i, a in enumerate(fuentes):
        for b in fuentes[i + 1:]:
            if a["red"] != b["red"]:
                continue
            for nombre in ("F", "B"):
                s = pcbnew.SHAPE_POLY_SET(a["poly" + nombre])
                s.BooleanIntersection(b["poly" + nombre])
                comun = s.Area() / 1e12
                a[nombre] -= comun / 2
                b[nombre] -= comun / 2
    for f_ in fuentes:
        f_["total"] = f_["F"] + f_["B"]
        f_["pedido"] = f_["A"] * f_["margen"]
        f_["llega"] = (min(f_["F"], f_["B"]) if f_["por_cara"] else f_["total"]) >= f_["pedido"] - 0.05
        del f_["region"], f_["polyF"], f_["polyB"]
    return fuentes


def _segmentos_borde(poly):
    """Aristas (mm) de los contornos y agujeros de un SHAPE_POLY_SET sin fracturar."""
    segs = []
    for i in range(poly.OutlineCount()):
        cadenas = [poly.Outline(i)] + [poly.Hole(i, j) for j in range(poly.HoleCount(i))]
        for ch in cadenas:
            n = ch.PointCount()
            for k in range(n):
                a, b = ch.CPoint(k), ch.CPoint((k + 1) % n)
                segs.append((a.x / 1e6, a.y / 1e6, b.x / 1e6, b.y / 1e6))
    return segs


class _Borde:
    """Distancia de un punto al borde de un polígono, con las aristas en una rejilla de celdas de 1 mm."""
    def __init__(self, segs, radio):
        self.radio, self.celdas = radio, {}
        for s in segs:
            x0, x1 = sorted((s[0], s[2]))
            y0, y1 = sorted((s[1], s[3]))
            for cx in range(math.floor(x0 - radio), math.floor(x1 + radio) + 1):
                for cy in range(math.floor(y0 - radio), math.floor(y1 + radio) + 1):
                    self.celdas.setdefault((cx, cy), []).append(s)

    def distancia(self, x, y):
        mejor = self.radio
        for ax, ay, bx, by in self.celdas.get((math.floor(x), math.floor(y)), ()):
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
            mejor = min(mejor, math.hypot(x - ax - t * dx, y - ay - t * dy))
        return mejor


def _local(nombre):
    return nombre.rstrip("/").split("/")[-1]


def medir_margen(board, pcbnew, trazos, red_gnd="GND", paso=0.05, excluir=None):
    """Margen de cada trazo (dict g, w, p en mm) sobre el relleno de `red_gnd` en B.Cu: distancia del eje al
    borde del relleno menos medio ancho (negativa si el eje queda fuera). `excluir`: [(x, y, r)] sin medir."""
    gnd = pcbnew.SHAPE_POLY_SET()
    for z in board.Zones():
        if (not z.GetIsRuleArea() and _local(z.GetNetname()) == red_gnd and z.IsOnLayer(pcbnew.B_Cu)
                and z.HasFilledPolysForLayer(pcbnew.B_Cu)):
            # El relleno viene fracturado (un contorno, sin agujeros). Se desfractura cada uno ANTES de sumarlo:
            # BooleanAdd ya devuelve agujeros, y un Unfracture() posterior los borra (islas sin borde, margen falso).
            relleno = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(pcbnew.B_Cu))
            relleno.Unfracture()
            gnd.BooleanAdd(relleno)
    if gnd.OutlineCount() == 0:
        raise Fallo(f"no hay relleno de {red_gnd} en B.Cu (¿zonas sin rellenar? --rellenar)")
    borde = _Borde(_segmentos_borde(gnd), 3.0)
    excluir = excluir or []
    res = {}
    for t in trazos:
        r = res.setdefault(t["g"], {"L": 0.0, "puntos": [], "excluido": 0.0})
        w2 = t["w"] / 2
        for (x0, y0), (x1, y1) in zip(t["p"], t["p"][1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(math.ceil(L / paso)))
            r["L"] += L
            for i in range(n + 1):
                x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
                if any(math.hypot(x - ex, y - ey) < er for ex, ey, er in excluir):
                    r["excluido"] += L / n if i else 0.0
                    continue
                d = borde.distancia(x, y)
                dentro = gnd.Contains(pcbnew.VECTOR2I(_nm(x), _nm(y)))
                r["puntos"].append(((d if dentro else -d) - w2, x, y, L / n if i else 0.0))
    return res


def _trazos_de_redes(board, pcbnew, redes, capa):
    """Pistas de las redes (nombre local) en una capa, como trazos de dos puntos; arcos en 8 tramos."""
    trazos, vias = [], []
    for t in board.GetTracks():
        red = _local(t.GetNetname())
        if red not in redes:
            continue
        if t.GetClass() == "PCB_VIA":
            vias.append((red, t.GetPosition().x / 1e6, t.GetPosition().y / 1e6))
            continue
        if not t.IsOnLayer(capa):
            continue
        a, b = t.GetStart(), t.GetEnd()
        pts = [(a.x / 1e6, a.y / 1e6), (b.x / 1e6, b.y / 1e6)]
        if t.GetClass() == "PCB_ARC":
            c, r = t.GetCenter(), t.GetRadius() / 1e6
            a0 = math.atan2(a.y - c.y, a.x - c.x)
            ang = math.radians(t.GetAngle().AsDegrees()) if hasattr(t, "GetAngle") else 0.0
            pts = [(c.x / 1e6 + r * math.cos(a0 + ang * k / 8), c.y / 1e6 + r * math.sin(a0 + ang * k / 8))
                   for k in range(9)]
        trazos.append({"g": red, "w": t.GetWidth() / 1e6, "p": pts})
    return trazos, vias


def cmd_margen(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / origen.name
        shutil.copy2(origen, copia)
        for ext in (".kicad_pro", ".kicad_dru"):
            if origen.with_suffix(ext).is_file():
                shutil.copy2(origen.with_suffix(ext), copia.with_suffix(ext))
        board = pcbnew.LoadBoard(str(copia))
        if args.rellenar:
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        excluir = []
        if args.json:
            try:
                d = json.loads(Path(args.json).read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise Fallo(f"{args.json}: {e}")
            trazos = [{"g": t.get("g", "?"), "w": float(t.get("w", args.ancho)), "p": t["p"]}
                      for t in d.get("trazos", []) if not args.capa or t.get("capa") == args.capa]
            if args.ancho_fijo:
                for t in trazos:
                    t["w"] = args.ancho
            origen_txt = f"{Path(args.json).name}" + (f", capa {args.capa}" if args.capa else "")
        else:
            redes = {_local(r) for r in args.redes.split(",") if r.strip()}
            trazos, vias = _trazos_de_redes(board, pcbnew, redes, pcbnew.F_Cu)
            excluir = [(x, y, args.excluir_vias) for _, x, y in vias] if args.excluir_vias > 0 else []
            faltan = sorted(redes - {t["g"] for t in trazos})
            origen_txt = f"pistas de F.Cu de {len(redes)} redes" + (f" (sin pistas: {', '.join(faltan)})" if faltan else "")
        if not trazos:
            raise Fallo("no hay trazos que medir (--redes o --json/--capa)")
        res = medir_margen(board, pcbnew, trazos, args.gnd, args.paso, excluir)
    minimo, tol = args.minimo, 0.005
    lineas = [f"margen sobre {args.gnd} de B.Cu (eje al borde del relleno menos medio ancho) · {origen_txt} · "
              f"mínimo {minimo:g} mm · paso {args.paso:g} mm" + (f" · sin medir a < {args.excluir_vias:g} mm de "
                                                                 "sus vías" if excluir else "")]
    detalle, malas = [], 0
    for g in sorted(res):
        r = res[g]
        if not r["puntos"]:
            lineas.append(f"{g:<12} {r['L']:6.1f} mm · todo excluido")
            continue
        m = min(r["puntos"])
        corto = sum(p[3] for p in r["puntos"] if p[0] < minimo - tol)
        malas += corto > 0
        lineas.append(f"{'OK   ' if corto == 0 else 'FALTA'} {g:<12} {r['L']:6.1f} mm · mín. {m[0]:5.2f} en "
                      f"({m[1]:.2f}; {m[2]:.2f}) · por debajo de {minimo:g}: {corto:4.2f} mm"
                      + (f" · excluido {r['excluido']:.2f} mm" if r["excluido"] else ""))
        tramo = []
        for p in r["puntos"] + [(math.inf, 0, 0, 0)]:
            if p[0] < minimo - tol:
                tramo.append(p)
                continue
            if tramo:
                detalle.append(f"{g}\t({tramo[0][1]:.2f}; {tramo[0][2]:.2f}) → ({tramo[-1][1]:.2f}; {tramo[-1][2]:.2f})"
                               f"\tmín. {min(q[0] for q in tramo):.3f}\tL {sum(q[3] for q in tramo):.2f} mm")
                tramo = []
    lineas.append(f"trazos por debajo del mínimo: {malas} de {len(res)}" + (" (tramos en --detalle)" if malas else ""))
    if args.detalle:
        lineas_det = lineas + ["", "red\tdesde → hasta\tmargen mín. (mm)\tlongitud"] + detalle
        Path(args.detalle).write_text("\n".join(lineas_det) + "\n", encoding="utf-8")
    emitir(lineas)
    return 1 if malas else 0


# Separaciones de esp-riego.kicad_dru que suben (o bajan) la de la clase de la red vecina (SPEC-0041, DEC-0034).
# El motor de reglas no está en la API de Python: si cambia el .kicad_dru, se cambia aquí (y su prueba).
_USB = {"USB_DP", "USB_DM", "USB_DP_C", "USB_DM_C"}
_SALIDAS_PADS = {f"{p}{n}" for p, ns in (("U", range(7, 12)), ("R", range(57, 62)), ("C", range(33, 38))) for n in ns}


def separacion_dru(red, clase, ref, es_pad, sep_clase):
    """Separación (mm) que pide una pista nueva de la clase Default frente a un objeto de `red` (nombre completo),
    según su clase (`sep_clase`, la mayor de las dos) y las reglas del .kicad_dru; en el orden del archivo."""
    local = _local(red)
    s = sep_clase
    if local in _USB and not (es_pad and ref in ("J2", "U6", "U5")):
        s = 0.5
    if local == "IS_HS":
        s = 0.6
    if local in ("Q1_G", "U2_SW", "U2_BOOT"):
        s = 0.6
    if clase == "Power_In":
        s = 0.6
    if (clase == "Power_In" or local in ("U2_SW", "U2_BOOT")) and es_pad and ref in ("U1", "U2"):
        s = 0.2
    if es_pad and ref in ("H1", "H2", "H3", "H4"):
        s = 0.8
    if clase == "Salidas":
        s = 0.6 if es_pad and ref in _SALIDAS_PADS else 1.0
    return s


def _obstaculos(board, pcbnew, capa, w, sep_propia, ignorar, caja, sep_clases):
    """Cobre y zonas prohibidas de `capa` cerca de `caja` (x0, y0, x1, y1 en mm), cada uno engordado con la
    separación que pide una pista de ancho `w` más su medio ancho: lista de (etiqueta, SHAPE_POLY_SET)."""
    err = pcbnew.FromMM(0.005)
    x0, y0, x1, y1 = caja

    def cerca(bb, extra):
        return not (bb.GetRight() / 1e6 < x0 - extra or bb.GetLeft() / 1e6 > x1 + extra
                    or bb.GetBottom() / 1e6 < y0 - extra or bb.GetTop() / 1e6 > y1 + extra)

    def sep_de(item, red, ref, es_pad):
        nombre = item.GetNetClassName() if red else "Default"
        nombre = next((n for n in nombre.split(",") if n in sep_clases), "Default")
        sc = max(sep_propia, sep_clases.get(nombre, sep_propia))
        return separacion_dru(red, nombre, ref, es_pad, sc)

    obs = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            red = p.GetNetname()
            if _local(red) in ignorar:
                continue
            if p.IsOnLayer(capa) and cerca(p.GetBoundingBox(), 2.5):
                s = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(s, capa, _nm(sep_de(p, red, ref, True) + w / 2), err, pcbnew.ERROR_OUTSIDE)
                obs.append((f"{ref}.{p.GetNumber()} {_local(red) or '—'}", s))
            if p.GetDrillSize().x > 0 and cerca(p.GetBoundingBox(), 2.5):
                s = pcbnew.SHAPE_POLY_SET()
                p.TransformHoleToPolygon(s, _nm(0.28 + w / 2), err, pcbnew.ERROR_OUTSIDE)
                obs.append((f"{ref}.{p.GetNumber()} taladro", s))
    for t in board.GetTracks():
        red = t.GetNetname()
        if _local(red) in ignorar or not t.IsOnLayer(capa) or not cerca(t.GetBoundingBox(), 2.5):
            continue
        s = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(s, capa, _nm(sep_de(t, red, "", False) + w / 2), err, pcbnew.ERROR_OUTSIDE)
        tipo = "vía" if t.GetClass() == "PCB_VIA" else "pista"
        obs.append((f"{tipo} {_local(red)}", s))
    for z in board.Zones():
        if not z.IsOnLayer(capa) or not cerca(z.GetBoundingBox(), 2.5):
            continue
        if z.GetIsRuleArea():
            if z.GetDoNotAllowTracks():
                s = pcbnew.SHAPE_POLY_SET(z.Outline())
                s.Inflate(_nm(w / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
                obs.append((f"área «{z.GetZoneName()}»", s))
            continue
        red = z.GetNetname()
        if _local(red) in ignorar or not z.HasFilledPolysForLayer(capa):
            continue
        s = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(capa))
        s.Unfracture()
        s.Inflate(_nm(sep_de(z, red, "", False) + w / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
        obs.append((f"zona «{z.GetZoneName() or _local(red)}»", s))
    return obs


def medir_pasillos(board, pcbnew, cortes, sep_clases, paso=0.01):
    """Carriles libres de cada corte: dict con nombre, capa, p (dos puntos), ancho w, separación s, ignorar
    (redes cuyo cobre no estorba: GND en B.Cu para medir puentes). Un carril es una posición del eje de la pista
    nueva fuera de todo obstáculo engordado; en cada tramo libre de longitud L caben floor(L / (w + s)) + 1."""
    contorno = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(contorno, False)
    res = []
    for c in cortes:
        capa = _capa(pcbnew, c.get("capa", "F"))
        w, s = float(c.get("ancho", 0.25)), float(c.get("sep", 0.2))
        (ax, ay), (bx, by) = c["p"]
        caja = (min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))
        obs = _obstaculos(board, pcbnew, capa, w, s, set(c.get("ignorar", [])), caja, sep_clases)
        borde = pcbnew.SHAPE_POLY_SET(contorno)
        borde.Inflate(-_nm(0.5 + w / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.005))
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(round(L / paso)))
        libres, tramo, quien = [], None, []
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            v = pcbnew.VECTOR2I(_nm(x), _nm(y))
            tapa = "borde" if not borde.Contains(v) else next((e for e, p in obs if p.Contains(v)), None)
            quien.append(tapa)
            d = L * i / n
            if tapa is None:
                tramo = [d, d] if tramo is None else [tramo[0], d]
            elif tramo is not None:
                libres.append(tramo)
                tramo = None
        if tramo is not None:
            libres.append(tramo)
        tramos = []
        for d0, d1 in libres:
            i0, i1 = int(round(d0 / L * n)), int(round(d1 / L * n))
            izq = quien[i0 - 1] if i0 > 0 else "extremo"
            der = quien[i1 + 1] if i1 < n else "extremo"
            tramos.append({"desde": round(d0, 3), "hasta": round(d1, 3), "carriles": int((d1 - d0 + 1e-6) // (w + s)) + 1,
                           "entre": f"{izq} | {der}"})
        dem = c.get("demanda", [])
        res.append({"nombre": c["nombre"], "capa": c.get("capa", "F"), "L": round(L, 3), "w": w, "s": s,
                    "carriles": sum(t["carriles"] for t in tramos), "tramos": tramos, "demanda": dem,
                    "saldo": sum(t["carriles"] for t in tramos) - len(dem)})
    return res


def cmd_pasillos(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    try:
        d = json.loads(Path(args.json).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Fallo(f"{args.json}: {e}")
    cortes = d.get("cortes", [])
    if args.solo:
        cortes = [c for c in cortes if c["nombre"] in args.solo.split(",")]
    if not cortes:
        raise Fallo("no hay cortes que medir («cortes» del JSON o --solo)")
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / origen.name
        shutil.copy2(origen, copia)
        if origen.with_suffix(".kicad_pro").is_file():
            shutil.copy2(origen.with_suffix(".kicad_pro"), copia.with_suffix(".kicad_pro"))
        board = pcbnew.LoadBoard(str(copia))
        try:
            pro = json.loads(origen.with_suffix(".kicad_pro").read_text(encoding="utf-8"))
            sep_clases = {c["name"]: float(c["clearance"]) for c in pro["net_settings"]["classes"]}
        except (OSError, ValueError, KeyError) as e:
            raise Fallo(f"clases de red del .kicad_pro: {e}")
        res = medir_pasillos(board, pcbnew, cortes, sep_clases, args.paso)
    faltan = [r for r in res if r["saldo"] < 0]
    lineas = [f"pasillos: carriles de pista nueva (ancho w, paso w + s) con la separación de cada vecino (clase y "
              f".kicad_dru) · {len(res)} cortes · les faltan carriles a {len(faltan)}"]
    for r in sorted(res, key=lambda r: r["saldo"] >= 0):     # primero los que no llegan
        lineas.append(f"{'OK   ' if r['saldo'] >= 0 else 'FALTA'} {r['nombre']:<10} {r['capa']} {r['L']:5.2f} mm · "
                      f"carriles {r['carriles']:2d} · demanda {len(r['demanda']):2d} · saldo {r['saldo']:+d}")
    det = list(lineas) + [""]
    for r in res:
        det.append(f"{r['nombre']} ({r['capa']}, w {r['w']:g}, s {r['s']:g}): demanda {', '.join(r['demanda']) or '—'}")
        for t in r["tramos"]:
            det.append(f"  libre {t['desde']:6.2f}–{t['hasta']:6.2f} mm · {t['carriles']} carriles · entre {t['entre']}")
    if args.json_salida:
        Path(args.json_salida).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    if args.detalle:
        Path(args.detalle).write_text("\n".join(det) + "\n", encoding="utf-8")
    emitir(lineas, pista=f"{args.detalle} (todo)" if args.detalle else "--detalle ARCHIVO")
    return 1 if faltan else 0


def _extremos(t):
    """Extremos (nm) de una pista o arco con la dirección de salida hacia el interior del tramo (unitaria)."""
    a, b = t.GetStart(), t.GetEnd()
    if t.GetClass() == "PCB_ARC":
        c, m = t.GetCenter(), t.GetMid()
        res = []
        for p in (a, b):
            rx, ry = p.x - c.x, p.y - c.y
            tx, ty = -ry, rx                      # tangente: perpendicular al radio, hacia el punto medio
            if tx * (m.x - p.x) + ty * (m.y - p.y) < 0:
                tx, ty = -tx, -ty
            n = math.hypot(tx, ty)
            res.append(((p.x, p.y), (tx / n, ty / n)) if n else None)
        return [r for r in res if r]
    dx, dy = b.x - a.x, b.y - a.y
    n = math.hypot(dx, dy)
    if n == 0:
        return []
    return [((a.x, a.y), (dx / n, dy / n)), ((b.x, b.y), (-dx / n, -dy / n))]


def medir_angulos(board, pcbnew, maximo=90.0, tol=0.5, rejilla=1000):
    """Esquinas entre tramos consecutivos (DEC-0033): nudo de una red y capa donde acaban exactamente dos tramos
    (extremos a < `rejilla` nm). Ángulo interior: 180° = recto, 135° = giro de 45°. Devuelve (esquinas, uniones):
    esquinas con ángulo ≤ maximo + tol; uniones (3 o más tramos) con algún par ≤ maximo + tol, aparte."""
    nudos = {}
    for t in board.GetTracks():
        if t.GetClass() not in ("PCB_TRACK", "PCB_ARC"):
            continue
        for (x, y), d in _extremos(t):
            clave = (t.GetNetname(), t.GetLayerName(), round(x / rejilla), round(y / rejilla))
            nudos.setdefault(clave, []).append(((x, y), d, t.GetWidth()))
    esquinas, uniones = [], []
    for (red, capa, _, _), ext in sorted(nudos.items()):
        if len(ext) < 2:
            continue
        angs = [math.degrees(math.acos(max(-1.0, min(1.0, p[1][0] * q[1][0] + p[1][1] * q[1][1]))))
                for i, p in enumerate(ext) for q in ext[i + 1:]]
        x, y = ext[0][0][0] / 1e6, ext[0][0][1] / 1e6
        fila = {"red": red.lstrip("/") or "(sin red)", "capa": capa, "x": round(x, 4), "y": round(y, 4),
                "angulo": round(min(angs), 1), "tramos": len(ext)}
        if min(angs) > maximo + tol:
            continue
        (esquinas if len(ext) == 2 else uniones).append(fila)
    return esquinas, uniones


def cmd_angulos(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / origen.name
        shutil.copy2(origen, copia)
        board = pcbnew.LoadBoard(str(copia))
        esquinas, uniones = medir_angulos(board, pcbnew, args.maximo)
    redes = sorted({e["red"] for e in esquinas})
    lineas = [f"esquinas de ≤ {args.maximo:g}° entre tramos consecutivos (misma red y capa; DEC-0033): {len(esquinas)}"
              + (f" en {len(redes)} redes" if esquinas else "")
              + f" · uniones de 3 o más tramos con un par de ≤ {args.maximo:g}° (no cuentan): {len(uniones)}"]
    for e in esquinas:
        lineas.append(f"esquina {e['red']:<18} {e['capa']:<5} ({e['x']:.3f}; {e['y']:.3f}) {e['angulo']:5.1f}°")
    for u in uniones:
        lineas.append(f"unión   {u['red']:<18} {u['capa']:<5} ({u['x']:.3f}; {u['y']:.3f}) {u['angulo']:5.1f}° "
                      f"· {u['tramos']} tramos")
    emitir(lineas, detalle=args.detalle)
    return 1 if esquinas else 0


def cmd_aplicar(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    no_tfg(origen)
    no_tfg(args.o)
    desc = leer_descripcion(args.json)
    board = pcbnew.LoadBoard(str(origen))
    n = aplicar(board, desc, args.limpiar)
    destino = Path(args.o).resolve()
    if destino.is_dir():
        destino = destino / origen.name
    pcbnew.SaveBoard(str(destino), board)
    lineas = [f"{destino.name}: {n['pistas']} tramos de pista, {n['vias']} vías y {n['zonas']} zonas añadidas"
              + (" (antes, rutado quitado)" if args.limpiar else "")
              + (f", {n['quitados']} quitados" if n["quitados"] else "") + "; zonas rellenadas"]
    if n["vacias"]:
        lineas.append(f"zonas sin relleno ({len(n['vacias'])}): " + ", ".join(n["vacias"][:12]))
    emitir(lineas)
    return 1 if n["vacias"] else 0


def cmd_cobre(args):
    con_python_kicad(__file__)
    import colocacion as col
    from _comun import raiz_repo
    ruta = Path(args.reglas) if args.reglas else (raiz_repo() or Path.cwd()) / "docs" / "diseno" / "colocacion-reglas.csv"
    if not ruta.is_file():
        raise Fallo(f"no existe la tabla de reglas {ruta} (--reglas)")
    reglas, _ = col.leer_reglas(ruta)
    res = {}

    def extra(board, pcbnew, modelo):
        res["f"] = medir_cobre(board, pcbnew, modelo, reglas)

    col.cargar(_pcb(args.proyecto), extra=extra)
    malas = [f_ for f_ in res["f"] if not f_["llega"]]
    lineas = [f"cobre de disipación unido al pad (mm², anillo de √A/2 del patio, lo compartido a medias) · {len(res['f'])} fuentes · "
              f"no llegan {len(malas)}"]
    for f_ in res["f"]:
        estado = "OK   " if f_["llega"] else "FALTA"
        pide = f"{f_['pedido']:.0f} por cara" if f_["por_cara"] else f"{f_['pedido']:.0f}"
        lineas.append(f"{estado} {f_['ref']:<4} {f_['red']:<22} F {f_['F']:4.0f} · B {f_['B']:4.0f} · total "
                      f"{f_['total']:4.0f} / {pide} ({f_['A']:g} × {f_['margen']:g}; {f_['regla']}, "
                      f"{f_['regla_margen']})")
    emitir(lineas, detalle=args.detalle)
    return 1 if malas else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("aplicar", help="añade pistas, vías y zonas de JSON y rellena")
    a.add_argument("proyecto")
    a.add_argument("json", nargs="+")
    a.add_argument("-o", required=True, help=".kicad_pcb de salida (o carpeta)")
    a.add_argument("--limpiar", action="store_true", help="quita antes todo el rutado y las zonas de cobre")
    c = sub.add_parser("cobre", help="cobre de disipación de cada fuente de calor")
    c.add_argument("proyecto")
    c.add_argument("--reglas")
    c.add_argument("--detalle")
    m = sub.add_parser("margen", help="margen de GND de B.Cu bajo pistas de F.Cu")
    m.add_argument("proyecto")
    g = m.add_mutually_exclusive_group(required=True)
    g.add_argument("--redes", help="redes separadas por comas (nombre local): sus pistas de F.Cu")
    g.add_argument("--json", help="JSON con «trazos» [{g, capa, w, p: [[x, y], …]}] (plan de rutado)")
    m.add_argument("--capa", help="con --json, solo los trazos de esa capa (p. ej. User.1)")
    m.add_argument("--ancho", type=float, default=0.25, help="ancho si el trazo no lo trae (mm; 0,25)")
    m.add_argument("--ancho-fijo", action="store_true", help="con --json, usa --ancho para todos los trazos")
    m.add_argument("--minimo", type=float, default=0.75, help="margen pedido (mm; 0,75, FAB-04)")
    m.add_argument("--paso", type=float, default=0.05, help="paso de muestreo (mm; 0,05)")
    m.add_argument("--gnd", default="GND", help="red del plano de referencia en B.Cu (GND)")
    m.add_argument("--excluir-vias", type=float, default=0.0,
                   help="con --redes, no mide a menos de R mm de las vías de la red (puentes)")
    m.add_argument("--rellenar", action="store_true", help="rellena las zonas antes de medir")
    m.add_argument("--detalle", help="archivo con los tramos por debajo del mínimo")
    n = sub.add_parser("angulos", help="esquinas de ≤ 90° entre tramos (DEC-0033)")
    n.add_argument("proyecto")
    n.add_argument("--maximo", type=float, default=90.0, help="ángulo interior que cuenta como esquina (°; 90)")
    n.add_argument("--detalle", help="archivo con todas las esquinas y uniones")
    q = sub.add_parser("pasillos", help="carriles libres de cada corte frente a su demanda")
    q.add_argument("proyecto")
    q.add_argument("json", help="JSON con «cortes»: [{nombre, capa F/B, p: [[x0, y0], [x1, y1]], demanda: [redes], "
                                "ancho, sep, ignorar: [redes]}]")
    q.add_argument("--solo", help="cortes separados por comas")
    q.add_argument("--paso", type=float, default=0.01, help="paso de muestreo del corte (mm; 0,01)")
    q.add_argument("--json-salida", help="resultado en JSON (tramos libres y qué los limita)")
    q.add_argument("--detalle", help="archivo con los tramos libres de cada corte y sus vecinos")
    args = ap.parse_args()
    return {"aplicar": cmd_aplicar, "cobre": cmd_cobre, "margen": cmd_margen,
            "angulos": cmd_angulos, "pasillos": cmd_pasillos}[args.orden](args)


if __name__ == "__main__":
    principal(main)
