"""Geometría de pistas octilineales en nm enteros, sin pcbnew: la usa el generador de `rutado.py` (DEC-0037).

Forma de `docs/diseno/guia-rutado.md` §1: tramos a 0°, 45°, 90° o 135° (F1); giros de 45° (F2), y los de 90° se
achaflanan con un tramo a 45° de ≥ Lmin = max(1,5·W; 0,5 mm) (F3); vértices en la rejilla (F7); pares con giros
concéntricos (F8). Las direcciones son vectores enteros (sx, sy) con sx, sy ∈ {−1, 0, 1}; y crece hacia abajo.
"""
import math

DIRS = {"E": (1, 0), "O": (-1, 0), "W": (-1, 0), "N": (0, -1), "S": (0, 1),
        "NE": (1, -1), "NO": (-1, -1), "NW": (-1, -1), "SE": (1, 1), "SO": (-1, 1), "SW": (-1, 1)}


class ErrorForma(Exception):
    """El trazado pedido no cumple la forma: el mensaje dice dónde y qué hacer."""


def mm(v):
    return v / 1e6


def nm(v):
    return int(round(float(v) * 1_000_000))


def sgn(v):
    return (v > 0) - (v < 0)


def direccion(a, b):
    """Dirección octilineal de a → b, o None si el tramo no es octilineal (o es nulo)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == 0 and dy == 0:
        return None
    if dx == 0 or dy == 0 or abs(dx) == abs(dy):
        return (sgn(dx), sgn(dy))
    return None


def giro(d1, d2):
    """Giro (°) entre dos direcciones octilineales: 0, 45, 90, 135 o 180."""
    a1, a2 = math.atan2(d1[1], d1[0]), math.atan2(d2[1], d2[0])
    g = abs(math.degrees(a2 - a1)) % 360
    return round(min(g, 360 - g))


def largo(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def longitud(puntos):
    return sum(largo(a, b) for a, b in zip(puntos, puntos[1:]))


def arriba(v, g):
    """Redondea hacia arriba al múltiplo de g (v ≥ 0, nm)."""
    return int(math.ceil(v / g - 1e-9)) * g


def limpiar(puntos):
    """Quita puntos repetidos y los intermedios de tramos colineales (misma dirección)."""
    res = []
    for p in puntos:
        if res and res[-1] == p:
            continue
        res.append(p)
    i = 1
    while i < len(res) - 1:
        d1, d2 = direccion(res[i - 1], res[i]), direccion(res[i], res[i + 1])
        if d1 is not None and d1 == d2:
            del res[i]
        else:
            i += 1
    return res


def opciones(a, b):
    """Las dos formas de unir a y b con un tramo recto (0°/90°) y uno a 45°: [(intermedio o None, d1, d2)]."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = direccion(a, b)
    if d is not None:
        return [(None, d, d)]
    adx, ady = abs(dx), abs(dy)
    diag = (sgn(dx), sgn(dy))
    if adx > ady:
        recto, r = (sgn(dx), 0), (sgn(dx) * (adx - ady), 0)
        m = min(adx, ady)
    else:
        recto, r = (0, sgn(dy)), (0, sgn(dy) * (ady - adx))
        m = min(adx, ady)
    p_recto = (a[0] + r[0], a[1] + r[1])                       # recto primero
    p_diag = (a[0] + diag[0] * m, a[1] + diag[1] * m)          # diagonal primero
    return [(p_recto, recto, diag), (p_diag, diag, recto)]


def unir(puntos, salida=None, llegada=None, modos=None):
    """Polilínea octilineal por los puntos dados. Entre dos puntos que no están en una octilineal se mete un
    vértice (recto + 45°); se elige el orden que gira menos respecto al tramo anterior (o `salida`) y al siguiente
    (o `llegada`). `modos[i]` ∈ {None, "recto", "diagonal"} fuerza el orden del tramo i → i+1."""
    modos = modos or [None] * len(puntos)
    res = [puntos[0]]
    din = salida
    for i in range(len(puntos) - 1):
        a, b = puntos[i], puntos[i + 1]
        ops = opciones(a, b)
        if len(ops) == 2:
            if modos[i] == "recto":
                ops = ops[:1]
            elif modos[i] == "diagonal":
                ops = ops[1:]
            else:
                if i + 2 < len(puntos):
                    dsig = direccion(b, puntos[i + 2])
                else:
                    dsig = llegada
                def coste(o):
                    c = giro(din, o[1]) if din else 0
                    c += giro(o[2], dsig) if dsig else 0
                    return (c, 0 if o is ops[0] else 1)
                ops = [min(ops, key=coste)]
        p, d1, d2 = ops[0]
        if p is not None:
            res.append(p)
        res.append(b)
        din = d2
    return limpiar(res)


def achaflanar(puntos, lmin, g, fijos=(), chaflan=None, por_vertice=None):
    """Cambia cada giro de 90° por dos de 45° con un tramo a 45° de ≥ max(lmin, chaflan), con los vértices en la
    rejilla g. Los vértices de `fijos` (centros de pad o de vía) no se tocan; `por_vertice` da otro largo de chaflán
    para un vértice. Error si queda un giro de más de 90°."""
    lc0 = max(lmin, chaflan or 0)
    res = [puntos[0]]
    for i in range(1, len(puntos) - 1):
        a, v, b = res[-1], puntos[i], puntos[i + 1]
        d1, d2 = direccion(a, v), direccion(v, b)
        if d1 is None or d2 is None:
            raise ErrorForma(f"tramo no octilineal junto a ({mm(v[0]):.4f}; {mm(v[1]):.4f})")
        gi = giro(d1, d2)
        if v in fijos or gi <= 45:
            res.append(v)
            continue
        lc = max(lc0, (por_vertice or {}).get(v, 0))
        if gi > 90:
            raise ErrorForma(f"giro de {gi}° en ({mm(v[0]):.4f}; {mm(v[1]):.4f}): añade un punto de paso")
        if d1[0] == 0 or d1[1] == 0:          # recto → recto: corte k·g en cada tramo, chaflán k·g·√2
            k = arriba(lc / math.sqrt(2), g)
            p1 = (v[0] - d1[0] * k, v[1] - d1[1] * k)
            p2 = (v[0] + d2[0] * k, v[1] + d2[1] * k)
        else:                                  # 45° → 45°: corte (k·g, k·g), chaflán recto de 2·k·g
            k = arriba(lc / 2, g)
            p1 = (v[0] - d1[0] * k, v[1] - d1[1] * k)
            p2 = (v[0] + d2[0] * k, v[1] + d2[1] * k)
        if direccion(a, p1) != d1 or direccion(p2, b) != d2:
            raise ErrorForma(f"no cabe el chaflán en ({mm(v[0]):.4f}; {mm(v[1]):.4f}): tramos demasiado cortos")
        res += [p1, p2]
    res.append(puntos[-1])
    return limpiar(res)


def tramos(puntos):
    """[(inicio, fin, dirección, longitud)] de la polilínea, con los colineales juntos."""
    p = limpiar(puntos)
    return [(a, b, direccion(a, b), largo(a, b)) for a, b in zip(p, p[1:])]


def cortos(puntos, lmin, fijos=()):
    """Tramos entre dos giros más cortos que lmin (F3): [(inicio, fin, longitud)]. Un tramo que acaba en un punto
    de `fijos` (centro de pad o de vía) o en un extremo no está entre dos giros."""
    t = tramos(puntos)
    return [(a, b, L) for i, (a, b, _, L) in enumerate(t)
            if 0 < i < len(t) - 1 and a not in fijos and b not in fijos and L < lmin - 1000]


def _recta(p, d, desp, diag):
    """Recta paralela a d por p, desplazada a la izquierda del sentido de d (desp > 0) o a la derecha, como
    (d, c). Recta 0°/90°: c es la coordenada fija y se desplaza |desp|. Recta a 45°: c = x − d0·d1·y, y se
    desplaza diag (múltiplo de la rejilla), es decir, diag/√2 en perpendicular."""
    if d[0] == 0 or d[1] == 0:
        n = (d[1], -d[0])                      # normal a la izquierda (y crece hacia abajo)
        q = (p[0] + n[0] * desp, p[1] + n[1] * desp)
        return d, (q[0] if d[0] == 0 else q[1])
    s = d[0] * d[1]
    # a + e·n/√2, con n = (d1, −d0): c cambia en √2·d1·e; con |e| = diag/√2, en d1·diag
    return d, p[0] - s * p[1] + sgn(desp) * d[1] * diag


def _corte(r1, r2):
    (d1, c1), (d2, c2) = r1, r2
    def ec(d, c):        # a·x + b·y = c
        if d[0] == 0:
            return 1, 0, c
        if d[1] == 0:
            return 0, 1, c
        s = d[0] * d[1]
        return 1, -s, c
    a1, b1, e1 = ec(d1, c1)
    a2, b2, e2 = ec(d2, c2)
    det = a1 * b2 - a2 * b1
    if det == 0:
        raise ErrorForma("dos tramos paralelos seguidos en la guía del par")
    return (round((e1 * b2 - e2 * b1) / det), round((a1 * e2 - a2 * e1) / det))


def lado_interior(d1, d2):
    """+1 si el giro d1 → d2 es a la izquierda (el interior queda a la izquierda), −1 si es a la derecha."""
    return 1 if d1[0] * d2[1] - d1[1] * d2[0] < 0 else -1


def desplazar(puntos, paso, lado, g):
    """Pista paralela a la polilínea a `paso` (nm) a la izquierda (lado = +1) o a la derecha (−1), con giros
    concéntricos (F8). En los tramos a 45° el desplazamiento se redondea arriba para que los vértices caigan en la
    rejilla g: la separación allí es arriba(paso·√2, g)/√2 (0,5 → 0,5127 mm con g = 0,025). La guía empieza y
    acaba en tramos rectos."""
    t = tramos(puntos)
    if t[0][2][0] * t[0][2][1] != 0 or t[-1][2][0] * t[-1][2][1] != 0:
        raise ErrorForma("la guía del par empieza y acaba en un tramo recto (0° o 90°)")
    diag = arriba(paso * math.sqrt(2), g)
    rectas = [_recta(a, d, lado * paso, diag) for a, _, d, _ in t]
    a0, _, d0, _ = t[0]
    _, b1, d1, _ = t[-1]
    res = [(a0[0] + d0[1] * paso * lado, a0[1] - d0[0] * paso * lado)]
    res += [_corte(r1, r2) for r1, r2 in zip(rectas, rectas[1:])]
    res.append((b1[0] + d1[1] * paso * lado, b1[1] - d1[0] * paso * lado))
    for (a, b), (_, _, d, _) in zip(zip(res, res[1:]), t):
        if direccion(a, b) != d:
            raise ErrorForma(f"la paralela del par no sigue a la guía en ({mm(a[0]):.4f}; {mm(a[1]):.4f}): "
                             "tramo de la guía demasiado corto para el paso")
    return res


def serpentina(puntos, inicio, ondas, altura, meseta, hueco, lado, chaflan=0):
    """Mete `ondas` ondas en el tramo recto que contiene `inicio`, desde ese punto y en el sentido de la polilínea,
    hacia la izquierda (lado = +1) o la derecha (−1), con `hueco` entre ondas y una `meseta` arriba.
    Sin `chaflan`: trapecio con subida y bajada a 45° de `altura`; alarga 2·altura·(√2 − 1) por onda.
    Con `chaflan` k: patas perpendiculares de altura − 2k entre chaflanes a 45° de k·√2; alarga 2·altura − 4k·(2 − √2)."""
    for i, (a, b) in enumerate(zip(puntos, puntos[1:])):
        d = direccion(a, b)
        if d is None or d[0] * d[1] != 0:
            continue
        en = (inicio[0] - a[0]) * d[0] + (inicio[1] - a[1]) * d[1]
        fuera = (inicio[0] - a[0]) * d[1] - (inicio[1] - a[1]) * d[0]
        L = largo(a, b)
        if fuera != 0 or en < 0 or en > L:
            continue
        n = (d[1] * lado, -d[0] * lado)
        k = chaflan or altura
        if chaflan and altura - 2 * k <= 0:
            raise ErrorForma("serpentina: la altura tiene que pasar de dos chaflanes")
        avance = 2 * k + meseta + (2 * k if chaflan else 0)
        ocupa = ondas * avance + (ondas - 1) * hueco
        if en + ocupa > L:
            raise ErrorForma(f"la serpentina ({mm(ocupa):.3f} mm) no cabe en el tramo de {mm(L):.3f} mm")

        def paso(p, a_, b_):
            return (p[0] + d[0] * a_ + n[0] * b_, p[1] + d[1] * a_ + n[1] * b_)
        nuevos, p = [], inicio
        for j in range(ondas):
            if j:
                p = paso(p, hueco, 0)
            nuevos.append(p)
            if chaflan:
                for a_, b_ in ((k, k), (0, altura - 2 * k), (k, k), (meseta, 0), (k, -k), (0, -(altura - 2 * k)), (k, -k)):
                    p = paso(p, a_, b_)
                    nuevos.append(p)
            else:
                for a_, b_ in ((altura, altura), (meseta, 0), (altura, -altura)):
                    p = paso(p, a_, b_)
                    nuevos.append(p)
        return limpiar(puntos[:i + 1] + nuevos + puntos[i + 1:])
    raise ErrorForma(f"({mm(inicio[0]):.4f}; {mm(inicio[1]):.4f}) no está en un tramo recto de la pista")


def alargue(altura, chaflan=0):
    """Longitud que añade una onda de la serpentina (nm)."""
    if chaflan:
        return 2 * altura - 4 * chaflan * (2 - math.sqrt(2))
    return 2 * altura * (math.sqrt(2) - 1)
