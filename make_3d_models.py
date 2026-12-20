#!/usr/bin/env python3
"""Erzeugt einfache 3D-Modelle (STEP, mit Farben) fuer alle Bauteile der Platine.
Geometrie wird in Platinenkoordinaten aufgebaut, dann auf den Footprint-Mittelpunkt
verschoben und in Y gespiegelt (KiCad-3D-Konvention: Modell-Y = -Footprint-Y).
Ausgabe: models3d/m_<REF>.step
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cadquery as cq
import esp32_board as m

OUT = HERE / "models3d"
OUT.mkdir(exist_ok=True)

# Farben
PCB_BLUE = (0.09, 0.20, 0.36)
PCB_GREEN = (0.10, 0.38, 0.20)
BLACK = (0.06, 0.06, 0.06)
DARK = (0.13, 0.13, 0.15)
SILVER = (0.72, 0.74, 0.76)
GOLD = (0.83, 0.68, 0.22)
ELKO = (0.10, 0.22, 0.45)
RES = (0.78, 0.68, 0.46)
RED = (0.72, 0.12, 0.10)
BLUE = (0.12, 0.30, 0.72)
GLASS = (0.02, 0.02, 0.04)
CHIP = (0.10, 0.10, 0.10)


def box(x0, y0, z0, x1, y1, z1):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    if z1 < z0:
        z0, z1 = z1, z0
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl(p0, p1, r):
    v0, v1 = cq.Vector(*p0), cq.Vector(*p1)
    d = v1 - v0
    L = d.Length
    return cq.Solid.makeCylinder(r, L, v0, d.normalized())


def cyl_z(cx, cy, z0, z1, r):
    return cyl((cx, cy, z0), (cx, cy, z1), r)


def centroid(ref):
    ps = [p for p in m.PADS if p.ref == ref]
    return (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps))


def export(ref, items):
    """items: liste (shape, rgb).  Fuer B.Cu-Footprints (Module J1..J5) wird z gespiegelt:
    KiCad klappt Modelle von Footprints auf der Rueckseite ueber die Platinenebene."""
    cx, cy = centroid(ref)
    assy = cq.Assembly(name=ref)
    for i, (sh, col) in enumerate(items):
        sh2 = sh.translate((-cx, -cy, 0))
        if ref in m.MODS:
            # B.Cu-Footprint: KiCad spiegelt NUR z (Modell +z erscheint unter der Platine)
            sh2 = sh2.mirror("XY")
        else:
            # F.Cu-Footprint: KiCad spiegelt y (Modell-Y = -Footprint-Y)
            sh2 = sh2.mirror("XZ")
        assy.add(sh2, name=f"{ref}_{i}", color=cq.Color(*col))
    path = OUT / f"m_{ref}.step"
    assy.save(str(path))
    return path


def pads_cyl(ref, z0, z1, r=0.55):
    """kleine silberne Pin-Stummel an allen Pads eines Footprints"""
    out = []
    for p in m.PADS:
        if p.ref == ref and not p.npth:
            out.append((cyl_z(p.x, p.y, z0, z1, r), SILVER))
    return out


# --------------------------------------------------------------------------- #
def model_U1():
    its = []
    # 2x 1x19 Buchsenleisten
    for xc in (m.U1_COL_L, m.U1_COL_R):
        its.append((box(xc - 1.25, 0.82, 0.0, xc + 1.25, 49.08, 8.5), BLACK))
    # DevKit-Platine
    its.append((box(m.U1_XL, m.U1_YB, 8.5, m.U1_XL + 27.94, m.U1_YB + 48.26, 10.1), PCB_BLUE))
    # WROOM-32E (18 x 25.5 x 3.1), Antenne ragt 6.04 mm ueber die Platinenkante
    y_top = m.U1_YB + 48.26 + 6.04
    its.append((box(9.47, y_top - 25.5, 10.1, 27.47, y_top, 13.2), DARK))
    its.append((box(10.6, y_top - 25.0, 13.2, 26.3, y_top - 8.5, 13.5), SILVER))  # Schirmblech
    # USB-C-Buchse an der unteren Kante (Mitte x = 18.47)
    its.append((box(14.0, m.U1_YB - 1.3, 8.5, 23.0, m.U1_YB + 3.0, 11.7), SILVER))
    its.append((box(15.2, m.U1_YB - 1.35, 9.4, 21.8, m.U1_YB - 1.2, 10.8), DARK))
    # EN/BOOT-Taster
    its.append((box(26.2, 4.0, 10.1, 29.4, 6.6, 11.6), SILVER))
    its.append((box(26.6, 4.3, 11.6, 29.0, 6.3, 12.2), DARK))
    its.append((box(26.2, 7.6, 10.1, 29.4, 10.2, 11.6), SILVER))
    its.append((box(26.6, 7.9, 11.6, 29.0, 9.9, 12.2), DARK))
    # CP2102 + Kleinteile
    its.append((box(21.0, 5.0, 10.1, 25.0, 9.0, 11.0), CHIP))
    its.append((box(9.5, 9.0, 10.1, 16.0, 14.0, 12.0), SILVER))
    export("U1", its)


def model_J8():
    its = []
    x0, x1 = m.J8_X0, m.J8_X0 + 28.7
    y0, y1 = m.J8_Y0, m.J8_Y0 + 27.8
    # 1x4 Buchsenleiste
    its.append((box(m.J8_XC - 6.0, m.J8_PIN_Y - 1.25, 0.0, m.J8_XC + 6.0, m.J8_PIN_Y + 1.25, 8.5), BLACK))
    # OLED-Platine
    its.append((box(x0, y0, 8.5, x1, y1, 10.1), PCB_BLUE))
    # Glas / Display
    its.append((box(x0 + 1.35, y0 + 8.5, 10.1, x0 + 27.35, y0 + 23.5, 11.6), GLASS))
    its.append((box(x0 + 1.35, y0 + 3.0, 10.1, x0 + 27.35, y0 + 7.6, 10.25), GOLD))   # Flexkabel
    its.append((box(x0 + 2.6, y0 + 9.6, 11.6, x0 + 26.1, y0 + 22.4, 11.75), DARK))
    export("J8", its)


def model_button(ref):
    ps = [p for p in m.PADS if p.ref == ref]
    xs = [p.x for p in ps]; ys = [p.y for p in ps]
    xc = (min(xs) + max(xs)) / 2
    yc = (min(ys) + max(ys)) / 2
    its = [
        (box(xc - 3.0, yc - 3.0, 0.8, xc + 3.0, yc + 3.0, 4.2), BLACK),
        (cyl_z(xc, yc, 4.2, 5.9, 1.75), DARK),
        (box(xc - 2.6, yc - 3.4, 0.0, xc - 2.0, yc + 3.4, 0.8), SILVER),
        (box(xc + 2.0, yc - 3.4, 0.0, xc + 2.6, yc + 3.4, 0.8), SILVER),
    ]
    export(ref, its)


def model_elko(ref):
    ps = [p for p in m.PADS if p.ref == ref]
    xc = sum(p.x for p in ps) / 2
    yc = sum(p.y for p in ps) / 2
    its = [
        (cyl_z(xc, yc, 1.0, 12.6, 4.0), ELKO),
        (cyl_z(xc, yc, 12.6, 12.9, 3.2), SILVER),
        (cyl_z(xc, yc, 12.9, 13.0, 1.2), DARK),
    ]
    # Polaritaetsstreifen an Minus-Seite (Pad 2)
    p2 = next(p for p in ps if p.pin == "2")
    dx, dy = p2.x - xc, p2.y - yc
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    its.append((cyl((xc + ux * 3.75, yc + uy * 3.75, 1.0), (xc + ux * 3.75, yc + uy * 3.75, 12.8), 0.45),
                (0.75, 0.78, 0.85)))
    export(ref, its)


def model_res(ref):
    ps = [p for p in m.PADS if p.ref == ref]
    xc = sum(p.x for p in ps) / 2
    yc = sum(p.y for p in ps) / 2
    its = [
        (cyl_z(xc, yc, 1.2, 7.6, 1.25), RES),
        (cyl_z(xc, yc, 1.0, 1.25, 1.3), RES),
    ]
    for p in ps:
        its.append((cyl((p.x, p.y, 0.2), (xc, yc, 1.6), 0.28), SILVER))
    export(ref, its)


def model_SW4():
    x0, y0, x1, y1 = m.SW4_BODY
    yc = m.SW4_Y
    its = [
        (box(x0, y0, 1.6, x1, y1, 11.2), SILVER),
        (box(x0 + 0.4, y0 + 0.4, 11.2, x1 - 0.4, y1 - 0.4, 11.5), DARK),
        (cyl_z(81.0, yc, 11.2, 15.0, 2.9), SILVER),
        (cyl_z(81.0, yc, 15.0, 15.6, 3.4), SILVER),
        # Kipphebel
        (cyl((81.0, yc, 15.4), (81.0, yc - 1.9, 23.0), 1.5), SILVER),
        (cyl((81.0, yc - 1.75, 22.3), (81.0, yc - 2.05, 24.3), 1.75), SILVER),
    ]
    for p in m.PADS:
        if p.ref == "SW4":
            its.append((box(p.x - 0.45, p.y - 0.65, -0.6, p.x + 0.45, p.y + 0.65, 1.6), SILVER))
    export("SW4", its)


def model_PD1():
    x0, y0 = m.PD1_X0, m.PD1_Y0
    x1, y1 = x0 + m.PD1_W, y0 + m.PD1_H
    yc = m.PD1_YC
    its = [
        (box(x0, y0, 2.8, x1, y1, 4.4), PCB_BLUE),
        # Schraubklemme (blau) mit 2 Schrauben
        (box(x0 + 0.2, y0 + 0.3, 4.4, x0 + 10.4, y1 - 0.3, 14.2), BLUE),
        (cyl_z(m.PD1_PAD_X, yc - 2.54, 14.2, 14.8, 1.7), SILVER),
        (cyl_z(m.PD1_PAD_X, yc + 2.54, 14.2, 14.8, 1.7), SILVER),
        # USB-C-Buchse an der rechten Kante
        (box(x1 - 9.0, yc - 4.6, 4.4, x1 + 1.0, yc + 4.6, 7.8), SILVER),
        (box(x1 - 8.6, yc - 4.2, 5.0, x1 + 1.05, yc + 4.2, 7.2), DARK),
        # DIP-Schalter (rot)
        (box(x0 + 11.5, yc - 2.3, 4.4, x0 + 21.0, yc + 2.3, 6.6), RED),
        (box(x0 + 12.3, yc - 1.6, 6.6, x0 + 14.5, yc + 1.6, 7.4), SILVER),
        (box(x0 + 15.0, yc - 1.6, 6.6, x0 + 17.2, yc + 1.6, 7.4), SILVER),
        (box(x0 + 17.7, yc - 1.6, 6.6, x0 + 19.9, yc + 1.6, 7.4), SILVER),
        # Controller-Chip
        (box(x0 + 11.0, yc - 3.6, 4.4, x0 + 15.0, yc - 2.6, 5.2), CHIP),
    ]
    export("PD1", its)


def model_A1():
    x0, y0 = m.A1_X0, m.A1_Y0
    x1, y1 = x0 + m.A1_W, y0 + m.A1_H
    yc = m.A1_YC
    its = [
        (box(x0, y0, 2.6, x1, y1, 4.2), PCB_GREEN),
        # Induktor 4R7
        (box(x0 + 8.0, yc + 0.5, 4.2, x0 + 14.2, yc + 6.7, 7.7), DARK),
        # MP1584-Chip
        (box(x0 + 5.0, yc - 3.4, 4.2, x0 + 8.4, yc - 0.2, 5.1), CHIP),
        # SS54-Diode
        (box(x0 + 9.0, yc - 6.6, 4.2, x0 + 14.5, yc - 4.0, 6.2), DARK),
        # Trimmpoti (blau)
        (box(x1 - 5.6, yc + 1.6, 4.2, x1 - 1.0, yc + 6.2, 6.9), BLUE),
        (cyl_z(x1 - 3.3, yc + 3.9, 6.9, 7.3, 1.4), SILVER),
        # Elkos / Kondensatoren
        (cyl_z(x0 + 4.0, yc + 5.5, 4.2, 8.4, 2.0), SILVER),
        (cyl_z(x0 + 17.0, yc - 5.0, 4.2, 7.8, 1.8), SILVER),
        (box(x0 + 15.5, yc + 2.0, 4.2, x0 + 17.0, yc + 4.2, 5.2), RES),
    ]
    export("A1", its)


def model_nrf(ref):
    mm = m.MODS[ref]
    k, ori, anc = mm["k"], mm["ori"], mm["anchor"]
    xy = lambda U, V: m.mod_xy(ori, anc, U, V)

    def ubox(U0, V0, U1, V1, z0, z1):
        a = xy(U0, V0); b = xy(U1, V1)
        return box(min(a[0], b[0]), min(a[1], b[1]), z0, max(a[0], b[0]), max(a[1], b[1]), z1)

    def ucyl(U0, U1, Vc, zc, r):
        return cyl((*xy(U0, Vc), zc), (*xy(U1, Vc), zc), r)

    its = []
    # Buchsenleiste 2x4 auf der Unterseite der Traegerplatine (z 0 .. -8.5)
    its.append((ubox(0.6, -6.2, 6.4, 6.2, -8.5, 0.0), BLACK))
    # Modulplatine (Bestueckungsseite zeigt nach unten)
    its.append((ubox(0.0, -7.65, 40.8, 7.65, -10.1, -8.5), PCB_GREEN))
    # Bestueckung auf der Unterseite (z < -10.1)
    its.append((ubox(17.0, -3.0, 24.0, 3.8, -11.6, -10.1), SILVER))      # PA+LNA-Schild
    its.append((ubox(9.0, -2.5, 15.0, 2.5, -11.1, -10.1), CHIP))        # Transceiver
    its.append((ubox(26.5, -1.8, 30.0, 1.8, -10.9, -10.1), SILVER))     # Quarz
    for (U0, V0, U1, V1) in ((5.5, -2.0, 8.0, 0.0), (30.5, 2.0, 33.0, 4.2), (30.5, -4.2, 33.0, -2.0),
                             (10.0, 4.0, 12.0, 5.6), (10.0, -5.6, 12.0, -4.0)):
        its.append((ubox(U0, V0, U1, V1, -10.8, -10.1), RES))
    # LED
    its.append((ubox(4.5, 3.4, 6.2, 4.8, -10.7, -10.1), RED))
    # SMA-Buchse am Antennenende (ragt ueber die Platinenkante hinaus)
    its.append((ubox(35.6, -4.0, 40.8, 4.0, -16.6, -10.1), SILVER))     # Koerper
    its.append((ucyl(40.8, 52.5, 0.0, -13.3, 3.2), SILVER))              # Gewinde
    its.append((ucyl(40.9, 42.4, 0.0, -13.3, 5.0), SILVER))              # Sechskant/Kragen
    its.append((ucyl(41.9, 42.6, 0.0, -13.3, 2.2), GOLD))                # Mittelstift
    export(ref, its)


def main():
    model_U1()
    model_J8()
    for ref in ("SW1", "SW2", "SW3"):
        model_button(ref)
    for k in range(1, 7):
        model_elko(f"C{k}")
    for k in range(1, 6):
        model_res(f"R{k}")
    model_SW4()
    model_PD1()
    model_A1()
    for ref in m.MODS:
        model_nrf(ref)
    files = sorted(p.name for p in OUT.glob("m_*.step"))
    print("Modelle:", len(files), files)


if __name__ == "__main__":
    main()
