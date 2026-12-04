"""Rutado por descripción y cobre de disipación medido sobre la PCB rutada.

Uso:
    python herramientas/kicad/rutado.py aplicar <copia>/v2 rutado.json [otro.json …] -o <copia>/v2/esp-riego.kicad_pcb [--limpiar]
    python herramientas/kicad/rutado.py cobre hardware/v2 [--reglas colocacion-reglas.csv] [--detalle cobre.txt]

aplicar: añade pistas, vías y zonas de los JSON, rellena las zonas y escribe solo el .kicad_pcb de -o;
--limpiar quita antes pistas, vías y zonas de cobre. JSON (mm; capa F/B o F.Cu/B.Cu):
  {"via": [0.6, 0.3], "pistas": [[red, ancho, capa, [[x, y], …]]], "vias": [[red, x, y(, diám, taladro)]],
   "rejillas": [[red, x0, y0, x1, y1, paso]], "zonas": [{"red", "capa", "puntos", "prioridad",
   "conexion": "solida"|"alivio", "grosor_min", "alivio": [hueco, radio], "nombre"}]}
cobre: cobre de la red del pad mayor de cada fuente `calor` en F.Cu y B.Cu, en el anillo de √A/2 del patio
(método de colocacion.py evaluar, Q01–Q05; compartido a medias), frente a A × margen (por cara si la regla
lo dice). Solo cuenta el cobre unido al pad mayor (islas de cada capa unidas por vías y pads THT de la red).
Código 1 si alguna fuente no llega.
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
    total = {"via": [0.6, 0.3], "pistas": [], "vias": [], "rejillas": [], "zonas": []}
    for r in rutas:
        try:
            d = json.loads(Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Fallo(f"{r}: {e}")
        if "via" in d:
            total["via"] = d["via"]
        for k in ("pistas", "vias", "rejillas", "zonas"):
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

    def red(nombre):
        if not redes.has_key(nombre):
            raise Fallo(f"la red «{nombre}» no existe en la PCB")
        return redes[nombre]

    n = {"pistas": 0, "vias": 0, "zonas": 0}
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
              + (" (antes, rutado quitado)" if args.limpiar else "") + "; zonas rellenadas"]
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
    a = sub.add_parser("aplicar", help="añade pistas, vías y zonas de uno o varios JSON y rellena las zonas")
    a.add_argument("proyecto")
    a.add_argument("json", nargs="+")
    a.add_argument("-o", required=True, help=".kicad_pcb de salida (o carpeta)")
    a.add_argument("--limpiar", action="store_true", help="quita antes todo el rutado y las zonas de cobre")
    c = sub.add_parser("cobre", help="cobre de disipación de cada fuente de calor en F.Cu y B.Cu")
    c.add_argument("proyecto")
    c.add_argument("--reglas")
    c.add_argument("--detalle")
    args = ap.parse_args()
    return cmd_aplicar(args) if args.orden == "aplicar" else cmd_cobre(args)


if __name__ == "__main__":
    principal(main)
