"""Contorno de la placa (Edge.Cuts): fresa ranuras y mide anchos de ranura, cuellos e islas.

Uso:
    python herramientas/kicad/contorno.py ranura <copia>/esp-riego.kicad_pcb --camino "99,128 109,128 109,140" --ancho 1.2 -o <copia>/esp-riego.kicad_pcb
    python herramientas/kicad/contorno.py medir hardware/v2 [--detalle informe.txt]

ranura: quita del contorno el recorrido de una fresa de diámetro --ancho cuyo centro sigue --camino (puntos
  x,y en mm). Los extremos y las esquinas exteriores de cada giro salen redondeados (radio = ancho/2), como los
  deja la fresa; las del lado interior del giro, vivas. Un camino que empieza fuera de la placa abre la ranura
  al borde. El contorno resultante se escribe como polígonos en Edge.Cuts (los arcos, en tramos de ≤ 0,002 mm de
  error) y sustituye a lo que había; se repite la orden para cada ranura.
medir: caja y área del contorno; ancho mínimo del aire entre bordes (ranuras y radios interiores: el diámetro
  de la mayor fresa que recorre todo el aire; una esquina interior en ángulo vivo da ≤ 0,6 mm); y, si la placa
  tiene partes unidas por cuellos, el cuello más estrecho (ancho, caja) y la caja de cada parte que separa.
"""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import Fallo, con_python_kicad, emitir, no_tfg, principal  # noqa: E402

ERROR_MM = 0.002     # error de los tramos que aproximan un arco al escribir
ERROR_MEDIR = 0.0005  # al medir
REJILLA_NM = 1000    # los puntos se escriben en una rejilla de 1 µm (quita los restos de 1 nm de las operaciones)
RESTO_MM2 = 0.02     # área que puede quitar la apertura sin contar como estrechamiento (aproximación de arcos)


def punto(texto):
    try:
        x, y = (float(v.replace(",", ".")) for v in texto.split(","))
    except ValueError:
        raise Fallo(f"punto «{texto}»: se espera x,y en mm")
    return x, y


def camino(texto):
    """«99,128 109,128;109,140» → [(99, 128), (109, 128), (109, 140)]."""
    puntos = [punto(t) for t in texto.replace(";", " ").split()]
    if len(puntos) < 2:
        raise Fallo("--camino necesita al menos dos puntos")
    return puntos


def pcb_de(ruta):
    p = Path(ruta).resolve()
    if p.is_dir():
        pcbs = sorted(p.glob("*.kicad_pcb"))
        if len(pcbs) != 1:
            raise Fallo(f"{p}: se espera un único .kicad_pcb")
        p = pcbs[0]
    if not p.is_file():
        raise Fallo(f"no existe {p}")
    return p


# ------------------------------------------------------------------ geometría (pcbnew)

def contorno_de(board, pcbnew):
    poly = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(poly, False) or not poly.OutlineCount():
        raise Fallo("la PCB no tiene un contorno cerrado en Edge.Cuts")
    return poly


def recorrido(puntos, ancho, pcbnew, error):
    """Superficie que barre una fresa de diámetro `ancho` con el centro sobre la polilínea `puntos` (mm)."""
    F = pcbnew.FromMM
    fino = 2  # nm: cada tramo es un rectángulo de 2 nm que se engorda ancho/2 con las esquinas redondas
    barrido = pcbnew.SHAPE_POLY_SET()
    for (x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
        dx, dy = x1 - x0, y1 - y0
        largo = (dx * dx + dy * dy) ** 0.5
        if largo < 1e-6:
            continue
        nx, ny = -dy / largo * fino / 2, dx / largo * fino / 2
        tramo = pcbnew.SHAPE_POLY_SET()
        tramo.NewOutline()
        for px, py in ((F(x0) + nx, F(y0) + ny), (F(x1) + nx, F(y1) + ny), (F(x1) - nx, F(y1) - ny),
                       (F(x0) - nx, F(y0) - ny)):
            tramo.Append(int(round(px)), int(round(py)))
        barrido.BooleanAdd(tramo)
    barrido.Inflate(F(ancho / 2) - fino, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(error))
    return barrido


def escribir_contorno(board, poly, pcbnew):
    """Sustituye Edge.Cuts por los polígonos de `poly` (contornos y agujeros)."""
    ancho = None
    for d in list(board.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts:
            ancho = ancho or d.GetWidth()
            board.Remove(d)
    ancho = ancho or pcbnew.FromMM(0.05)
    trazos = []
    for i in range(poly.OutlineCount()):
        trazos.append(poly.Outline(i))
        for h in range(poly.HoleCount(i)):
            trazos.append(poly.Hole(i, h))
    for cadena in trazos:
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(ancho)
        s.SetFilled(False)
        nuevo = pcbnew.SHAPE_POLY_SET()
        nuevo.NewOutline()
        previo = None
        for k in range(cadena.PointCount()):
            p = cadena.CPoint(k)
            q = (round(p.x / REJILLA_NM) * REJILLA_NM, round(p.y / REJILLA_NM) * REJILLA_NM)
            if q != previo:
                nuevo.Append(*q)
            previo = q
        s.SetPolyShape(nuevo)
        board.Add(s)
    return len(trazos)


def abrir(poly, r, pcbnew):
    """Apertura morfológica: lo que queda tras quitar las partes por las que no pasa un disco de radio r."""
    F = pcbnew.FromMM
    a = pcbnew.SHAPE_POLY_SET(poly)
    a.Deflate(F(r), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(ERROR_MEDIR))
    if a.OutlineCount():
        a.Inflate(F(r), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(ERROR_MEDIR))
    return a


def caja_mm(poly, pcbnew):
    b = poly.BBox()
    M = pcbnew.ToMM
    return M(b.GetLeft()), M(b.GetTop()), M(b.GetRight()), M(b.GetBottom())


def piezas(poly, pcbnew):
    """Cada contorno de poly como un SHAPE_POLY_SET propio, de mayor a menor área."""
    salida = []
    for i in range(poly.OutlineCount()):
        p = pcbnew.SHAPE_POLY_SET()
        p.AddOutline(poly.Outline(i))
        for h in range(poly.HoleCount(i)):
            p.AddHole(poly.Hole(i, h))
        salida.append(p)
    return sorted(salida, key=lambda p: -p.Area())


def aire_de(placa, pcbnew):
    """Aire alrededor y dentro de la placa: su caja engordada 25 mm (esquinas redondas) menos la placa."""
    F = pcbnew.FromMM
    marco = pcbnew.SHAPE_POLY_SET()
    b = placa.BBox()
    marco.NewOutline()
    for x, y in ((b.GetLeft(), b.GetTop()), (b.GetRight(), b.GetTop()), (b.GetRight(), b.GetBottom()),
                 (b.GetLeft(), b.GetBottom())):
        marco.Append(x, y)
    marco.Inflate(F(25), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(ERROR_MEDIR))
    marco.BooleanSubtract(placa)
    return marco


def quitado(poly, r, pcbnew):
    resto = pcbnew.SHAPE_POLY_SET(poly)
    resto.BooleanSubtract(abrir(poly, r, pcbnew))
    return resto


def buscar(prueba, lo=0.005, hi=10.0, paso=0.0025):
    """Mayor r de [lo, hi] con prueba(r) verdadera (prueba monótona: verdadera hasta un umbral)."""
    if not prueba(lo):
        return 0.0
    if prueba(hi):
        return hi
    while hi - lo > paso:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if prueba(m) else (lo, m)
    return lo


def medir(board, pcbnew):
    placa = contorno_de(board, pcbnew)
    M2 = 1e-12  # nm² → mm²
    x0, y0, x1, y1 = caja_mm(placa, pcbnew)
    huecos = sum(placa.HoleCount(i) for i in range(placa.OutlineCount()))
    res = {"caja": (x0, y0, x1, y1), "area": placa.Area() * M2, "contornos": placa.OutlineCount(), "huecos": huecos}
    # aire: mayor fresa que recorre todo el aire sin dejar nada
    aire = aire_de(placa, pcbnew)
    r_aire = buscar(lambda r: quitado(aire, r, pcbnew).Area() * M2 < RESTO_MM2)
    res["aire_min"] = 2 * r_aire if r_aire < 10.0 else None
    resto = quitado(aire, r_aire + 0.01, pcbnew)
    res["aire_donde"] = (caja_mm(piezas(resto, pcbnew)[0], pcbnew)
                         if res["aire_min"] is not None and resto.OutlineCount() else None)
    # cuellos: mayor disco que recorre la placa sin partirla
    n0 = abrir(placa, 0.005, pcbnew).OutlineCount()
    # no es monótono (una isla desaparece entera con un disco mayor que ella): se barre hacia arriba y se afina
    r_cuello, r = None, 0.1
    while r <= 10.0:
        if abrir(placa, r, pcbnew).OutlineCount() > n0:
            r_cuello = buscar(lambda q: abrir(placa, q, pcbnew).OutlineCount() <= n0, lo=r - 0.1, hi=r)
            break
        r += 0.1
    res["cuello"] = None
    if r_cuello:
        partido = abrir(placa, r_cuello + 0.01, pcbnew)
        partes = piezas(partido, pcbnew)
        sobra = pcbnew.SHAPE_POLY_SET(placa)
        sobra.BooleanSubtract(partido)
        cuello = piezas(sobra, pcbnew)[0] if sobra.OutlineCount() else None
        res["cuello"] = {"ancho": 2 * r_cuello, "caja": caja_mm(cuello, pcbnew) if cuello else None,
                         "partes": [(caja_mm(p, pcbnew), p.Area() * M2) for p in partes]}
    return res


def f(x, d=2):
    return f"{x:.{d}f}"


def caja_txt(c):
    return f"x {f(c[0])}…{f(c[2])}, y {f(c[1])}…{f(c[3])} ({f(c[2] - c[0])} × {f(c[3] - c[1])} mm)"


# ------------------------------------------------------------------ órdenes

def cargar(pcb):
    import pcbnew
    return pcbnew, pcbnew.LoadBoard(str(pcb))


def orden_ranura(args):
    puntos = camino(args.camino)
    if args.ancho <= 0:
        raise Fallo("--ancho debe ser positivo")
    origen = pcb_de(args.pcb)
    con_python_kicad(__file__)
    import pcbnew
    with tempfile.TemporaryDirectory(prefix="contorno_") as tmp:
        copia = Path(tmp) / origen.name
        shutil.copyfile(origen, copia)
        board = pcbnew.LoadBoard(str(copia))
        placa = contorno_de(board, pcbnew)
        antes = placa.Area() * 1e-12
        corte = recorrido(puntos, args.ancho, pcbnew, ERROR_MM)
        placa.BooleanSubtract(corte)
        if not placa.OutlineCount():
            raise Fallo("la ranura se lleva toda la placa")
        n = escribir_contorno(board, placa, pcbnew)
        pcbnew.SaveBoard(str(copia), board)
        destino = Path(args.salida).resolve()
        no_tfg(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(copia, destino)
    emitir([f"{destino}: ranura de {args.ancho:g} mm por {len(puntos)} puntos · quita {f(antes - placa.Area() * 1e-12)} mm²"
            f" · Edge.Cuts: {n} polígono(s), {placa.OutlineCount()} contorno(s)"])
    return 0


def orden_medir(args):
    origen = pcb_de(args.pcb)
    con_python_kicad(__file__)
    import pcbnew
    with tempfile.TemporaryDirectory(prefix="contorno_") as tmp:
        copia = Path(tmp) / origen.name
        shutil.copyfile(origen, copia)
        board = pcbnew.LoadBoard(str(copia))
        r = medir(board, pcbnew)
    lineas = [f"Contorno: {caja_txt(r['caja'])} · área {f(r['area'], 1)} mm² · {r['contornos']} contorno(s),"
              f" {r['huecos']} hueco(s)",
              (f"Aire más estrecho (ranura o radio interior): {f(r['aire_min'])} mm"
               + (f" en {caja_txt(r['aire_donde'])}" if r["aire_donde"] else "")) if r["aire_min"] is not None
              else "Aire más estrecho: ≥ 20 mm (sin ranuras ni esquinas interiores)"]
    c = r["cuello"]
    if c:
        lineas.append(f"Cuello más estrecho: {f(c['ancho'])} mm" + (f" en {caja_txt(c['caja'])}" if c["caja"] else ""))
        for i, (caja, area) in enumerate(c["partes"], 1):
            lineas.append(f"  parte {i}: {caja_txt(caja)} · {f(area, 1)} mm²")
    else:
        lineas.append("Cuellos: ninguno (la placa no se parte)")
    emitir(lineas, detalle=args.detalle)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("ranura", help="fresa una ranura en el contorno")
    a.add_argument("pcb", help=".kicad_pcb o carpeta del proyecto")
    a.add_argument("--camino", required=True, help="puntos x,y (mm) del centro de la fresa, separados por espacios")
    a.add_argument("--ancho", type=float, required=True, help="diámetro de la fresa = ancho de la ranura (mm)")
    a.add_argument("-o", "--salida", required=True, help=".kicad_pcb de destino")
    m = sub.add_parser("medir", help="mide el contorno")
    m.add_argument("pcb", help=".kicad_pcb o carpeta del proyecto")
    m.add_argument("--detalle", help="guarda la salida en este archivo")
    args = ap.parse_args()
    return orden_ranura(args) if args.orden == "ranura" else orden_medir(args)


if __name__ == "__main__":
    principal(main)
