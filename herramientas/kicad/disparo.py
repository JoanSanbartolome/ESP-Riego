"""Pruebas de disparo de las reglas: cada caso añade pistas, vías, zonas o serigrafía a una copia del proyecto y
compara lo que dan el DRC de kicad-cli y, si el caso lo pide, restricciones.py con lo esperado.

Uso:
    python herramientas/kicad/disparo.py hardware/v2 docs/diseno/reglas-disparo.json
    python herramientas/kicad/disparo.py hardware/v2 docs/diseno/reglas-disparo.json "salidas_*" usb_0.4 -o <carpeta>

Casos (JSON, formato en el README): {"franja": [x1, y, x2], "tabla": "restricciones.csv", "casos": {nombre:
{"elementos": [...], "drc": [tipos], "restricciones": [Elemento, ...], "hueco_min": mm, "regla": "texto"}}}.
`drc`: tipos esperados (sin unconnected_items ni *_dangling; sin la clave, no se pasa el DRC). `restricciones`:
filas de la tabla (por el comienzo de «Elemento») que deben fallar, y ninguna más. La tabla va relativa al JSON
(o --tabla). Antes de los casos se comprueba la PCB de partida (DRC 0 y ninguna fila que falle). Cada caso parte de
la placa sin pistas, vías ni zonas de cobre (quedan las áreas de regla) y va
en <carpeta>/<proyecto>_<caso>, con ../libraries; sin -o, en una temporal que se borra. Sale con 1 si algún caso
no da lo esperado.
"""
import argparse
import fnmatch
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import Fallo, cli, con_python_kicad, emitir, no_tfg, principal, proyecto  # noqa: E402

IGNORA = {"unconnected_items", "track_dangling", "via_dangling"}
TIPOS = {"pista", "via", "par", "entre_pads", "junto_pad", "zona", "silk", "pad_tam", "sin_keepout"}


def _nm(v):
    """mm → nm redondeando (pcbnew.FromMM trunca: 128,45 mm da 128 449 999 nm)."""
    return int(round(float(v) * 1_000_000))


def leer_casos(ruta):
    """(dict de casos, franja, ruta de la tabla o None) del JSON, comprobando su forma."""
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Fallo(f"{ruta}: {e}")
    casos = datos.get("casos")
    if not isinstance(casos, dict) or not casos:
        raise Fallo(f"{ruta}: falta «casos» (objeto con un caso por nombre)")
    for nombre, c in casos.items():
        malos = [e for e in c.get("elementos", []) if not e or e[0] not in TIPOS]
        if not c.get("elementos") or malos:
            raise Fallo(f"{ruta}: caso {nombre}: elementos vacíos o de tipo desconocido ({malos[:1]})")
        if "drc" not in c and "restricciones" not in c:
            raise Fallo(f"{ruta}: caso {nombre}: falta «drc» o «restricciones»")
    tabla = (Path(ruta).parent / datos["tabla"]) if datos.get("tabla") else None
    return casos, datos.get("franja") or [162, 126, 170], tabla


def poner(b, item, franja):
    """Añade un elemento a la placa. Devuelve una nota (o "") y la lista de redes de las pistas que añade."""
    import pcbnew
    mm = _nm
    tipo = item[0]
    if tipo == "pista":
        _, red, ancho, capa, x1, y1, x2, y2 = item
        if b.FindNet(red) is None:
            raise Fallo(f"pista: no existe la red {red}")
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(ancho))
        t.SetLayer(b.GetLayerID(capa))
        t.SetNet(b.FindNet(red))
        b.Add(t)
        return "", [red]
    if tipo == "par":       # dos pistas paralelas en F.Cu, a `hueco` mm de cobre a cobre, en la franja libre
        _, red_a, ancho_a, red_b, ancho_b, hueco = item[:6]
        x1, y, x2 = item[6] if len(item) > 6 else franja
        y2 = y + ancho_a / 2 + hueco + ancho_b / 2
        poner(b, ("pista", red_a, ancho_a, "F.Cu", x1, y, x2, y), franja)
        poner(b, ("pista", red_b, ancho_b, "F.Cu", x1, y2, x2, y2), franja)
        return "", [red_a, red_b]
    if tipo == "entre_pads":    # pista recta de centro a centro de dos pads de la misma red
        _, de, a, ancho = item[:4]
        capa = item[4] if len(item) > 4 else "F.Cu"
        p, q = (_pad(b, x) for x in (de, a))
        if p.GetNetname() != q.GetNetname():
            raise Fallo(f"entre_pads: {de} ({p.GetNetname()}) y {a} ({q.GetNetname()}) no son de la misma red")
        x1, y1, x2, y2 = (pcbnew.ToMM(v) for v in (p.GetPosition().x, p.GetPosition().y, q.GetPosition().x, q.GetPosition().y))
        poner(b, ("pista", p.GetNetname(), ancho, capa, x1, y1, x2, y2), franja)
        return "", [p.GetNetname()]
    if tipo == "via":
        _, red, diam, tal, x, y = item
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        try:
            v.SetWidth(mm(diam))
        except TypeError:
            v.SetWidth(pcbnew.F_Cu, mm(diam))
        v.SetDrill(mm(tal))
        v.SetNet(b.FindNet(red))
        b.Add(v)
        return "", []
    if tipo == "silk":
        _, ref, x1, y1, x2, y2, ancho = item
        fp = _huella(b, ref)
        s = pcbnew.PCB_SHAPE(fp)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        s.SetWidth(mm(ancho))
        s.SetLayer(pcbnew.F_SilkS)
        fp.Add(s)
        return "", []
    if tipo == "zona":
        _, red, capa, puntos = item
        z = pcbnew.ZONE(b)
        z.SetLayer(b.GetLayerID(capa))
        z.SetNet(b.FindNet(red))
        o = z.Outline()
        o.NewOutline()
        for x, y in puntos:
            o.Append(mm(x), mm(y))
        z.SetMinThickness(mm(0.25))
        b.Add(z)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        return f"zona {red} rellenada", []
    if tipo == "pad_tam":
        _, ref, num, tam = item
        pad = _pad(b, f"{ref}.{num}")
        try:
            pad.SetSize(pcbnew.VECTOR2I(mm(tam), mm(tam)))
        except TypeError:
            pad.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(tam), mm(tam)))
        return f"pad {ref}.{num} de {tam} mm", []
    if tipo == "sin_keepout":
        fp = _huella(b, item[1])
        for z in list(fp.Zones()):
            fp.Remove(z)
        return f"sin la zona prohibida de la huella de {item[1]}", []
    if tipo == "junto_pad":     # pista corta paralela al lado de un pad, a `hueco` mm de cobre a cobre
        _, ref, num, lado, hueco, red, ancho = item
        pad = _pad(b, f"{ref}.{num}", solo_fcu=True)
        bb = pad.GetBoundingBox()
        l, r, t, bo = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom()))
        cx, cy, h = (l + r) / 2, (t + bo) / 2, 0.15
        d = hueco + ancho / 2
        seg = {"izq": (l - d, cy - h, l - d, cy + h), "der": (r + d, cy - h, r + d, cy + h),
               "arr": (cx - h, t - d, cx + h, t - d), "aba": (cx - h, bo + d, cx + h, bo + d)}[lado]
        poner(b, ("pista", red, ancho, "F.Cu") + seg, franja)
        return f"pad {ref}.{num} [{pad.GetNetname()}] caja {l:.3f},{t:.3f}–{r:.3f},{bo:.3f}", [red]
    raise Fallo(f"elemento desconocido {item!r}")


def _huella(b, ref):
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        raise Fallo(f"no existe la huella {ref}")
    return fp


def _pad(b, ref_pad, solo_fcu=False):
    import pcbnew
    ref, num = ref_pad.rsplit(".", 1)
    pads = [p for p in _huella(b, ref).Pads() if p.GetNumber() == num and (not solo_fcu or p.IsOnLayer(pcbnew.F_Cu))]
    if not pads:
        raise Fallo(f"no existe el pad {ref_pad}")
    return pads[0]


def hueco(b):
    """Hueco entre la primera pista del caso y el relleno de la última zona (búsqueda binaria, 0,005 mm)."""
    import pcbnew
    pista = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T][0]
    zona = [z for z in b.Zones() if not z.GetIsRuleArea()][-1]
    capa = pista.GetLayer()
    relleno = zona.GetFilledPolysList(capa)
    lo, hi = 0.0, 3.0
    while hi - lo > 0.005:
        d = (lo + hi) / 2
        s = pcbnew.SHAPE_POLY_SET()
        pista.TransformShapeToPolygon(s, capa, _nm(d), _nm(0.002), pcbnew.ERROR_INSIDE)
        s.BooleanIntersection(relleno)
        if s.Area() > 1e6:      # > 0,000001 mm²
            hi = d
        else:
            lo = d
    return round(lo, 3)


def drc(pcb, ignora=frozenset()):
    """Infracciones del DRC de kicad-cli (todas las de cada pista), sin las de `IGNORA` ni `ignora`."""
    inf = Path(pcb).with_name("drc.json")
    cli("pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", "-o", inf, pcb, comprobar=inf)
    return [v for v in json.loads(inf.read_text(encoding="utf-8"))["violations"] if v["type"] not in IGNORA | ignora]


def fallan_restricciones(pcb, tabla_ruta):
    """Filas de la tabla que fallan: lista de (índice, Elemento o Red, motivos), y la tabla."""
    import restricciones
    tabla = restricciones.leer_tabla(tabla_ruta)
    r = restricciones.comprobar(pcb, tabla, Path(pcb).parent, Path(pcb).stem)
    return [(k, t.get("elemento") or t["texto"], f["motivos"]) for k, (t, f) in enumerate(zip(tabla, r["filas"]))
            if f["estado"] == "FALLA"], tabla


def esperadas(tabla, prefijos):
    """Índices de las filas cuyo Elemento (o Red) empieza por alguno de los prefijos, y prefijos sin fila."""
    filas, sin_fila = set(), []
    for p in prefijos:
        k = {i for i, t in enumerate(tabla) if (t.get("elemento") or t["texto"]).startswith(p)}
        filas |= k
        sin_fila += [] if k else [p]
    return filas, sin_fila


def correr(origen, nombre_pcb, trabajo, nombre, caso, franja, tabla_ruta):
    """Una línea de resultado y las de detalle; True si da lo esperado."""
    import pcbnew
    dest = trabajo / f"{origen.name}_{nombre}"
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(origen, dest, ignore=shutil.ignore_patterns("*-backups", ".mcp-backups", "*.lck", "~*"))
    pcb = dest / f"{nombre_pcb}.kicad_pcb"
    b = pcbnew.LoadBoard(str(pcb))
    for x in list(b.GetTracks()) + [z for z in b.Zones() if not z.GetIsRuleArea()]:
        b.Delete(x)     # el caso parte de la placa sin rutado: pistas, vías y zonas de cobre (quedan las áreas de regla)
    notas, redes = [], []
    for item in caso["elementos"]:
        nota, rs = poner(b, item, franja)
        notas += [nota] if nota else []
        redes += rs
    medido = hueco(b) if "hueco_min" in caso else None
    b.Save(str(pcb))
    guardadas = [t.GetNetname() for t in pcbnew.LoadBoard(str(pcb)).GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
    ok = sorted(redes) == sorted(guardadas)
    if not ok:      # al guardar, pcbnew da a una pista que pisa un pad la red del pad
        notas.append(f"RED CAMBIADA AL GUARDAR: {sorted(guardadas)}")
    detalle, partes = [], []
    if "drc" in caso:
        tipos_items = {i[0] for i in caso["elementos"]}
        ignora = ({"lib_footprint_mismatch"} if tipos_items & {"silk", "sin_keepout", "pad_tam"} else set()) | \
                 ({"starved_thermal", "isolated_copper"} if "zona" in tipos_items else set())
        vs = drc(pcb, ignora)
        tipos, esperado = {v["type"] for v in vs}, set(caso["drc"])
        ok &= tipos == esperado and (not caso.get("regla") or any(caso["regla"] in v["description"] for v in vs))
        partes.append(f"DRC esperado {sorted(esperado) or '—'} · obtenido {sorted(tipos) or '—'}")
        if caso.get("regla"):
            notas.append(f"se pide «{caso['regla']}»")
        detalle += [f"        {v['type']} | {v['description']} | " + " || ".join(i["description"] for i in v["items"]) for v in vs]
    if medido is not None:
        ok &= medido >= caso["hueco_min"] - 0.005
        notas.append(f"hueco pista–relleno {medido} mm (mín. {caso['hueco_min']})")
    if "restricciones" in caso:
        if tabla_ruta is None:
            raise Fallo(f"caso {nombre}: pide restricciones y no hay tabla («tabla» en el JSON o --tabla)")
        malas, tabla = fallan_restricciones(pcb, tabla_ruta)
        esp, sin_fila = esperadas(tabla, caso["restricciones"])
        bien = {k for k, _, _ in malas} == esp and not sin_fila
        if sin_fila:
            notas.append(f"ninguna fila de la tabla empieza por {sin_fila}")
        ok &= bien
        partes.append(f"restricciones: fallan {len(malas)} filas, las esperadas" if bien else
                      f"restricciones esperado {[(tabla[k].get('elemento') or tabla[k]['texto'])[:30] for k in sorted(esp)] or '—'}"
                      f" · fallan {[e[:30] for _, e, _ in malas] or '—'}")
        detalle += [f"        {e} | {'; '.join(m)}" for _, e, m in malas]
    linea = f"{'OK   ' if ok else 'FALLA'} {nombre:<24} {' · '.join(partes)}" + (f" · {'; '.join(notas)}" if notas else "")
    return ok, linea, detalle


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proyecto", help="carpeta del proyecto (con ../libraries)")
    ap.add_argument("casos", help="JSON con los casos")
    ap.add_argument("filtro", nargs="*", help="casos que se corren (nombres o patrones; por defecto, todos)")
    ap.add_argument("-o", metavar="CARPETA", help="deja aquí las copias de cada caso")
    ap.add_argument("--tabla", help="tabla de restricciones (manda sobre la del JSON)")
    ap.add_argument("--detalle", metavar="ARCHIVO", help="guarda todas las líneas, con cada infracción")
    args = ap.parse_args()
    carpeta, nombre_pcb = proyecto(args.proyecto)
    casos, franja, tabla = leer_casos(args.casos)
    tabla = Path(args.tabla) if args.tabla else tabla
    elegidos = [n for n in casos if not args.filtro or any(fnmatch.fnmatchcase(n, f) for f in args.filtro)]
    if not elegidos:
        raise Fallo(f"ningún caso casa con {args.filtro}")
    con_python_kicad(__file__)
    import pcbnew  # noqa: F401
    try:        # sin los avisos de wx («Adding duplicate image handler») en cada LoadBoard
        import wx
        wx.Log.EnableLogging(False)
    except Exception:
        pass
    if args.o:
        no_tfg(Path(args.o))
    trabajo = Path(args.o).resolve() if args.o else Path(tempfile.mkdtemp(prefix="disparo_"))
    try:
        trabajo.mkdir(parents=True, exist_ok=True)
        libs = carpeta.parent / "libraries"
        if libs.is_dir() and not (trabajo / "libraries").is_dir():
            shutil.copytree(libs, trabajo / "libraries", ignore=shutil.ignore_patterns("*-backups", "__pycache__"))
        lineas, detalle, fallos = [], [], 0
        if any("drc" in casos[n] for n in elegidos) or any("restricciones" in casos[n] for n in elegidos):
            dest = trabajo / f"{carpeta.name}_partida"
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(carpeta, dest, ignore=shutil.ignore_patterns("*-backups", ".mcp-backups", "*.lck", "~*"))
            pcb = dest / f"{nombre_pcb}.kicad_pcb"
            malas = [v["type"] for v in drc(pcb)] if any("drc" in casos[n] for n in elegidos) else []
            filas = fallan_restricciones(pcb, tabla)[0] if tabla and any("restricciones" in casos[n] for n in elegidos) else []
            if malas or filas:
                fallos += 1
                lineas.append(f"FALLA PCB de partida: DRC {sorted(set(malas)) or '—'} · restricciones {[e for _, e, _ in filas] or '—'}")
        for n in elegidos:
            ok, linea, det = correr(carpeta, nombre_pcb, trabajo, n, casos[n], franja, tabla)
            fallos += not ok
            lineas.append(linea)
            detalle += [linea] + det
        cabecera = f"{len(elegidos)} casos · fallan {fallos}" + (f" · copias en {trabajo}" if args.o else "")
        if args.detalle:
            Path(args.detalle).write_text("\n".join([cabecera] + detalle) + "\n", encoding="utf-8")
        orden = sorted(lineas, key=lambda l: not l.startswith("FALLA"))
        emitir([cabecera] + orden, pista=f"el archivo de --detalle ({args.detalle})" if args.detalle else "--detalle ARCHIVO")
    finally:
        if not args.o:
            shutil.rmtree(trabajo, ignore_errors=True)
    return 1 if fallos else 0


if __name__ == "__main__":
    principal(main)
