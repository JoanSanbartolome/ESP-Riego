"""Pruebas de disparo de las reglas de SPEC-0041.

Uso (Python de KiCad): s41_disparo.py <carpeta con v2 y libraries> <carpeta de trabajo> [caso ...]
Cada caso copia v2 a <trabajo>/v2_<caso> (con libraries al lado), añade pistas, vías o serigrafía con pcbnew, pasa el
DRC de kicad-cli y compara los tipos de infracción (sin 'unconnected_items' ni 'track_dangling'/'via_dangling') con lo
esperado. La PCB de partida tiene DRC 0, así que lo que aparece lo provoca el caso.
"""
import json
import os
import shutil
import subprocess
import sys

import pcbnew

CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
IGNORA = {"unconnected_items", "track_dangling", "via_dangling"}
mm = pcbnew.FromMM

OUT1, IN1, VINP, SW, IS1 = "/Salidas/Canal1/OUT", "/IN1", "/Alimentacion/VIN_PROT", "/Alimentacion/U2_SW", "/Salidas/Canal1/IS_HS"
DP, DM, GND = "/MCU/USB_DP", "/MCU/USB_DM", "GND"
Q1G, BOOT = "/Alimentacion/Q1_G", "/Alimentacion/U2_BOOT"
Y = 126.0  # franja libre x 162–170, y 124,5–129


def par(red_a, ancho_a, red_b, ancho_b, hueco):
    """Dos pistas paralelas de 8 mm en F.Cu con `hueco` mm de cobre a cobre."""
    y2 = Y + ancho_a / 2 + hueco + ancho_b / 2
    return [("pista", red_a, ancho_a, "F.Cu", 162, Y, 170, Y), ("pista", red_b, ancho_b, "F.Cu", 162, y2, 170, y2)]


CASOS = {
    # FAB-03 / DEC-0008: Salidas 1 mm y excepción 0,6 mm
    "salidas_0.8": (par(OUT1, 1.2, IN1, 0.25, 0.8), {"clearance"}),
    "salidas_1.0": (par(OUT1, 1.2, IN1, 0.25, 1.0), set()),
    "salidas_C33_0.7": ([("junto_pad", "C33", "1", "izq", 0.7, IN1, 0.25)], set()),
    "salidas_C33_0.55": ([("junto_pad", "C33", "1", "izq", 0.55, IN1, 0.25)], {"clearance"}),
    "salidas_U7_0.65": ([("junto_pad", "U7", "11", "arr", 0.65, IN1, 0.25)], set()),
    "salidas_J4_0.8": ([("junto_pad", "J4", "1", "izq", 0.8, IN1, 0.25)], {"clearance"}),
    "salidas_J4_1.0": ([("junto_pad", "J4", "1", "izq", 1.0, IN1, 0.25)], set()),
    # Power_In 0,6 mm; SW 0,3 mm sin rebajar Power_In
    "powerin_0.5": (par(VINP, 2.0, IN1, 0.25, 0.5), {"clearance"}),
    "powerin_0.6": (par(VINP, 2.0, IN1, 0.25, 0.6), set()),
    # Redes de más de 30 V con Vc (VAL-0041-01-02): Q1_G, U2_SW y U2_BOOT a 0,6 mm
    "sw_0.5": (par(SW, 1.0, IN1, 0.25, 0.5), {"clearance"}),
    "sw_0.6": (par(SW, 1.0, IN1, 0.25, 0.6), set()),
    "q1g_0.5": (par(Q1G, 0.25, GND, 0.25, 0.5), {"clearance"}),
    "q1g_0.6": (par(Q1G, 0.25, GND, 0.25, 0.6), set()),
    "boot_0.5": (par(BOOT, 0.25, GND, 0.25, 0.5), {"clearance"}),
    "boot_0.6": (par(BOOT, 0.25, GND, 0.25, 0.6), set()),
    # Excepciones solo en los pads (VAL-0041-01-01). Geometría de VAL-0041-01 (s_disparo_val.py, s_zona_salidas.py,
    # s_pista_u1b.py): OUT1 que entra 0,2 mm en el patio de U7 y sigue 11 mm fuera, con GND paralela a 0,8 mm
    "exc_larga_U7": ([("pista", OUT1, 0.25, "F.Cu", 144.145 - 0.2, 86.495, 155.0, 86.495),
                      ("pista", GND, 0.25, "F.Cu", 148.0, 87.545, 155.0, 87.545)], {"clearance"}, None,
                     "rule 'Salidas: 1 mm' clearance 1.0000 mm; actual 0.8000 mm"),
    "exc_larga_U7_control": ([("pista", OUT1, 0.25, "F.Cu", 144.145 + 0.6, 86.495, 155.0, 86.495),
                              ("pista", GND, 0.25, "F.Cu", 148.0, 87.545, 155.0, 87.545)], {"clearance"}),
    # Plano GND que entra en el patio de U7 y pista OUT1 a ≈ 15 mm de U7: el relleno queda a ≥ 1,0 mm
    "zona_U7": ([("pista", OUT1, 0.25, "F.Cu", 148.5, 62.5, 153.5, 62.5),
                 ("zona", GND, "F.Cu", [(146, 60.6), (156, 60.6), (156, 66), (146.5, 66), (146.5, 84), (143.5, 84), (143.5, 66), (146, 66)])],
                set(), 1.0),
    "zona_U7_control": ([("pista", OUT1, 0.25, "F.Cu", 148.5, 62.5, 153.5, 62.5),
                         ("zona", GND, "F.Cu", [(146, 60.6), (156, 60.6), (156, 66), (146, 66)])], set(), 1.0),
    # Pista VIN_PROT de 0,5 mm que sale del pad 1 de U1 hacia la izquierda, fuera del patio (x < 186,325):
    # con una pista GND paralela a 0,2 mm fuera del patio, error; con un plano GND que entra en el patio, relleno a ≥ 0,6
    "pista_U1_gnd_0.2": ([("pista", VINP, 0.5, "F.Cu", 187.04, 116.25, 181.0, 116.25),
                          ("pista", GND, 0.25, "F.Cu", 181.0, 116.825, 185.5, 116.825)], {"clearance"}),
    "zona_U1": ([("pista", VINP, 0.5, "F.Cu", 187.04, 116.25, 181.0, 116.25),
                 ("zona", GND, "F.Cu", [(180.0, 113.0), (188.0, 113.0), (188.0, 121.0), (180.0, 121.0)])], set(), 0.6),
    # USB junto a un pad de J2 (A8, SBU1) a 0,3 mm: exento
    "usb_pad_J2_0.3": ([("junto_pad", "J2", "A8", "der", 0.3, DP, 0.25)], set()),
    "sw_vinprot_0.45": (par(SW, 1.0, VINP, 2.0, 0.45), {"clearance"}),
    # IS_HS 0,6 mm
    "is_hs_0.5": (par(IS1, 0.25, IN1, 0.25, 0.5), {"clearance"}),
    "is_hs_0.6": (par(IS1, 0.25, IN1, 0.25, 0.6), set()),
    # USB 0,5 mm a otras redes y 0,2 mm dentro del par
    "usb_0.4": (par(DP, 0.25, IN1, 0.25, 0.4), {"clearance"}),
    "usb_0.5": (par(DP, 0.25, IN1, 0.25, 0.5), set()),
    "usb_par_0.2": (par(DP, 0.25, DM, 0.25, 0.2), set()),
    # H1–H4: Ø 8 mm sin cobre de otras redes (pad de Ø 6,4 en (104, 156))
    "h4_0.7": ([("pista", IN1, 0.25, "F.Cu", 104 + 3.2 + 0.7 + 0.125, 155.9, 104 + 3.2 + 0.7 + 0.125, 156.1)], {"clearance"}),
    "h4_0.8": ([("pista", IN1, 0.25, "F.Cu", 104 + 3.2 + 0.8 + 0.125, 155.9, 104 + 3.2 + 0.8 + 0.125, 156.1)], set()),
    # Áreas de regla
    "isla_via": ([("via", GND, 0.6, 0.3, 106.3, 137.5)], {"items_not_allowed"}),
    "puente_via": ([("via", GND, 0.6, 0.3, 101.5, 143.0)], {"items_not_allowed"}),
    "puente_via_146.0": ([("via", GND, 0.6, 0.3, 101.5, 146.0)], {"items_not_allowed"}),
    "bajo_puente_via_147.0": ([("via", GND, 0.6, 0.3, 101.5, 147.0)], set()),
    "puente_pista_FB": ([("pista", GND, 0.25, "F.Cu", 101.0, 141.0, 101.0, 145.0), ("pista", GND, 0.25, "B.Cu", 102.0, 141.0, 102.0, 145.0)], set()),
    "antena_pista_F": ([("pista", GND, 0.25, "F.Cu", 102.0, 90.0, 104.0, 90.0)], {"items_not_allowed"}),
    "antena_pista_B": ([("pista", GND, 0.25, "B.Cu", 102.0, 90.0, 104.0, 90.0)], {"items_not_allowed"}),
    "antena_via": ([("via", GND, 0.6, 0.3, 103.0, 75.0)], {"items_not_allowed"}),
    # Lo mismo sin la zona prohibida de la huella de U5: queda solo el área de regla «Antena U5» de la PCB
    "antena_via_sin_huella": ([("sin_keepout", "U5"), ("via", GND, 0.6, 0.3, 103.0, 75.0)], {"items_not_allowed"}),
    "antena_pista_B_sin_huella": ([("sin_keepout", "U5"), ("pista", GND, 0.25, "B.Cu", 102.0, 90.0, 104.0, 90.0)], {"items_not_allowed"}),
    # Excepción de Power_In en el patio de U1: pista de VIN_PROT que entra al pad 2, a 0,25 mm del pad 3 (B_GATE)
    "powerin_U1_0.25": ([("pista", VINP, 0.25, "F.Cu", 185.0, 116.75, 187.04, 116.75)], set()),
    # La misma pista a 0,25 mm de un pad fuera de U1 y U2: R8 (U2_FB)
    "powerin_R8_0.25": ([("junto_pad", "R8", "1", "izq", 0.25, VINP, 0.25)], {"clearance"}),
    # Serigrafía: al ras del borde exterior sí; junto a la ranura de la isla, no
    "silk_J2_borde": ([("silk", "J2", 99.6, 124.0, 100.6, 124.0, 0.12)], set()),
    "silk_J2_ranura": ([("silk", "J2", 104.0, 127.29, 106.0, 127.29, 0.12)], {"silk_edge_clearance"}),
    # Anillo de pads THT de componentes (JLCPCB 0,18): pad 1 de J3 de 1,7 a 1,3 mm (taladro 1,0 → anillo 0,15)
    "anillo_J3_0.15": ([("pad_tam", "J3", "1", 1.3)], {"annular_width"}),
    "anillo_J3_0.2": ([("pad_tam", "J3", "1", 1.4)], set()),
    # Reglas del tablero (FAB-02)
    "fab02_pista_0.15": ([("pista", IN1, 0.15, "F.Cu", 162, Y, 170, Y)], {"track_width"}),
    "fab02_via_0.5_0.25": ([("via", GND, 0.5, 0.25, 166.0, Y)], {"via_diameter", "drill_out_of_range", "annular_width"}),
    "fab02_borde_0.4": ([("pista", IN1, 0.25, "F.Cu", 200 - 0.4 - 0.125, 100.0, 200 - 0.4 - 0.125, 102.0)], {"copper_edge_clearance"}),
    # Informativo: el DRC no mide el ancho de la clase (lo mide restricciones.py)
    "salidas_ancho_0.5": ([("pista", OUT1, 0.5, "F.Cu", 162, Y, 170, Y)], set()),
}


def poner(b, item):
    tipo = item[0]
    if tipo == "pista":
        _, red, ancho, capa, x1, y1, x2, y2 = item
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(ancho))
        t.SetLayer(b.GetLayerID(capa))
        t.SetNet(b.FindNet(red))
        b.Add(t)
    elif tipo == "via":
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
    elif tipo == "silk":
        _, ref, x1, y1, x2, y2, ancho = item
        fp = b.FindFootprintByReference(ref)
        s = pcbnew.PCB_SHAPE(fp)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        s.SetWidth(mm(ancho))
        s.SetLayer(pcbnew.F_SilkS)
        fp.Add(s)
    elif tipo == "zona":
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
        return f"zona {red} rellenada"
    elif tipo == "pad_tam":
        _, ref, num, tam = item
        pad = [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num][0]
        try:
            pad.SetSize(pcbnew.VECTOR2I(mm(tam), mm(tam)))
        except TypeError:
            pad.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(tam), mm(tam)))
        return f"pad {ref}.{num} de {tam} mm"
    elif tipo == "sin_keepout":
        fp = b.FindFootprintByReference(item[1])
        for z in list(fp.Zones()):
            fp.Remove(z)
        return f"sin la zona prohibida de la huella de {item[1]}"
    elif tipo == "junto_pad":
        _, ref, num, lado, hueco, red, ancho = item
        pad = [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num and p.IsOnLayer(pcbnew.F_Cu)][0]
        bb = pad.GetBoundingBox()
        l, r, t, bo = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom()))
        cx, cy, h = (l + r) / 2, (t + bo) / 2, 0.15
        d = hueco + ancho / 2
        seg = {"izq": (l - d, cy - h, l - d, cy + h), "der": (r + d, cy - h, r + d, cy + h),
               "arr": (cx - h, t - d, cx + h, t - d), "aba": (cx - h, bo + d, cx + h, bo + d)}[lado]
        poner(b, ("pista", red, ancho, "F.Cu") + seg)
        return f"pad {ref}.{num} [{pad.GetNetname()}] caja {l:.3f},{t:.3f}–{r:.3f},{bo:.3f}"
    return ""


def hueco(b):
    """Hueco entre la primera pista del caso y el relleno de la zona añadida (búsqueda binaria, 0,005 mm)."""
    pista = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T][0]
    zona = [z for z in b.Zones() if not z.GetIsRuleArea()][-1]
    capa = pista.GetLayer()
    relleno = zona.GetFilledPolysList(capa)
    lo, hi = 0.0, 3.0
    while hi - lo > 0.005:
        d = (lo + hi) / 2
        s = pcbnew.SHAPE_POLY_SET()
        pista.TransformShapeToPolygon(s, capa, mm(d), mm(0.002), pcbnew.ERROR_INSIDE)
        s.BooleanIntersection(relleno)
        if s.Area() > 1e6:     # > 0,000001 mm²
            hi = d
        else:
            lo = d
    return round(lo, 3)


def main():
    origen, trabajo = sys.argv[1], sys.argv[2]
    casos = sys.argv[3:] or list(CASOS)
    os.makedirs(trabajo, exist_ok=True)
    if not os.path.isdir(os.path.join(trabajo, "libraries")):
        shutil.copytree(os.path.join(origen, "libraries"), os.path.join(trabajo, "libraries"))
    fallos = 0
    for caso in casos:
        items, esperado = CASOS[caso][:2]
        minimo = CASOS[caso][2] if len(CASOS[caso]) > 2 else None
        regla = CASOS[caso][3] if len(CASOS[caso]) > 3 else None
        dest = os.path.join(trabajo, f"v2_{caso}")
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(os.path.join(origen, "v2"), dest)
        pcb = os.path.join(dest, "esp-riego.kicad_pcb")
        b = pcbnew.LoadBoard(pcb)
        notas = [n for n in (poner(b, i) for i in items) if n]
        medido = hueco(b) if minimo is not None else None
        b.Save(pcb)
        inf = os.path.join(dest, "drc.json")
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", "-o", inf, pcb], capture_output=True)
        # Cambiar una huella (serigrafía, zona prohibida) da lib_footprint_mismatch: es efecto de la prueba
        ignora = IGNORA | ({"lib_footprint_mismatch"} if any(i[0] in ("silk", "sin_keepout", "pad_tam") for i in items) else set())
        # Una zona de prueba sin rutar da avisos de relleno (radios, cobre aislado) que no son de separación
        ignora |= {"starved_thermal", "isolated_copper"} if any(i[0] == "zona" for i in items) else set()
        # Al guardar, pcbnew reasigna la red de una pista que toca un pad: se comprueba que la prueba no lo hace
        redes = [i[1] for i in items if i[0] == "pista"] + [i[5] for i in items if i[0] == "junto_pad"]
        guardadas = [tr.GetNetname() for tr in pcbnew.LoadBoard(pcb).GetTracks() if tr.Type() == pcbnew.PCB_TRACE_T]
        if sorted(redes) != sorted(guardadas):
            notas.append(f"RED CAMBIADA AL GUARDAR: {guardadas}")
        vs = [v for v in json.load(open(inf, encoding="utf-8"))["violations"] if v["type"] not in ignora]
        tipos = {v["type"] for v in vs}
        ok = tipos == esperado and (minimo is None or medido >= minimo - 0.005) and not any("RED CAMBIADA" in n for n in notas)             and (regla is None or any(regla in v["description"] for v in vs))
        if regla:
            notas.append(f"se pide la infracción «{regla}»")
        if minimo is not None:
            notas.append(f"hueco pista–relleno {medido} mm (mín. {minimo})")
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} {caso:<22} esperado {sorted(esperado) or '—'} · obtenido {sorted(tipos) or '—'}"
              + (f" · {'; '.join(notas)}" if notas else ""))
        for v in vs:
            print("        ", v["type"], "|", v["description"], "|", " || ".join(i["description"] for i in v["items"]))
    print(f"{len(casos)} casos · fallan {fallos}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
