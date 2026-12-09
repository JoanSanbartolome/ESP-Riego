"""Rutado por descripción, forma, cobre de disipación, margen de GND, esquinas y pasillos, sobre una copia de la PCB.

Uso: python herramientas/kicad/rutado.py <orden> … · cada orden con --help · formatos y ejemplos en el README.
Forma (guía de rutado §1, DEC-0037): `generar` escribe el JSON de `aplicar` y `estilo` lo comprueba (F1–F7, F10).
Capas: F, B, In1 e In2 (`capas4`: 4 capas JLC04161H-7628, GND en In1 e In2); `factible`: cota con Freerouting.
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

CAPAS = {"f": "F.Cu", "f.cu": "F.Cu", "b": "B.Cu", "b.cu": "B.Cu", "in1": "In1.Cu", "in1.cu": "In1.Cu",
         "in2": "In2.Cu", "in2.cu": "In2.Cu"}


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
        raise Fallo(f"capa «{texto}»: F, B, In1 o In2")
    return {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu}[nombre]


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
        if redes.has_key(nombre):
            return redes[nombre]
        # nombre local (el del generador): vale si es único
        cand = [str(k) for k in redes.keys() if _local(str(k)) == nombre]
        if len(cand) != 1:
            raise Fallo(f"la red «{nombre}» no existe en la PCB" if not cand else
                        f"la red «{nombre}» es ambigua: {', '.join(cand)}")
        return redes[cand[0]]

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


def medir_margen(board, pcbnew, trazos, red_gnd="GND", paso=0.05, excluir=None, plano=None):
    """Margen de cada trazo (dict g, w, p en mm) sobre el relleno de `red_gnd` en la capa `plano` (B.Cu): distancia
    del eje al borde del relleno menos medio ancho (negativa si el eje queda fuera). `excluir`: [(x, y, r)] sin medir."""
    plano = pcbnew.B_Cu if plano is None else plano
    gnd = pcbnew.SHAPE_POLY_SET()
    for z in board.Zones():
        if (not z.GetIsRuleArea() and _local(z.GetNetname()) == red_gnd and z.IsOnLayer(plano)
                and z.HasFilledPolysForLayer(plano)):
            # El relleno viene fracturado (un contorno, sin agujeros). Se desfractura cada uno ANTES de sumarlo:
            # BooleanAdd ya devuelve agujeros, y un Unfracture() posterior los borra (islas sin borde, margen falso).
            relleno = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(plano))
            relleno.Unfracture()
            gnd.BooleanAdd(relleno)
    if gnd.OutlineCount() == 0:
        raise Fallo(f"no hay relleno de {red_gnd} en {board.GetLayerName(plano)} (¿zonas sin rellenar? --rellenar)")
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
            capa_p = _capa(pcbnew, args.pistas)
            trazos, vias = _trazos_de_redes(board, pcbnew, redes, capa_p)
            excluir = [(x, y, args.excluir_vias) for _, x, y in vias] if args.excluir_vias > 0 else []
            faltan = sorted(redes - {t["g"] for t in trazos})
            origen_txt = (f"pistas de {board.GetLayerName(capa_p)} de {len(redes)} redes"
                          + (f" (sin pistas: {', '.join(faltan)})" if faltan else ""))
        if not trazos:
            raise Fallo("no hay trazos que medir (--redes o --json/--capa)")
        if args.plano is None:      # 4 capas: F sobre L2 (In1) y L3 (In2) sobre B.Cu; 2 capas: B.Cu
            args.plano = "B" if board.GetCopperLayerCount() < 4 or args.pistas.lower().startswith("in2") else "In1"
        res = medir_margen(board, pcbnew, trazos, args.gnd, args.paso, excluir, _capa(pcbnew, args.plano))
    minimo, tol = args.minimo, 0.005
    lineas = [f"margen sobre {args.gnd} de {CAPAS.get(args.plano.lower(), args.plano)} (eje al borde del relleno menos medio ancho) · {origen_txt} · "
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


def separacion_dru(red, clase, ref, es_pad, sep_clase, nuevo="pista", es_pista=False):
    """Separación (mm) que pide un objeto nuevo de la clase Default (`nuevo`: "pista", "via", o "via_power_in" para
    una vía de Power_In) frente a un objeto de `red` (nombre completo), según su clase (`sep_clase`, la mayor de las
    dos) y las reglas del .kicad_dru, en el orden del archivo (manda la última que se cumple). `es_pista`: el objeto
    vecino es una pista (las reglas de vías frente a analógicas solo miran pistas)."""
    local = _local(red)
    s = sep_clase
    if local in _USB and not (es_pad and ref in ("J2", "U6", "U5")):
        s = 0.5
    if local == "IS_HS":
        s = 0.6
    if local in ("Q1_G", "U2_SW", "U2_BOOT"):
        s = 0.6
    if clase == "Power_In" or nuevo == "via_power_in":
        s = 0.6
    if (clase == "Power_In" or local in ("U2_SW", "U2_BOOT")) and es_pad and ref in ("U1", "U2"):
        s = 0.2
    if es_pad and ref in ("H1", "H2", "H3", "H4"):
        s = 0.8
    if nuevo.startswith("via") and clase == "Analogica" and es_pista:      # «Vías a 0,95 mm de las analógicas»
        s = 0.95
    if clase == "Salidas":
        s = 0.6 if es_pad and ref in _SALIDAS_PADS else 1.0
    if nuevo == "via_power_in" and clase == "Analogica" and es_pista:      # «Vías de Power_In a 1,35 mm …»
        s = 1.35
    return s


# Rellenos de GND de capas4 (prioridad 0): ceden a toda pista nueva, así que no cuentan como obstáculo en pasillos.
RELLENOS_CAPAS4 = ("L2 GND", "L3 GND")


# Anchos mínimos en L3 (In2.Cu) del .kicad_dru: una red de la demanda de un corte de In2 ocupa tantos carriles como
# pida su ancho (rutado-diagnostico.md §8.1; VBUS 1,3 por VAL-0048-01-06).
ANCHO_L3 = {"VBUS": 1.3, "+5V": 0.6, "+5V_EXP": 0.6}


def carriles_de(red, capa, w, s):
    """Carriles de ancho w y paso w + s que ocupa una red de la demanda de un corte en `capa`."""
    wr = ANCHO_L3.get(_local(red), w) if CAPAS.get(str(capa).lower()) == "In2.Cu" else w
    return max(1, math.ceil((wr + s) / (w + s) - 1e-9))


def _obstaculos(board, pcbnew, capa, w, sep_propia, ignorar, caja, sep_clases, nuevo="pista"):
    """Cobre y zonas prohibidas de `capa` cerca de `caja` (x0, y0, x1, y1 en mm), cada uno engordado con la
    separación que pide una pista de ancho `w` más su medio ancho: lista de (etiqueta, SHAPE_POLY_SET)."""
    err = pcbnew.FromMM(0.005)
    x0, y0, x1, y1 = caja

    def cerca(bb, extra):
        return not (bb.GetRight() / 1e6 < x0 - extra or bb.GetLeft() / 1e6 > x1 + extra
                    or bb.GetBottom() / 1e6 < y0 - extra or bb.GetTop() / 1e6 > y1 + extra)

    def sep_de(item, red, ref, es_pad, es_pista=False):
        nombre = item.GetNetClassName() if red else "Default"
        nombre = next((n for n in nombre.split(",") if n in sep_clases), "Default")
        sc = max(sep_propia, sep_clases.get(nombre, sep_propia))
        return separacion_dru(red, nombre, ref, es_pad, sc, nuevo, es_pista)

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
        tipo = "vía" if t.GetClass() == "PCB_VIA" else "pista"
        t.TransformShapeToPolygon(s, capa, _nm(sep_de(t, red, "", False, tipo == "pista") + w / 2), err,
                                  pcbnew.ERROR_OUTSIDE)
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
        if _local(red) in ignorar or not z.HasFilledPolysForLayer(capa) or z.GetZoneName() in RELLENOS_CAPAS4:
            continue
        s = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(capa))
        s.Unfracture()
        s.Inflate(_nm(sep_de(z, red, "", False) + w / 2), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
        obs.append((f"zona «{z.GetZoneName() or _local(red)}»", s))
    return obs


def medir_pasillos(board, pcbnew, cortes, sep_clases, paso=0.01):
    """Carriles libres de cada corte: dict con nombre, capa, p (dos puntos), ancho w, separación s, ignorar
    (redes cuyo cobre no estorba: GND en B.Cu para medir puentes) y nuevo ("pista", "via" o "via_power_in": qué se
    quiere poner, para las reglas de vías frente a analógicas). Un carril es una posición del eje del objeto nuevo
    fuera de todo obstáculo engordado; en cada tramo libre de longitud L caben floor(L / (w + s)) + 1. En In2.Cu,
    las redes de la demanda con ancho mínimo en L3 (ANCHO_L3) piden más de un carril."""
    contorno = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(contorno, False)
    res = []
    for c in cortes:
        capa = _capa(pcbnew, c.get("capa", "F"))
        w, s = float(c.get("ancho", 0.25)), float(c.get("sep", 0.2))
        (ax, ay), (bx, by) = c["p"]
        caja = (min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))
        obs = _obstaculos(board, pcbnew, capa, w, s, set(c.get("ignorar", [])), caja, sep_clases,
                          c.get("nuevo", "pista"))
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
        pedidos = sum(carriles_de(r, c.get("capa", "F"), w, s) for r in dem)
        res.append({"nombre": c["nombre"], "capa": c.get("capa", "F"), "L": round(L, 3), "w": w, "s": s,
                    "carriles": sum(t["carriles"] for t in tramos), "tramos": tramos, "demanda": dem,
                    "pedidos": pedidos, "saldo": sum(t["carriles"] for t in tramos) - pedidos})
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
                      f"carriles {r['carriles']:2d} · demanda {r['pedidos']:2d} · saldo {r['saldo']:+d}")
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


#  ---- Forma del rutado (guía §1, DEC-0037): estilo, generador, longitudes y paso a 4 capas (SPEC-0048) ----

REGLAS_ESTILO = ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F10")
PARES_USB = (("USB_DP_C", "USB_DM_C"), ("USB_DP", "USB_DM"))


def paso_diagonal(paso, rejilla=0.025):
    """Paso de un par en diagonal con los vértices en la rejilla (guía §1, F8): p·√2 redondeado arriba a la rejilla
    y dividido por √2 (0,5 → 0,5127)."""
    return math.ceil(paso * math.sqrt(2) / rejilla - 1e-9) * rejilla / math.sqrt(2)


def medir_par(board, pcbnew, pares, paso=0.5, rejilla=0.025, tol=0.003, solape=0.05):
    """F8: en cada par (redes por nombre local) y capa, los tramos rectos paralelos de las dos redes que se solapan
    (> `solape` mm) y van a menos de 2·paso de eje a eje tienen que ir al paso (0,500 en recto; paso_diagonal en
    diagonal) ± tol. Devuelve fallos como medir_estilo."""
    fallos = []
    pdiag = paso_diagonal(paso, rejilla)
    for ra, rb in pares:
        tramos = {ra: {}, rb: {}}
        for t in board.GetTracks():
            red = _local(t.GetNetname())
            if red in tramos and t.GetClass() == "PCB_TRACK":
                a, b = t.GetStart(), t.GetEnd()
                if (a.x, a.y) != (b.x, b.y):
                    tramos[red].setdefault(t.GetLayerName(), []).append(((a.x, a.y), (b.x, b.y)))
        for capa, sa_l in tramos[ra].items():
            for a0, a1 in sa_l:
                u = _unit(a0, a1)
                La = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
                for b0, b1 in tramos[rb].get(capa, []):
                    v = _unit(b0, b1)
                    if abs(u[0] * v[1] - u[1] * v[0]) > math.sin(math.radians(0.5)):
                        continue
                    t0 = (b0[0] - a0[0]) * u[0] + (b0[1] - a0[1]) * u[1]
                    t1 = (b1[0] - a0[0]) * u[0] + (b1[1] - a0[1]) * u[1]
                    lo, hi = max(0.0, min(t0, t1)), min(La, max(t0, t1))
                    if hi - lo <= solape * 1e6:
                        continue
                    d = abs((b0[0] - a0[0]) * u[1] - (b0[1] - a0[1]) * u[0]) / 1e6
                    diag = abs(abs(u[0]) - abs(u[1])) < 0.01
                    pide = pdiag if diag else paso
                    if d < 2 * paso - tol and abs(d - pide) > tol:
                        m = (lo + hi) / 2
                        p = (a0[0] + u[0] * m, a0[1] + u[1] * m)
                        fallos.append({"regla": "F8", "red": ra, "capa": capa, "x": round(p[0] / 1e6, 4),
                                       "y": round(p[1] / 1e6, 4), "detalle": f"paso del par {ra}/{rb} de {d:.4f} mm "
                                       f"(pide {pide:.4f}) en {(hi - lo) / 1e6:.3f} mm",
                                       "segs": [list(_clave_seg(a0, a1)), list(_clave_seg(b0, b1))]})
    return fallos


def leer_excepciones(ruta):
    """Excepciones de forma (`estilo --excepciones`): {"excepciones": [{red, regla, caja: [x0, y0, x1, y1], dec,
    motivo}]}; un fallo de esa red (nombre local) y regla con su punto dentro de la caja no cuenta."""
    try:
        d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Fallo(f"{ruta}: {e}")
    exc = d.get("excepciones")
    if not isinstance(exc, list) or any(not {"red", "regla", "caja", "dec"} <= set(x) for x in exc):
        raise Fallo(f"{ruta}: «excepciones» con red, regla, caja [x0, y0, x1, y1] y dec en cada una")
    return exc


def exenta(f_, excepciones):
    for x in excepciones:
        x0, y0, x1, y1 = x["caja"]
        if (_local(x["red"]) == f_["red"] and x["regla"] == f_["regla"] and min(x0, x1) <= f_["x"] <= max(x0, x1)
                and min(y0, y1) <= f_["y"] <= max(y0, y1)):
            return x
    return None


def _copia_board(pcbnew, origen, tmp):
    """Carga una copia temporal de la PCB (con su .kicad_pro y .kicad_dru)."""
    copia = Path(tmp) / origen.name
    shutil.copy2(origen, copia)
    for ext in (".kicad_pro", ".kicad_dru"):
        if origen.with_suffix(ext).is_file():
            shutil.copy2(origen.with_suffix(ext), copia.with_suffix(ext))
    return pcbnew.LoadBoard(str(copia))


class _Pad:
    """Pad con su centro, ejes de salida y forma por capa (polígono en caché)."""
    def __init__(self, pcbnew, p, ref):
        self.obj, self.ref, self.num = p, ref, p.GetNumber()
        c = p.GetPosition()
        self.c = (c.x, c.y)
        self.red = p.GetNetname()
        self.ang = p.GetOrientation().AsDegrees() % 360
        t = p.GetSize(pcbnew.F_Cu)
        self.sx, self.sy = t.x, t.y
        self.redondo = p.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CIRCLE or (
            self.sx == self.sy and p.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_OVAL)
        self._poly, self._pcb = {}, pcbnew

    def nombre(self):
        return f"{self.ref}.{self.num}"

    def poly(self, capa):
        if capa not in self._poly:
            s = self._pcb.SHAPE_POLY_SET()
            self.obj.TransformShapeToPolygon(s, capa, 0, self._pcb.FromMM(0.002), self._pcb.ERROR_INSIDE)
            self._poly[capa] = s
        return self._poly[capa]

    def contiene(self, capa, pt):
        return self.poly(capa).Contains(self._pcb.VECTOR2I(int(pt[0]), int(pt[1])))

    def ejes(self):
        """Direcciones de salida por el eje (vectores unitarios): 4, u 8 si es redondo."""
        n = 8 if self.redondo else 4
        base = 0 if self.redondo else self.ang
        return [(math.cos(math.radians(base + k * 360 / n)), -math.sin(math.radians(base + k * 360 / n)))
                for k in range(n)]

    def extension(self, d):
        """Medio largo del pad en la dirección d (unitaria, sobre un eje)."""
        if self.redondo:
            return self.sx / 2
        a = math.radians(self.ang)
        lx = d[0] * math.cos(a) - d[1] * math.sin(a)       # d en los ejes del pad (y hacia abajo)
        return self.sx / 2 if abs(lx) > 0.5 else self.sy / 2


def _pads(pcbnew, board):
    res = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            res.setdefault(p.GetNetname(), []).append(_Pad(pcbnew, p, fp.GetReference()))
    return res


def _clave(p):
    return (int(round(p[0] / 1000)), int(round(p[1] / 1000)))


def _clave_seg(a, b):
    return tuple(sorted((_clave(a), _clave(b))))


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return (dx / n, dy / n) if n else None


def _ang(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))))


def _segs_origen(rutas):
    """Claves de los tramos de pista de unos JSON de `aplicar` (para separar lo rutado en una spec)."""
    claves = set()
    for r in rutas:
        try:
            d = json.loads(Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Fallo(f"{r}: {e}")
        for _, _, _, pts in d.get("pistas", []):
            for a, b in zip(pts, pts[1:]):
                claves.add(_clave_seg((_nm(a[0]), _nm(a[1])), (_nm(b[0]), _nm(b[1]))))
    return claves


def medir_estilo(board, pcbnew, redes=None, capas=None, rejilla=0.025, minimo=0.5, factor=1.5, sep_via=0.2,
                 escalon=1.0, tol_ang=0.05, pares=PARES_USB, paso_par=0.5):
    """Fallos de forma (guía §1: F1–F8 y F10) por red y capa. Devuelve [dict regla, red, capa, x, y, detalle,
    segs]. `redes`: nombres locales (None, todas); `capas`: nombres de capa (None, todas); `pares`: pares de redes
    (nombre local) cuyo paso mide F8."""
    g, tol = _nm(rejilla), 1000
    pads = _pads(pcbnew, board)
    fallos = []

    def fallo(regla, red, capa, p, detalle, segs=()):
        fallos.append({"regla": regla, "red": _local(red) or "(sin red)", "capa": capa, "x": round(p[0] / 1e6, 4),
                       "y": round(p[1] / 1e6, 4), "detalle": detalle, "segs": [list(s) for s in segs]})

    quiere = lambda red: redes is None or _local(red) in redes          # noqa: E731
    grupos, vias = {}, []
    for t in board.GetTracks():
        red = t.GetNetname()
        if not quiere(red):
            continue
        if t.GetClass() == "PCB_VIA":
            vias.append(t)
            continue
        if capas and t.GetLayerName() not in capas:
            continue
        a, b = t.GetStart(), t.GetEnd()
        grupos.setdefault((red, t.GetLayerName(), t.GetLayer()), []).append(
            {"a": (a.x, a.y), "b": (b.x, b.y), "w": t.GetWidth(), "arco": t.GetClass() == "PCB_ARC", "obj": t})
    vias_red = {}
    for v in vias:
        vias_red.setdefault(v.GetNetname(), []).append(v)

    for (red, nombre, capa), segs in sorted(grupos.items(), key=lambda k: (k[0][0], k[0][1])):
        prs = [p for p in pads.get(red, []) if p.obj.IsOnLayer(capa)]
        vrs = [(v.GetPosition().x, v.GetPosition().y, v.GetWidth(pcbnew.F_Cu) / 2) for v in vias_red.get(red, [])
               if v.IsOnLayer(capa)]
        res_x = {p.c[0] % g for p in prs} | {0}
        res_y = {p.c[1] % g for p in prs} | {0}

        def centro(pt):
            return next((p for p in prs if abs(p.c[0] - pt[0]) <= tol and abs(p.c[1] - pt[1]) <= tol), None)

        def en_pad(pt):
            return next((p for p in prs if p.contiene(capa, pt)), None)

        def en_via(pt):
            return next((v for v in vrs if math.hypot(v[0] - pt[0], v[1] - pt[1]) <= v[2] + tol), None)

        # F1, y nudos (con las T a mitad de tramo)
        nudos = {}
        for i, s in enumerate(segs):
            dx, dy = s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]
            L = math.hypot(dx, dy)
            if L == 0:
                continue
            s["d"] = (dx / L, dy / L)
            s["L"] = L
            if s["arco"]:
                fallo("F1", red, nombre, s["a"], "arco (solo tramos rectos)", [_clave_seg(s["a"], s["b"])])
            else:
                t_ang = max(2.0, L * math.sin(math.radians(tol_ang)))
                if not (min(abs(dx), abs(dy)) <= t_ang or abs(abs(dx) - abs(dy)) <= t_ang):
                    ang = math.degrees(math.atan2(-dy, dx)) % 180
                    fallo("F1", red, nombre, s["a"], f"tramo a {ang:.2f}° hasta ({s['b'][0] / 1e6:.4f}; "
                          f"{s['b'][1] / 1e6:.4f})", [_clave_seg(s["a"], s["b"])])
            nudos.setdefault(_clave(s["a"]), {"p": s["a"], "ext": []})["ext"].append((s["d"], i, True))
            nudos.setdefault(_clave(s["b"]), {"p": s["b"], "ext": []})["ext"].append(((-s["d"][0], -s["d"][1]), i, True))
        validos = [s for s in segs if "d" in s]
        for k, n in nudos.items():
            p = n["p"]
            for i, s in enumerate(segs):
                if "d" not in s or _clave(s["a"]) == k or _clave(s["b"]) == k:
                    continue
                t = ((p[0] - s["a"][0]) * s["d"][0] + (p[1] - s["a"][1]) * s["d"][1])
                if tol < t < s["L"] - tol and abs((p[0] - s["a"][0]) * s["d"][1] - (p[1] - s["a"][1]) * s["d"][0]) <= tol:
                    n["ext"] += [(s["d"], i, False), ((-s["d"][0], -s["d"][1]), i, False)]
        # clasificación de los nudos
        for n in nudos.values():
            p, ext = n["p"], n["ext"]
            n["pad"], n["via"] = en_pad(p), en_via(p)
            n["tipo"] = "ancla" if (n["pad"] or n["via"]) else ("extremo" if len(ext) == 1 else
                                                                ("codo" if len(ext) == 2 else "union"))
            if n["tipo"] == "codo":
                n["interior"] = _ang(ext[0][0], ext[1][0])
        for n in nudos.values():
            p, ext = n["p"], n["ext"]
            segs_n = [_clave_seg(segs[i]["a"], segs[i]["b"]) for _, i, _ in ext]
            if n["tipo"] == "codo" and n["interior"] < 135 - 0.5:
                fallo("F2", red, nombre, p, f"giro de {180 - n['interior']:.0f}° (solo 45°)", segs_n)
            elif n["tipo"] == "union":
                angs = [_ang(a[0], b[0]) for j, a in enumerate(ext) for b in ext[j + 1:]]
                if min(angs) < 45 - 0.5:
                    fallo("F10", red, nombre, p, f"unión de {len(ext)} tramos en ángulo agudo ({min(angs):.0f}°)", segs_n)
            elif n["pad"] is not None:
                pd = n["pad"]
                reales = [(d, i) for d, i, real in ext if real]
                if abs(pd.c[0] - p[0]) > tol or abs(pd.c[1] - p[1]) > tol:
                    # un vértice dentro del pad que no es su centro: acaba, gira o se une dentro del pad
                    fallo("F5", red, nombre, p, f"vértice dentro de {pd.nombre()} a "
                          f"{math.hypot(pd.c[0] - p[0], pd.c[1] - p[1]) / 1e3:.1f} µm de su centro", segs_n)
                    continue
                ejes = pd.ejes()
                for d, i in reales:
                    if min(_ang(d, e) for e in ejes) > 0.5:
                        fallo("F5", red, nombre, p, f"sale de {pd.nombre()} fuera de su eje", segs_n)
                if len(reales) > 1:
                    angs = [_ang(a[0], b[0]) for j2, a in enumerate(reales) for b in reales[j2 + 1:]]
                    if min(angs) < 90 - 0.5:
                        fallo("F5", red, nombre, p, f"cuña de {min(angs):.0f}° en {pd.nombre()}", segs_n)
        # F5: tramos cuyo eje pasa por un pad de la red sin acabar en su centro (salvo por su centro y su eje)
        for s in validos:
            bb = s["obj"].GetBoundingBox()
            for pd in prs:
                if not bb.Intersects(pd.obj.GetBoundingBox()):
                    continue
                if pd.contiene(capa, s["a"]) or pd.contiene(capa, s["b"]):
                    continue
                n = max(2, int(s["L"] / 20000))
                if not any(pd.contiene(capa, (s["a"][0] + s["d"][0] * s["L"] * k / n, s["a"][1] + s["d"][1] * s["L"] * k / n))
                           for k in range(1, n)):
                    continue
                t = (pd.c[0] - s["a"][0]) * s["d"][0] + (pd.c[1] - s["a"][1]) * s["d"][1]
                fuera = abs((pd.c[0] - s["a"][0]) * s["d"][1] - (pd.c[1] - s["a"][1]) * s["d"][0])
                if fuera <= tol and 0 < t < s["L"] and min(_ang(s["d"], e) for e in pd.ejes()) <= 0.5:
                    continue                    # pasa por el centro y por el eje
                fallo("F5", red, nombre, pd.c, f"pasa por {pd.nombre()} sin ir a su centro", [_clave_seg(s["a"], s["b"])])
        # F3 y F4: cadenas por codos, partidas en tramos rectos
        vistos = set()
        for k0, n0 in nudos.items():
            if n0["tipo"] == "codo":
                continue
            for _, i0, real in n0["ext"]:
                if not real or i0 in vistos:
                    continue
                cadena, k, i = [k0], k0, i0
                while True:
                    vistos.add(i)
                    s = segs[i]
                    k = _clave(s["b"]) if _clave(s["a"]) == k else _clave(s["a"])
                    cadena.append(k)
                    n = nudos[k]
                    if n["tipo"] != "codo":
                        break
                    sig = [i2 for _, i2, _ in n["ext"] if i2 != i]
                    if not sig or sig[0] in vistos:
                        break
                    i = sig[0]
                pts = [nudos[c]["p"] for c in cadena]
                tr = []           # [p0, p1, d, L, w]
                for a, b in zip(pts, pts[1:]):
                    u = _unit(a, b)
                    if u is None:
                        continue
                    if tr and _ang(tr[-1][2], u) < 0.5:
                        tr[-1][1] = b
                        tr[-1][3] += math.hypot(b[0] - a[0], b[1] - a[1])
                    else:
                        tr.append([a, b, u, math.hypot(b[0] - a[0], b[1] - a[1])])
                w = max(segs[i2]["w"] for i2 in [i0])
                lmin = max(factor * w, _nm(minimo))
                for j, (a, b, u, L) in enumerate(tr):
                    if 0 < j < len(tr) - 1 and L < lmin - tol:
                        fallo("F3", red, nombre, a, f"tramo de {L / 1e6:.3f} mm entre dos giros (mín. {lmin / 1e6:.3f})",
                              [_clave_seg(a, b)])
                for j in range(len(tr) - 2):
                    for m in range(j + 2, len(tr)):
                        if _ang(tr[j][2], tr[m][2]) < 0.5:
                            medio = tr[j + 1:m]
                            if any(_ang(tr[j][2], x[2]) > 90.5 for x in medio):
                                break
                            pa, pb, u = tr[j][1], tr[m][0], tr[j][2]
                            lat = abs((pb[0] - pa[0]) * u[1] - (pb[1] - pa[1]) * u[0])
                            claves = [_clave_seg(x[0], x[1]) for x in medio]
                            if len(medio) == 1 and abs(_ang(u, medio[0][2]) - 45) < 0.5 and medio[0][3] < lmin - tol:
                                fallo("F4", red, nombre, pa, f"cambio de carril de {lat / 1e6:.3f} mm con un tramo a 45° "
                                      f"de {medio[0][3] / 1e6:.3f} mm (diente)", claves)
                            elif (len(medio) > 1 or abs(_ang(u, medio[0][2]) - 90) < 0.5) and lat <= _nm(escalon):
                                fallo("F4", red, nombre, pa, f"cambio de carril de {lat / 1e6:.3f} mm en {len(medio)} "
                                      "tramos (escalón: un solo tramo a 45°)", claves)
                            break
                        if _ang(tr[j][2], tr[m][2]) > 90.5:
                            break
        # F7: vértices en la rejilla (o en la de un centro de pad de la red), salvo centros de pad y de vía
        for n in nudos.values():
            p = n["p"]
            if centro(p) or en_via(p):
                continue
            ok = lambda v, res: any(min((v - r) % g, (r - v) % g) <= 2 for r in res)   # noqa: E731
            if not (ok(p[0], res_x) and ok(p[1], res_y)):
                fallo("F7", red, nombre, p, f"vértice fuera de la rejilla de {rejilla:g} mm",
                      [_clave_seg(segs[i]["a"], segs[i]["b"]) for _, i, _ in n["ext"]])
    # F6: vías fuera de los pads (≥ sep_via de borde a borde) y unidas con una pista o a un relleno de su red
    todos = [p for lista in pads.values() for p in lista]
    capas_cu = [c for c in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu) if board.IsLayerEnabled(c)]
    extremos = {}
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            for q in (t.GetStart(), t.GetEnd()):
                extremos.setdefault(t.GetNetname(), []).append((q.x, q.y))
    for v in vias:
        c = v.GetPosition()
        r = v.GetWidth(pcbnew.F_Cu) / 2
        red = v.GetNetname()
        for pd in todos:
            if abs(pd.c[0] - c.x) > max(pd.sx, pd.sy) + 2_000_000 or abs(pd.c[1] - c.y) > max(pd.sx, pd.sy) + 2_000_000:
                continue
            for capa in capas_cu:
                if not (pd.obj.IsOnLayer(capa) and v.IsOnLayer(capa)):
                    continue
                d2 = pd.poly(capa).SquaredDistance(pcbnew.VECTOR2I(c.x, c.y))
                borde = (math.sqrt(d2) - r) if d2 > 0 else -r
                if borde < _nm(sep_via) - tol:
                    fallo("F6", red, board.GetLayerName(capa), (c.x, c.y),
                          f"vía a {borde / 1e6:.3f} mm de {pd.nombre()} (mín. {sep_via:g})")
                    break
            else:
                continue
            break
        unida = any(math.hypot(q[0] - c.x, q[1] - c.y) <= r for q in extremos.get(red, []))
        if not unida:
            unida = any(z.GetNetname() == red and not z.GetIsRuleArea() and any(
                z.IsOnLayer(cp) and z.HasFilledPolysForLayer(cp) and z.GetFilledPolysList(cp).Contains(
                    pcbnew.VECTOR2I(c.x, c.y)) for cp in capas_cu) for z in board.Zones())
        if not unida:
            fallo("F6", red, "vía", (c.x, c.y), "vía sin pista ni relleno de su red")
    pares = [p for p in (pares or ()) if redes is None or p[0] in redes or p[1] in redes]
    fallos += [f_ for f_ in medir_par(board, pcbnew, pares, paso_par, rejilla) if not capas or f_["capa"] in capas]
    return sorted(fallos, key=lambda f: (REGLAS_ESTILO.index(f["regla"]), f["red"], f["capa"], f["x"], f["y"]))


def cmd_estilo(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    redes = {_local(r) for r in args.redes.split(",") if r.strip()} if args.redes else None
    capas = set(CAPAS.get(c.lower(), c) for c in args.capas.split(",")) if args.capas else None
    marca = _segs_origen(args.origen.split(",")) if args.origen else None
    excepciones = leer_excepciones(args.excepciones) if args.excepciones else []
    pares = [tuple(p.split(":")) for p in args.pares.split(",") if ":" in p] if args.pares is not None else PARES_USB
    with tempfile.TemporaryDirectory() as tmp:
        board = _copia_board(pcbnew, origen, tmp)
        fallos = medir_estilo(board, pcbnew, redes, capas, args.rejilla, args.minimo, args.factor, args.sep_via,
                              args.escalon, pares=pares, paso_par=args.paso_par)
    exentos = []
    for f_ in list(fallos):
        x = exenta(f_, excepciones)
        if x:
            f_["origen"] = f"exento ({x['dec']})"
            exentos.append(f_)
            fallos.remove(f_)
    for f_ in fallos:
        f_["origen"] = ("json" if any(tuple(map(tuple, s)) in marca for s in f_["segs"]) else "resto") if marca else ""
    por_regla = {r: sum(1 for f_ in fallos if f_["regla"] == r) for r in REGLAS_ESTILO}
    por_red = {}
    for f_ in fallos:
        por_red.setdefault((f_["red"], f_["capa"]), {}).setdefault(f_["regla"], 0)
        por_red[(f_["red"], f_["capa"])][f_["regla"]] += 1
    lineas = [f"forma (guía §1) · {len(fallos)} fallos en {len(por_red)} redes y capas · "
              + " · ".join(f"{r} {n}" for r, n in por_regla.items())]
    if marca:
        nj = sum(1 for f_ in fallos if f_["origen"] == "json")
        lineas.append(f"en tramos de --origen: {nj} · en el resto: {len(fallos) - nj}")
    if excepciones:
        decs = sorted({f_["origen"][8:-1] for f_ in exentos})
        lineas.append(f"exentos por --excepciones (no cuentan): {len(exentos)}" + (f" ({', '.join(decs)})" if decs else ""))
    for (red, capa), d in sorted(por_red.items(), key=lambda kv: -sum(kv[1].values())):
        lineas.append(f"{red:<20} {capa:<6} " + " · ".join(f"{r} {n}" for r, n in sorted(
            d.items(), key=lambda kv: REGLAS_ESTILO.index(kv[0]))))
    det = list(lineas) + ["", "regla\tred\tcapa\tx\ty\torigen\tdetalle"]
    det += [f"{f_['regla']}\t{f_['red']}\t{f_['capa']}\t{f_['x']:.4f}\t{f_['y']:.4f}\t{f_['origen']}\t{f_['detalle']}"
            for f_ in fallos + exentos]
    if args.detalle:
        Path(args.detalle).write_text("\n".join(det) + "\n", encoding="utf-8")
    if args.json_salida:
        Path(args.json_salida).write_text(json.dumps(fallos + exentos, ensure_ascii=False), encoding="utf-8")
    emitir(lineas, pista=f"{args.detalle} (todo)" if args.detalle else "--detalle ARCHIVO")
    return 1 if fallos else 0


def _resolver_pad(board, texto):
    ref, _, num = str(texto).partition(".")
    fp = board.FindFootprintByReference(ref)
    if fp is None or not num:
        raise Fallo(f"«{texto}»: se espera REF.PAD de una huella de la PCB")
    cand = [p for p in fp.Pads() if p.GetNumber() == num]
    if not cand:
        raise Fallo(f"{ref} no tiene el pad {num}")
    return max(cand, key=lambda p: p.GetSize(0).x * p.GetSize(0).y), ref


def _ruta(pcbnew, board, F, red, puntos, w, g, lmin, opts):
    """Polilínea (nm) de una red por puntos: REF.PAD, [x, y] (mm, en la rejilla), {"p": …, "modo": "recto" o
    "diagonal", "salida": "N"…} o {"via": [x, y]}. Junto a un pad se mete un punto de salida (o de entrada) por su
    eje, salvo que el punto vecino ya esté en ese eje. Devuelve (puntos, fijos, vías)."""
    nodos = []
    for q in puntos:
        d = q if isinstance(q, dict) else {"p": q}
        if "via" in d or not isinstance(d["p"], str):
            xy = []
            for k, v in enumerate(d["via"] if "via" in d else d["p"]):
                # coordenada: mm en la rejilla, o la del centro de un pad («R45.2» o ["R45.2", desplazamiento])
                if isinstance(v, (str, list)):
                    ref, desp = (v, 0) if isinstance(v, str) else v
                    c = _resolver_pad(board, ref)[0].GetPosition()
                    q = (c.x, c.y)[k] + _nm(desp)
                    if _nm(desp) % g:
                        raise Fallo(f"desplazamiento {desp} desde {ref} fuera de la rejilla de {g / 1e6:g} mm")
                else:
                    q = _nm(v)
                    if q % g:
                        raise Fallo(f"punto {d.get('p') or d.get('via')} de {red} fuera de la rejilla de {g / 1e6:g} mm")
                xy.append(q)
            nodos.append({"p": tuple(xy), "via": "via" in d, "modo": d.get("modo")})
            continue
        pad, ref = _resolver_pad(board, d["p"])
        if _local(pad.GetNetname()) != _local(red):
            raise Fallo(f"{d['p']} es de {_local(pad.GetNetname()) or 'ninguna red'}, no de {red}")
        c = pad.GetPosition()
        nodos.append({"p": (c.x, c.y), "pad": _Pad(pcbnew, pad, ref), "modo": d.get("modo"), "salida": d.get("salida")})
    if len(nodos) < 2:
        raise Fallo(f"ruta de {red} con menos de dos puntos")
    margen = _nm(opts.get("margen_pad", 0.05))
    corte = F.arriba(lmin / math.sqrt(2), g)
    capa = _capa(pcbnew, opts.get("capa", "F"))

    def salida(n, otro):
        """Puntos de salida por el eje del pad hacia `otro` (cerca y lejos: cabe un chaflán), o None."""
        pd = n["pad"]
        v = (otro[0] - n["p"][0], otro[1] - n["p"][1])
        L = math.hypot(*v)
        if L and any(abs(v[0] * e[1] - v[1] * e[0]) / L < 1e-6 and v[0] * e[0] + v[1] * e[1] > 0 for e in pd.ejes()):
            return None
        if n.get("salida"):
            e = F.DIRS[n["salida"].upper()]
            e = (e[0] / math.hypot(*e), e[1] / math.hypot(*e))
        else:
            e = max(pd.ejes(), key=lambda e: v[0] * e[0] + v[1] * e[1])
        res = []
        for extra in (margen, corte + margen):
            s = pd.extension(e) + extra
            q = (n["p"][0] + e[0] * s, n["p"][1] + e[1] * s)
            q = tuple(n["p"][k] if abs(e[k]) < 0.5 else (math.ceil(q[k] / g) * g if e[k] > 0 else
                                                         math.floor(q[k] / g) * g) for k in (0, 1))
            res.append((int(q[0]), int(q[1])))
        return res

    seq = [dict(nodos[0])]
    for i in range(len(nodos) - 1):
        a, b = nodos[i], nodos[i + 1]
        if a.get("pad") is not None:
            r = salida(a, b["p"])
            if r:
                seq.append({"p": r[0], "alt": r[1], "modo": a.get("modo")})
        if b.get("pad") is not None:
            r = salida(b, seq[-1]["p"])
            if r:
                seq.append({"p": r[0], "alt": r[1], "modo": None})
        seq.append(dict(b))
    fijos = set(n["p"] for n in nodos if n.get("pad") or n.get("via"))
    pads = [n["pad"] for n in nodos if n.get("pad")]
    chaflan = opts.get("chaflan") and _nm(opts["chaflan"])

    def intenta(pts):
        poly = F.achaflanar(F.unir(pts, None, None, [n.get("modo") for n in seq]), lmin, g, fijos, chaflan)
        for pd in pads:        # el vértice vecino del centro de un pad, fuera del pad (F5)
            for k, q in enumerate(poly):
                if q == pd.c:
                    for r in (k - 1, k + 1):
                        if 0 <= r < len(poly) and poly[r] not in fijos and pd.contiene(capa, poly[r]):
                            raise F.ErrorForma(f"gira dentro de {pd.nombre()}")
        return poly
    try:
        poly = intenta([n["p"] for n in seq])
    except F.ErrorForma:
        try:
            poly = intenta([n.get("alt", n["p"]) for n in seq])
        except F.ErrorForma as e:
            raise Fallo(f"{red}: {e}")
    return poly, fijos, [n["p"] for n in nodos if n.get("via")]


def generar(pcbnew, board, desc):
    """Pistas del JSON de `aplicar` a partir de la descripción del generador (ver cmd_generar)."""
    import _forma as F
    g = _nm(desc.get("rejilla", 0.025))
    minimo, factor = desc.get("minimo", 0.5), desc.get("factor", 1.5)
    out = {"via": desc.get("via", [0.6, 0.3]), "pistas": [], "vias": [], "_longitud": {}}
    avisos = []

    def emite(red, w, capa, poly, fijos, vias):
        cortos = F.cortos(poly, max(factor * w, _nm(minimo)), fijos)
        for a, b, L in cortos:
            avisos.append(f"{red}: tramo de {L / 1e6:.3f} mm entre giros en ({a[0] / 1e6:.4f}; {a[1] / 1e6:.4f})")
        out["pistas"].append([red, w / 1e6, capa, [[round(x / 1e6, 6), round(y / 1e6, 6)] for x, y in poly]])
        out["vias"] += [[red, round(x / 1e6, 6), round(y / 1e6, 6)] for x, y in vias]
        out["_longitud"][red] = round(out["_longitud"].get(red, 0) + F.longitud(poly) / 1e6, 4)

    for r in desc.get("rutas", []):
        w, capa = _nm(r["ancho"]), r.get("capa", "F")
        lmin = max(factor * w, _nm(minimo))
        if "par" in r:
            redes = r["par"]
            paso = w + _nm(r["sep"])
            lado = 1 if r.get("lado", "izquierda").startswith("izq") else -1
            guia = [(_nm(x), _nm(y)) for x, y in r["guia"]]
            for x, y in guia:
                if x % g or y % g:
                    raise Fallo(f"guía del par fuera de la rejilla en ({x / 1e6}; {y / 1e6})")
            # chaflán de la guía en cada giro de 90°: el mínimo si la paralela va por fuera; si va por dentro, el
            # mínimo + 2·paso·tan 22,5° (la paralela lo acorta en eso)
            u = F.unir(guia)
            extra = {}
            for a_, v_, b_ in zip(u, u[1:], u[2:]):
                d1, d2 = F.direccion(a_, v_), F.direccion(v_, b_)
                if d1 and d2 and F.giro(d1, d2) == 90 and F.lado_interior(d1, d2) == lado:
                    extra[v_] = lmin + 2 * paso * math.tan(math.radians(22.5))
            try:
                g0 = F.achaflanar(u, lmin, g, (), _nm(r.get("chaflan", 0)), extra)
                g1 = F.desplazar(g0, paso, lado, g)
            except F.ErrorForma as e:
                raise Fallo(f"par {redes}: {e}")
            pistas = []
            for k, (red, gk) in enumerate(zip(redes, (g0, g1))):
                ini = r.get("inicio", [[], []])[k]
                fin = r.get("fin", [[], []])[k]
                pts = list(ini) + [[x / 1e6, y / 1e6] for x, y in gk] + list(fin)
                poly, fijos, vias = _ruta(pcbnew, board, F, red, pts, w, g, lmin, r)
                pistas.append([red, poly, fijos, vias])
            s = r.get("serpentina")
            if s:
                k = redes.index(s["red"]) if isinstance(s["red"], str) else int(s["red"])
                h = _nm(s.get("altura", 0.375))
                meseta, hueco = _nm(s.get("meseta", 0.5)), _nm(s.get("hueco", max(3 * w / 1e6, 0.5)))
                inicio = (_nm(s["inicio"][0]), _nm(s["inicio"][1]))
                lado_s = -lado if k == 0 else lado          # hacia fuera del par
                try:
                    pistas[k][1] = F.serpentina(pistas[k][1], inicio, int(s["ondas"]), h, meseta, hueco, lado_s,
                                                 _nm(s.get("chaflan", 0)))
                except F.ErrorForma as e:
                    raise Fallo(f"serpentina de {pistas[k][0]}: {e}")
            for red, poly, fijos, vias in pistas:
                emite(red, w, capa, poly, fijos, vias)
        else:
            red = r["red"]
            poly, fijos, vias = _ruta(pcbnew, board, F, red, r["puntos"], w, g, lmin, r)
            emite(red, w, capa, poly, fijos, vias)
    return out, avisos


def cmd_generar(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    try:
        desc = json.loads(Path(args.json).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Fallo(f"{args.json}: {e}")
    with tempfile.TemporaryDirectory() as tmp:
        board = _copia_board(pcbnew, origen, tmp)
        out, avisos = generar(pcbnew, board, desc)
    for k in ("quitar", "quitar_zonas"):
        if desc.get(k):
            out[k] = desc[k]
    if avisos and not args.forzar:
        emitir([f"{len(avisos)} tramos entre giros por debajo del mínimo (F3); no se escribe -o (--forzar)"] + avisos)
        return 1
    Path(args.o).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    lineas = [f"{Path(args.o).name}: {len(out['pistas'])} pistas y {len(out['vias'])} vías"
              + (f"; {len(avisos)} avisos F3 (--forzar)" if avisos else "")]
    lineas += [f"{red:<20} {L:8.3f} mm" for red, L in out["_longitud"].items()]
    emitir(lineas + avisos)
    return 1 if avisos else 0


def medir_longitud(board, pcbnew, desde, hasta):
    """Camino más corto (mm) por las pistas y vías de la red de `desde` (REF.PAD) a `hasta` (REF.PAD), de
    centro de pad a centro de pad; las T a mitad de tramo cuentan como nudos."""
    import heapq
    pa, ra = _resolver_pad(board, desde)
    pb, rb = _resolver_pad(board, hasta)
    red = pa.GetNetname()
    if pb.GetNetname() != red:
        raise Fallo(f"{desde} y {hasta} no son de la misma red")
    segs = [t for t in board.GetTracks() if t.GetNetname() == red]
    pts = {}
    for t in segs:
        if t.GetClass() == "PCB_VIA":
            continue
        for q in (t.GetStart(), t.GetEnd()):
            pts.setdefault((t.GetLayer(), _clave((q.x, q.y))), (q.x, q.y))
    ady = {}

    def une(a, b, L):
        ady.setdefault(a, []).append((b, L))
        ady.setdefault(b, []).append((a, L))
    for t in segs:
        if t.GetClass() == "PCB_VIA":
            c = t.GetPosition()
            r = t.GetWidth(pcbnew.F_Cu) / 2
            nodos = [k for k, q in pts.items() if math.hypot(q[0] - c.x, q[1] - c.y) <= r]
            for k in nodos:
                une(("via", c.x, c.y), k, math.hypot(pts[k][0] - c.x, pts[k][1] - c.y))
            continue
        a, b = t.GetStart(), t.GetEnd()
        ly = t.GetLayer()
        L = math.hypot(b.x - a.x, b.y - a.y)
        en = [(0.0, (ly, _clave((a.x, a.y)))), (L, (ly, _clave((b.x, b.y))))]
        for (cl, k), q in pts.items():
            if cl != ly or k in (en[0][1][1], en[1][1][1]) or L == 0:
                continue
            u = ((q[0] - a.x) * (b.x - a.x) + (q[1] - a.y) * (b.y - a.y)) / L
            fuera = abs((q[0] - a.x) * (b.y - a.y) - (q[1] - a.y) * (b.x - a.x)) / L
            if 1000 < u < L - 1000 and fuera <= 1000:
                en.append((u, (cl, k)))
        en.sort()
        for (u0, k0), (u1, k1) in zip(en, en[1:]):
            une(k0, k1, u1 - u0)
    for pad, nombre in ((pa, "A"), (pb, "B")):
        c = pad.GetPosition()
        for (ly, k), q in pts.items():
            if pad.IsOnLayer(ly):
                s = pcbnew.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(s, ly, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
                if s.Contains(pcbnew.VECTOR2I(int(q[0]), int(q[1]))):
                    une(nombre, (ly, k), math.hypot(q[0] - c.x, q[1] - c.y))
    dist, cola = {"A": 0.0}, [(0.0, "A")]
    while cola:
        d, n = heapq.heappop(cola)
        if n == "B":
            return d / 1e6
        if d > dist.get(n, math.inf):
            continue
        for m, L in ady.get(n, []):
            if d + L < dist.get(m, math.inf):
                dist[m] = d + L
                heapq.heappush(cola, (d + L, m))
    raise Fallo(f"no hay camino de pistas de {desde} a {hasta}")


def cmd_longitud(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    with tempfile.TemporaryDirectory() as tmp:
        board = _copia_board(pcbnew, origen, tmp)
        res = []
        for c in args.camino:
            nombre, _, tramos_ = c.rpartition("=")
            total, partes = 0.0, []
            for t in tramos_.split("+"):
                a, _, b = t.partition(">")
                L = medir_longitud(board, pcbnew, a.strip(), b.strip())
                total += L
                partes.append(f"{a.strip()}→{b.strip()} {L:.3f}")
            res.append((nombre or tramos_, total, partes))
    lineas = [f"{n:<12} {L:8.3f} mm  ({' + '.join(p)})" for n, L, p in res]
    pares = {}
    for n, L, _ in res:
        if ":" in n:
            grupo, _, miembro = n.partition(":")
            pares.setdefault(grupo, []).append((miembro, L))
    for grupo, ms in pares.items():
        if len(ms) == 2:
            lineas.append(f"{grupo}: {ms[0][0]} − {ms[1][0]} = {ms[0][1] - ms[1][1]:+.3f} mm")
    emitir(lineas)
    return 0


# Pila JLC04161H-7628 (JLCPCB, «Impedance Calculator» y «PCB Capabilities», 4 capas, 1,6 mm): 1 oz fuera, 0,5 oz
# dentro; prepreg 7628 de 0,2104 mm (εr 4,4) y núcleo de 1,065 mm (εr 4,6 en la calculadora); máscara de 0,6 mil
# sobre el cobre (εr 3,8). Consultada el 2026-12-08 (DEC-0038).
_PILA_JLC04161H_7628 = """(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.0152) (material "LPI") (epsilon_r 3.8) (loss_tangent 0))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.0152) (material "LPI") (epsilon_r 3.8) (loss_tangent 0))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "None")
			(dielectric_constraints yes)
		)"""


def pasar_a_4_capas(texto):
    """Texto de un .kicad_pcb de 2 capas con In1.Cu e In2.Cu y la pila JLC04161H-7628."""
    if '"In1.Cu"' in texto[:texto.find("(setup")]:
        raise Fallo("la PCB ya tiene capas interiores")
    i = texto.find('(0 "F.Cu" signal)')
    if i < 0:
        raise Fallo("no se encuentra F.Cu en (layers …)")
    fin = texto.find("\n", i)
    nl = "\r\n" if texto[fin - 1] == "\r" else "\n"
    sangria = texto[texto.rfind("\n", 0, i) + 1:i]
    texto = texto[:fin + 1] + f'{sangria}(4 "In1.Cu" signal){nl}{sangria}(6 "In2.Cu" signal){nl}' + texto[fin + 1:]
    a = texto.find("(stackup")
    if a < 0:
        raise Fallo("la PCB no tiene (stackup …) en (setup …)")
    nivel, b = 0, a
    while True:
        ch = texto[b]
        nivel += ch == "("
        nivel -= ch == ")"
        b += 1
        if nivel == 0:
            break
    return texto[:a] + _PILA_JLC04161H_7628.replace("\n", nl) + texto[b:]


def cmd_capas4(args):
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    no_tfg(origen)
    destino = Path(args.o).resolve()
    if destino.is_dir():
        destino = destino / origen.name
    no_tfg(destino)
    with open(origen, encoding="utf-8", newline="") as f:
        texto = pasar_a_4_capas(f.read())
    with open(destino, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    board = pcbnew.LoadBoard(str(destino))
    if board.GetCopperLayerCount() != 4:
        raise Fallo(f"pcbnew lee {board.GetCopperLayerCount()} capas de cobre")
    ampliadas = []      # áreas de regla en las dos caras (las de la PCB y las de las huellas): también dentro
    zonas = [(z, "") for z in board.Zones()] + [(z, fp.GetReference()) for fp in board.GetFootprints()
                                                for z in fp.Zones()]
    for z, ref in zonas:
        if z.GetIsRuleArea() and z.IsOnLayer(pcbnew.F_Cu) and z.IsOnLayer(pcbnew.B_Cu):
            ls = z.GetLayerSet()
            ls.AddLayer(pcbnew.In1_Cu)
            ls.AddLayer(pcbnew.In2_Cu)
            z.SetLayerSet(ls)
            ampliadas.append(f"{ref} (huella)" if ref else z.GetZoneName())
    # Isla del SHT40 (AMB-02, DEC-0039): sus 4 pistas van solo en F.Cu; en In1, In2 y B.Cu, ni pistas, ni vías, ni
    # relleno. El área de la PCB admite pistas (las de F.Cu): se añade otra, sin pistas, en las otras tres capas.
    islas = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == args.isla]
    nuevas = []
    for z in islas:
        a = pcbnew.ZONE(board)
        a.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        for ly in (pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            ls.AddLayer(ly)
        a.SetLayerSet(ls)
        a.SetZoneName(f"{args.isla} (In1, In2, B)")
        a.SetDoNotAllowTracks(True)
        a.SetDoNotAllowVias(True)
        a.SetDoNotAllowZoneFills(True)
        a.SetDoNotAllowPads(False)
        a.SetDoNotAllowFootprints(False)
        a.Outline().Append(z.Outline())
        board.Add(a)
        nuevas.append(a.GetZoneName())
    contorno = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(contorno, False)
    redes = board.GetNetsByName()
    if not redes.has_key(args.gnd):
        raise Fallo(f"no existe la red {args.gnd}")
    rellenos = []
    # L2: GND continuo (DEC-0038). L3: capa de señal con relleno de GND de prioridad 0 en lo que quede (DEC-0039;
    # rutado-diagnostico.md §8.10): separación 0,3, grosor mínimo 0,25, alivio 0,3/0,5, sin islas.
    for capa, nombre, sep in ((pcbnew.In1_Cu, "L2 GND", None), (pcbnew.In2_Cu, "L3 GND", 0.3)):
        zona = pcbnew.ZONE(board)
        zona.SetLayer(capa)
        zona.SetNet(redes[args.gnd])
        zona.SetZoneName(nombre)
        out = zona.Outline()
        out.NewOutline()
        ch = contorno.Outline(0)
        for k in range(ch.PointCount()):
            q = ch.CPoint(k)
            out.Append(q.x, q.y)
        zona.SetAssignedPriority(0)
        zona.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        zona.SetThermalReliefGap(_nm(0.3))
        zona.SetThermalReliefSpokeWidth(_nm(0.5))
        zona.SetMinThickness(_nm(0.25))
        if sep is not None:
            zona.SetLocalClearance(_nm(sep))
        zona.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        board.Add(zona)
        rellenos.append(zona)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(destino), board)
    areas = " · ".join(f"«{z.GetZoneName()}» {z.GetFilledArea() / 1e12:.0f} mm²" for z in rellenos)
    emitir([f"{destino.name}: 4 capas (JLC04161H-7628), rellenos de {args.gnd}: {areas}",
            f"áreas de regla ampliadas a In1/In2: {', '.join(ampliadas) or 'ninguna'}; sin pistas en In1, In2 y B.Cu: "
            f"{', '.join(nuevas) or f'ninguna (no hay área «{args.isla}»)'}"])
    return 0


def _drc_json(pcb, destino):
    """Infracciones del DRC de kicad-cli (JSON, con el relleno previo) de un .kicad_pcb: dict del informe."""
    from _comun import cli
    cli("pcb", "drc", "--format", "json", "--severity-all", "--refill-zones", "-o", destino, pcb, comprobar=destino)
    return json.loads(Path(destino).read_text(encoding="utf-8"))


def cmd_factible(args):
    """Cota de factibilidad con Freerouting (rutado-diagnostico.md §8.9; SPEC-0048): sobre una copia, quita lo de
    `--quitar`, bloquea pistas, vías y huellas, exporta el DSN con las capas de --planos como planos (type power), lanza
    Freerouting si se le da el .jar, importa el SES, rellena y cuenta con el DRC de kicad-cli."""
    import re
    import subprocess
    import time
    con_python_kicad(__file__)
    import pcbnew
    import wx
    wx.Log.EnableLogging(False)
    origen = _pcb(args.proyecto)
    no_tfg(origen)
    salida = Path(args.o).resolve()
    no_tfg(salida)
    salida.mkdir(parents=True, exist_ok=True)
    copia = salida / origen.parent.name
    if copia.resolve() == origen.parent.resolve():
        raise Fallo("-o no puede ser la carpeta del proyecto")
    shutil.rmtree(copia, ignore_errors=True)
    shutil.copytree(origen.parent, copia, ignore=shutil.ignore_patterns("*-backups", ".mcp-backups", "*.lck"))
    libs = origen.parent.parent / "libraries"
    if libs.is_dir() and not (salida / "libraries").is_dir():
        shutil.copytree(libs, salida / "libraries", ignore=shutil.ignore_patterns("*-backups", "__pycache__"))
    pcb = copia / origen.name
    lineas = []
    board = pcbnew.LoadBoard(str(pcb))
    if args.quitar:
        n = aplicar(board, leer_descripcion(args.quitar.split(",")))
        lineas.append(f"quitados antes del DSN: {n['quitados']}")
    nb = 0
    for t in board.GetTracks():
        t.SetLocked(True)
        nb += 1
    for fp in board.GetFootprints():
        fp.SetLocked(True)
    pcbnew.SaveBoard(str(pcb), board)
    antes = len(_drc_json(pcb, salida / "drc_antes.json").get("unconnected_items", []))
    board = pcbnew.LoadBoard(str(pcb))
    dsn, ses = salida / "placa.dsn", salida / "placa.ses"
    if not pcbnew.ExportSpecctraDSN(board, str(dsn)):
        raise Fallo("ExportSpecctraDSN no escribió el DSN")
    texto = dsn.read_text(encoding="utf-8")
    planos = [CAPAS.get(c.strip().lower(), c.strip()) for c in args.planos.split(",") if c.strip()]
    for capa in planos:
        texto, k = re.subn(r"\(layer %s\s*\(type signal\)" % re.escape(capa), f"(layer {capa} (type power)", texto)
        if not k:
            raise Fallo(f"el DSN no tiene la capa {capa}")
    dsn.write_text(texto, encoding="utf-8")
    lineas.insert(0, f"{nb} pistas y vías y {len(board.GetFootprints())} huellas bloqueadas · DSN con "
                     f"{', '.join(planos) or 'ninguna capa'} como plano · sin rutar antes: {antes}")
    if not args.jar:
        lineas.append(f"sin --jar: solo el DSN ({dsn})")
        emitir(lineas)
        return 0
    java = str(Path(args.java).resolve()) if args.java else "java"
    orden = [java, "-jar", str(Path(args.jar).resolve()), "--gui.enabled=false", "-de", str(dsn), "-do", str(ses),
             f"--router.autorouter.max_passes={args.pasadas}", "--router.autorouter.fallback_strategies=",
             "--router.optimizer.enabled=false", "-l", "en"]
    t0 = time.time()
    with open(salida / "fr.log", "w", encoding="utf-8") as log:
        try:
            subprocess.run(orden, stdout=log, stderr=subprocess.STDOUT, timeout=args.tiempo, check=False)
        except FileNotFoundError:
            raise Fallo(f"no se encuentra Java ({java}): --java")
        except subprocess.TimeoutExpired:
            raise Fallo(f"Freerouting no acabó en {args.tiempo} s (fr.log en {salida})")
    if not ses.is_file():
        raise Fallo(f"Freerouting no escribió el SES (fr.log en {salida})")
    board = pcbnew.LoadBoard(str(pcb))
    if not pcbnew.ImportSpecctraSES(board, str(ses)):
        raise Fallo("ImportSpecctraSES no importó el SES")
    nuevas = [t for t in board.GetTracks() if not t.IsLocked()]
    lon, vias, redes = {}, 0, set()
    for t in nuevas:
        redes.add(_local(t.GetNetname()))
        if t.GetClass() == "PCB_VIA":
            vias += 1
        else:
            lon[t.GetLayerName()] = lon.get(t.GetLayerName(), 0.0) + t.GetLength() / 1e6
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(pcb), board)
    inf = _drc_json(pcb, salida / "drc.json")
    sin = inf.get("unconnected_items", [])
    tipos = {}
    for v in inf.get("violations", []):
        tipos[v["type"]] = tipos.get(v["type"], 0) + 1
    lineas.append(f"Freerouting {time.time() - t0:.0f} s · sin rutar: {len(sin)} de {antes} · {vias} vías · "
                  + " · ".join(f"{c} {L:.0f} mm" for c, L in sorted(lon.items())) + f" · {len(redes)} redes")
    lineas.append("DRC del resultado (Freerouting no lee el .kicad_dru ni los rellenos): "
                  + (", ".join(f"{k} {n}" for k, n in sorted(tipos.items(), key=lambda kv: -kv[1])) or "nada"))
    for u in sin[:10]:
        lineas.append("sin rutar: " + " · ".join(i["description"] for i in u.get("items", [])))
    lineas.append(f"copia rutada: {pcb}")
    emitir(lineas)
    return 0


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
    m = sub.add_parser("margen", help="margen del plano de GND bajo pistas de F.Cu o de L3 (--pistas)")
    m.add_argument("proyecto")
    g = m.add_mutually_exclusive_group(required=True)
    g.add_argument("--redes", help="redes (nombre local, con comas): sus pistas")
    g.add_argument("--json", help="«trazos» [{g, capa, w, p: [[x, y], …]}] (plan)")
    m.add_argument("--capa", help="con --json, solo los trazos de esa capa (User.1)")
    m.add_argument("--ancho", type=float, default=0.25, help="ancho si el trazo no lo trae (mm; 0,25)")
    m.add_argument("--ancho-fijo", action="store_true", help="con --json, usa --ancho para todos los trazos")
    m.add_argument("--minimo", type=float, default=0.75, help="margen pedido (mm; 0,75, FAB-04)")
    m.add_argument("--paso", type=float, default=0.05, help="paso de muestreo (mm; 0,05)")
    m.add_argument("--gnd", default="GND", help="red del plano de referencia (GND)")
    m.add_argument("--pistas", default="F", help="con --redes, capa de las pistas: F o In2 (F)")
    m.add_argument("--plano", help="B, In1 o In2 (In1 bajo F y B bajo In2; 2 capas: B)")
    m.add_argument("--excluir-vias", type=float, default=0.0, metavar="R",
                   help="no mide a < R mm de las vías de la red")
    m.add_argument("--rellenar", action="store_true", help="rellena las zonas antes de medir")
    m.add_argument("--detalle", help="archivo con los tramos por debajo del mínimo")
    n = sub.add_parser("angulos", help="esquinas de ≤ 90° entre tramos (DEC-0033)")
    n.add_argument("proyecto")
    n.add_argument("--maximo", type=float, default=90.0, help="ángulo interior que cuenta como esquina (°; 90)")
    n.add_argument("--detalle", help="archivo con todas las esquinas y uniones")
    q = sub.add_parser("pasillos", help="carriles libres de cada corte frente a su demanda")
    q.add_argument("proyecto")
    q.add_argument("json", help="JSON con «cortes»: [{nombre, capa F/B/In2, p: [[x0, y0], [x1, y1]], demanda: [redes], "
                                "ancho, sep, ignorar: [redes], nuevo: pista/via/via_power_in}]")
    q.add_argument("--solo", help="cortes separados por comas")
    q.add_argument("--paso", type=float, default=0.01, help="paso de muestreo del corte (mm; 0,01)")
    q.add_argument("--json-salida", help="resultado en JSON (tramos libres y qué los limita)")
    q.add_argument("--detalle", help="archivo con los tramos libres de cada corte y sus vecinos")
    e = sub.add_parser("estilo", help="forma de las pistas: F1–F8 y F10 de la guía §1 (DEC-0037)")
    e.add_argument("proyecto")
    e.add_argument("--redes", help="solo estas redes (nombre local, separadas por comas)")
    e.add_argument("--capas", help="solo estas capas (F, B, In1, In2 o nombre de KiCad)")
    e.add_argument("--rejilla", type=float, default=0.025, help="rejilla de los vértices (mm; 0,025; F7)")
    e.add_argument("--minimo", type=float, default=0.5, help="tramo mínimo entre giros (mm; 0,5; F3)")
    e.add_argument("--factor", type=float, default=1.5, help="tramo mínimo en anchos (1,5·W; F3)")
    e.add_argument("--sep-via", type=float, default=0.2, help="vía a pad, de borde a borde (mm; 0,2; F6)")
    e.add_argument("--escalon", type=float, default=1.0, help="cambio de carril de varios tramos que cuenta (mm; F4)")
    e.add_argument("--origen", help="JSON de aplicar (con comas): marca los fallos de sus tramos")
    e.add_argument("--excepciones", metavar="JSON", help="{excepciones: [{red, regla, caja, dec}]}: no cuentan")
    e.add_argument("--pares", help="pares de F8 «a:b,c:d» (los dos del USB)")
    e.add_argument("--paso-par", type=float, default=0.5, help="paso de los pares en recto (mm; 0,5; F8)")
    e.add_argument("--detalle", help="archivo con todos los fallos")
    e.add_argument("--json-salida", metavar="JSON", help="fallos en JSON")
    gn = sub.add_parser("generar", help="JSON de aplicar a partir de pads, puntos de paso, pares y serpentinas")
    gn.add_argument("proyecto")
    gn.add_argument("json", help="descripción: {rejilla, minimo, factor, via, rutas: [{red, ancho, capa, puntos} | "
                                 "{par: [r0, r1], ancho, sep, capa, guia, lado, inicio, fin, serpentina}]}")
    gn.add_argument("-o", required=True, help="JSON de salida para aplicar")
    gn.add_argument("--forzar", action="store_true", help="escribe -o aunque haya tramos cortos (F3)")
    lo = sub.add_parser("longitud", help="longitud de pista de pad a pad (camino más corto)")
    lo.add_argument("proyecto")
    lo.add_argument("--camino", action="append", required=True,
                    help="[grupo:nombre=]A.1>B.2[+C.1>D.2]; dos nombres del mismo grupo dan la diferencia")
    c4 = sub.add_parser("capas4", help="copia de la PCB en 4 capas (JLC04161H-7628) con GND en In1.Cu")
    c4.add_argument("proyecto")
    c4.add_argument("-o", required=True, help=".kicad_pcb de salida (o carpeta)")
    c4.add_argument("--gnd", default="GND", help="red de los rellenos de In1.Cu e In2.Cu (GND)")
    c4.add_argument("--isla", default="Isla SHT40", help="área de regla que queda sin pistas en In1, In2 y B.Cu")
    fa = sub.add_parser("factible", help="cota de factibilidad con Freerouting sobre una copia (DSN, SES y DRC)")
    fa.add_argument("proyecto")
    fa.add_argument("-o", required=True, help="carpeta de trabajo: copia, DSN, SES, fr.log y DRC")
    fa.add_argument("--planos", default="In1,B", help="capas que no se rutan (type power en el DSN; In1,B)")
    fa.add_argument("--quitar", help="JSON de aplicar con «quitar» (separados por comas), antes de bloquear")
    fa.add_argument("--jar", help="freerouting-2.6.0.jar (sin él, solo el DSN)")
    fa.add_argument("--java", help="java.exe (Java ≥ 21; por defecto, el del PATH)")
    fa.add_argument("--pasadas", type=int, default=30, help="pasadas del autorrutador (30)")
    fa.add_argument("--tiempo", type=int, default=1800, help="tiempo máximo de Freerouting (s; 1800)")
    args = ap.parse_args()
    return {"aplicar": cmd_aplicar, "cobre": cmd_cobre, "margen": cmd_margen, "angulos": cmd_angulos,
            "pasillos": cmd_pasillos, "estilo": cmd_estilo, "generar": cmd_generar, "longitud": cmd_longitud,
            "capas4": cmd_capas4, "factible": cmd_factible}[args.orden](args)


if __name__ == "__main__":
    principal(main)
