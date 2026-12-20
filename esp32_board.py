#!/usr/bin/env python3
"""
ESP32-DevKitC V4 + 5x nRF24L01+ PA+LNA  --  Traegerplatine "ESP32_NRF24" (Neuaufbau)
=====================================================================================
Platine 100 x 100 mm, 2 Lagen, 1,6 mm FR4, THT, runde Ecken R3, JLCPCB-Guensstigstufe.

OBERSEITE (F.Cu) - Bedienung + Strom:
  U1   ESP32-DevKitC V4 (38 Pin, WROOM-32E), USB-C unten an der Platinenkante,
       Antenne oben; Pfostenreihen 25,40 mm auseinander (DevKitC-V4-Mass).
  J8   OLED 0,96" I2C (28,7 x 27,8 mm), Anschlussleiste unten: SDA SCL VCC GND
  SW1  OK    (GPIO25)   SW2 PREV (GPIO27)   SW3 NEXT (GPIO26)  -  6x6 mm Taster
  PD1  USB-C-PD-Trigger-Modul (28 x 11 mm), USB-C-Buchse rechts an der Kante;
       DIP-Schalter auf 5 V stellen. Ausgang VBUS/GND (2 Pol Klemme 5,08 mm).
  SW4  Kippschalter MTS-102 (3 Pins, 4,7 mm Raster): PD_5V -> VIN5 (Ein/Aus)
  A1   MP1584EN Step-Down-Modul (22 x 17 mm): IN+ = VIN5 (5 V), OUT+ = 3V3_MOD
       (Poti auf 3,3 V stellen, BEVOR Module gesteckt werden!)
  C6   100 uF an 3V3_ESP (nur ESP32)     C1..C5  100 uF je nRF24 an 3V3_MOD
  R1..R5  10 k Pull-up CSN1..CSN5 -> 3V3_MOD (kein Modul bei Reset aktiv)

UNTENSEITE (B.Cu) - 5x nRF24L01+ PA+LNA (40,8 x 15,3 mm, SMA am Ende):
  J1 oben  (Antenne nach oben)     J2/J3 rechts (Antenne nach rechts)
  J4/J5 unten (Antenne nach unten) - SMA-Buchsen ragen ueber die Platinenkante,
  Antennen werden von aussen angeschraubt. Module werden von UNTEN gesteckt.
  Pinfolge des Moduls (Draufsicht Modul = Blick von unten auf die Platine):
     1 GND  2 VCC   3 CE   4 CSN   5 SCK  6 MOSI  7 MISO  8 IRQ
  (2x4, Raster 2,54; Spalten 1,9 / 4,44 mm von der Kopfkante, Reihen mittig
    bei -3,81 / -1,27 / +1,27 / +3,81 mm quer zur 15,3-mm-Breite, aus der
   Masszeichnung des Moduls: 40,8 x 15,3 mm, 5,0-mm-SMA-Fuss, 2,54-Raster)

NETZE:
  VIN5    5 V geschaltet (Kippschalter) -> MP1584 IN+ und ESP32 5V-Pin (J2-19)
  PD_5V   USB-C-PD-Trigger VBUS -> Kippschalter
  3V3_MOD MP1584 OUT+ -> nRF-Module, Pull-ups, OLED (getrennt von 3V3_ESP!)
  3V3_ESP nur ESP32 3V3-Pin (J2-1) + C6 - NICHT mit 3V3_MOD verbinden
  GND     gemeinsame Masse als Kupferflaeche (F.Cu + B.Cu) mit Thermal-Reliefs

SPI (HSPI): SCK=GPIO14  MISO=GPIO12  MOSI=GPIO13
  CE/CSN: nRF1 16/15  nRF2 18/17  nRF3 23/19  nRF4 5/4  nRF5 33/32
  OLED SCL=GPIO22 SDA=GPIO21;  Taster OK=25 PREV=27 NEXT=26

Erzeugt:
  ESP32_NRF24_100x100.kicad_pcb / .kicad_pro   (kicad-cli upgrade -> KiCad-10-Format)
  ESP32_NRF24_board.json                       (Pruefbericht: DRC, Silk, Konnektivitaet)
  BOM_ESP32_NRF24.csv, BOM_JLCPCB_ESP32_NRF24.csv, CPL_JLCPCB_ESP32_NRF24.csv
  ESP32_NRF24_Layout.png/.pdf, ESP32_NRF24_PinTabelle_unten.png/.csv
"""
from __future__ import annotations

import json
import math
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

OUT = Path(__file__).resolve().parent

# =========================================================================== #
# Grunddaten
# =========================================================================== #
BOARD_W, BOARD_H = 100.0, 100.0
ROUND_R = 3.0
THICKNESS = 1.6
SILK = 0.15          # Strichstaerke Silkscreen
EDGE_IN = 0.55       # Silkscreen-Randabstand zur Platinenkante


def _rounded_outline(points, r, segs=10):
    from shapely.geometry import Polygon
    p = Polygon(points).buffer(-r, quad_segs=segs).buffer(r, quad_segs=segs)
    return [(round(x, 3), round(y, 3)) for x, y in list(p.exterior.coords)[:-1]]


OUTLINE = _rounded_outline([(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)], ROUND_R)

NETS = {
    "GND":     dict(width=0.5, color="#2c3e50", zone=True),
    "PD_5V":   dict(width=0.8, color="#e67e22"),
    "VIN5":    dict(width=0.8, color="#c0392b"),
    "3V3_MOD": dict(width=0.8, color="#b7950b"),
    "3V3_ESP": dict(width=0.8, color="#8e44ad"),
    "SCK":     dict(width=0.2, color="#1e8449"),
    "MISO":    dict(width=0.2, color="#8e44ad"),
    "MOSI":    dict(width=0.2, color="#2980b9"),
    "SCL":     dict(width=0.2, color="#16a085"),
    "SDA":     dict(width=0.2, color="#a04000"),
    "BTN_OK":  dict(width=0.2, color="#d81b60"),
    "BTN_PREV": dict(width=0.2, color="#6c3483"),
    "BTN_NEXT": dict(width=0.2, color="#117a65"),
}
for _k in range(1, 6):
    NETS[f"N{_k}_CE"] = dict(width=0.2, color="#117a65")
    NETS[f"N{_k}_CSN"] = dict(width=0.2, color="#2874a6")

ROUTE_ORDER = ["3V3_ESP", "PD_5V", "VIN5", "3V3_MOD",
               "BTN_OK", "BTN_NEXT", "BTN_PREV", "SCL", "SDA",
               "SCK", "MISO", "MOSI",
               "N5_CSN", "N5_CE", "N4_CSN", "N4_CE", "N3_CSN", "N3_CE",
               "N2_CSN", "N2_CE", "N1_CSN", "N1_CE"]
if os.environ.get("ROUTE_ORDER"):
    ROUTE_ORDER = json.loads(os.environ["ROUTE_ORDER"])


# =========================================================================== #
# Pads
# =========================================================================== #
@dataclass
class Pad:
    ref: str
    pin: str
    x: float
    y: float
    net: str
    drill: float
    size: float
    shape: str = "circle"      # circle | rect
    npth: bool = False


def pad_r(p: Pad) -> float:
    """Wirksamer Radius fuer Freiraumpruefungen: Rechteckpad = Umkreis (konservativ)."""
    return p.size / 2 * (1.4142 if p.shape == "rect" else 1.0)


PADS: list[Pad] = []


def add_pad(ref, pin, x, y, net, drill, size, shape="circle", npth=False):
    PADS.append(Pad(ref, pin, round(x, 3), round(y, 3), net, drill, size, shape, npth))


# ---- U1: ESP32-DevKitC V4 --------------------------------------------------
# PCB 27,94 x 48,26 mm; Pfostenreihen 25,40 mm; Pin 1 (3V3) oben (Antennenseite),
# Pin 19 (5V) unten (USB-Seite); USB-C zeigt nach unten zur Platinenkante.
U1_XL, U1_YB = 4.50, 0.80
U1_COL_L = U1_XL + 1.24                # 5.74
U1_COL_R = U1_XL + 27.94 - 1.30        # 31.14
U1_PIN19_Y = U1_YB + 1.29              # 2.09


def u1_y(i):
    """y der Pin-Position i (1..19, 1 = oben/Antenne)."""
    return U1_PIN19_Y + 2.54 * (19 - i)


J2_NETS = ["3V3_ESP", "", "", "", "", "", "N5_CSN", "N5_CE", "BTN_OK", "BTN_NEXT",
           "BTN_PREV", "SCK", "MISO", "GND", "MOSI", "", "", "", "VIN5"]
J3_NETS = ["GND", "N3_CE", "SCL", "", "", "SDA", "GND", "N3_CSN", "N2_CE", "N4_CE",
           "N2_CSN", "N1_CE", "N4_CSN", "", "", "N1_CSN", "", "", ""]
for _i, _net in enumerate(J2_NETS, 1):
    add_pad("U1", str(_i), U1_COL_L, u1_y(_i), _net, 1.0, 1.7,
            "rect" if _i == 1 else "circle")
for _i, _net in enumerate(J3_NETS, 1):
    add_pad("U1", str(100 + _i), U1_COL_R, u1_y(_i), _net, 1.0, 1.7)

# ---- nRF24L01+ PA+LNA Module (B.Cu) -----------------------------------------
# Modul-Mass: 40,8 x 15,3 mm; U = Abstand von der Kopfkante (0..40,8) in
# Richtung SMA-Ende, V = quer (-7,65..+7,65).  Pins (Draufsicht Modul):
#   1 GND (1,90;-3,81)   2 VCC (4,44;-3,81)   3 CE (1,90;-1,27)   4 CSN (4,44;-1,27)
#   5 SCK (1,90;+1,27)   6 MOSI (4,44;+1,27)  7 MISO (1,90;+3,81)  8 IRQ (4,44;+3,81)
MOD_L, MOD_W = 40.8, 15.3
MOD_PINS = {
    "1": (1.90, -3.81), "2": (4.44, -3.81), "3": (1.90, -1.27), "4": (4.44, -1.27),
    "5": (1.90, 1.27), "6": (4.44, 1.27), "7": (1.90, 3.81), "8": (4.44, 3.81),
}
MOD_NAMES = ["GND", "3V3_MOD", "CE", "CSN", "SCK", "MOSI", "MISO", "IRQ"]

# "R" = Antenne zeigt im Platinenbild (Draufsicht) nach rechts, Anker = y der Modulmitte
# "U" = Antenne oben, Anker = x der Modulmitte
# "D" = Antenne unten, Anker = x der Modulmitte
MODS = {
    "J1": dict(k=1, ori="U", anchor=44.5),
    "J2": dict(k=2, ori="R", anchor=66.0),
    "J3": dict(k=3, ori="R", anchor=86.0),
    "J4": dict(k=4, ori="D", anchor=45.0),
    "J5": dict(k=5, ori="D", anchor=65.0),
}


def mod_xy(ori, anchor, U, V):
    """(U,V) im Modul-Koordinatensystem (Draufsicht Modul) -> Platinenkoordinaten.
    Module liegen auf B.Cu und werden von UNTEN gesteckt; die Draufsicht des Moduls
    ist der Blick von unten auf die Platine (x gespiegelt)."""
    if ori == "R":      # Modul an rechter Kante, Antenne rechts
        return (BOARD_W - MOD_L + U, anchor - V)
    if ori == "U":      # obere Kante, Antenne oben
        return (anchor + V, BOARD_H - MOD_L + U)
    if ori == "D":      # untere Kante, Antenne unten
        return (anchor - V, MOD_L - U)
    raise ValueError(ori)


for _ref, _m in MODS.items():
    _k, _ori, _anc = _m["k"], _m["ori"], _m["anchor"]
    _nets = ["GND", "3V3_MOD", f"N{_k}_CE", f"N{_k}_CSN", "SCK", "MOSI", "MISO", ""]
    for _i, _net in enumerate(_nets, 1):
        _U, _V = MOD_PINS[str(_i)]
        _x, _y = mod_xy(_ori, _anc, _U, _V)
        add_pad(_ref, str(_i), _x, _y, _net, 1.0, 1.7, "rect" if _i == 1 else "circle")
    # 100-uF-Elko direkt vor dem Header (VCC/GND-Seite), Pads 2,5 mm
    _x1, _y1 = mod_xy(_ori, _anc, -4.0, -2.56)
    _x2, _y2 = mod_xy(_ori, _anc, -4.0, -5.06)
    add_pad(f"C{_k}", "1", _x1, _y1, "3V3_MOD", 0.8, 1.8)
    add_pad(f"C{_k}", "2", _x2, _y2, "GND", 0.8, 1.8)
    # 10-k-Pull-up CSN -> 3V3_MOD, Raster 2,54 (stehend)
    _x1, _y1 = mod_xy(_ori, _anc, -4.0, 4.54)
    _x2, _y2 = mod_xy(_ori, _anc, -4.0, 2.00)
    add_pad(f"R{_k}", "1", _x1, _y1, "3V3_MOD", 0.8, 1.8)
    add_pad(f"R{_k}", "2", _x2, _y2, f"N{_k}_CSN", 0.8, 1.8)

# ---- J8: OLED 0,96" (28,7 x 27,8), Pins an der unteren Kante ---------------
J8_X0, J8_Y0 = 4.80, 67.00
J8_XC = J8_X0 + 28.7 / 2
J8_PIN_Y = J8_Y0 + 2.5
J8_PINS = [("1", -3.81, "SDA"), ("2", -1.27, "SCL"), ("3", 1.27, "3V3_MOD"), ("4", 3.81, "GND")]
for _pin, _dx, _net in J8_PINS:
    add_pad("J8", _pin, J8_XC + _dx, J8_PIN_Y, _net, 1.0, 1.7,
            "rect" if _pin == "1" else "circle")

# ---- SW1..SW3: Taster 6x6 (Pins 4,5 x 6,5 mm) --------------------------------
SW_BTN = [("SW2", 9.5, "BTN_PREV"), ("SW1", 17.5, "BTN_OK"), ("SW3", 25.5, "BTN_NEXT")]
SW_YB = 57.3
for _ref, _xc, _net in SW_BTN:
    add_pad(_ref, "1", _xc - 2.25, SW_YB, "GND", 1.0, 1.6, "rect")
    add_pad(_ref, "2", _xc - 2.25, SW_YB + 6.5, "GND", 1.0, 1.6)
    add_pad(_ref, "3", _xc + 2.25, SW_YB, _net, 1.0, 1.6)
    add_pad(_ref, "4", _xc + 2.25, SW_YB + 6.5, _net, 1.0, 1.6)

# ---- C6: 100 uF an 3V3_ESP ---------------------------------------------------
add_pad("C6", "1", 32.6, 60.5, "3V3_ESP", 0.8, 1.8)
add_pad("C6", "2", 35.1, 60.5, "GND", 0.8, 1.8)

# ---- PD1: USB-C-PD-Trigger-Modul (28 x 11), USB-C rechts an der Kante ---------
PD1_X0, PD1_Y0, PD1_W, PD1_H = 71.6, 4.5, 28.0, 11.0
PD1_YC = PD1_Y0 + PD1_H / 2                    # 10.0
PD1_PAD_X = PD1_X0 + 5.0                       # 76.6
add_pad("PD1", "1", PD1_PAD_X, PD1_YC - 2.54, "PD_5V", 1.3, 2.6, "rect")   # VBUS
add_pad("PD1", "2", PD1_PAD_X, PD1_YC + 2.54, "GND", 1.3, 2.6)

# ---- SW4: Kippschalter MTS-102 (3 Pins, 4,7 mm) -------------------------------
SW4_Y = 23.5
add_pad("SW4", "1", 76.3, SW4_Y, "PD_5V", 1.2, 2.4, "rect")
add_pad("SW4", "2", 81.0, SW4_Y, "VIN5", 1.2, 2.4)
add_pad("SW4", "3", 85.7, SW4_Y, "", 1.2, 2.4)
SW4_BODY = (81.0 - 6.6, SW4_Y - 3.95, 81.0 + 6.6, SW4_Y + 3.95)

# ---- A1: MP1584 Step-Down-Modul (22 x 17), Anschluss-Pads ausserhalb der Enden -
A1_X0, A1_Y0, A1_W, A1_H = 36.0, 6.0, 22.0, 17.0
A1_YC = A1_Y0 + A1_H / 2                       # 14.5
add_pad("A1", "1", A1_X0 + A1_W + 2.0, A1_YC + 2.54, "VIN5", 1.3, 2.6)      # IN+
add_pad("A1", "2", A1_X0 + A1_W + 2.0, A1_YC - 2.54, "GND", 1.3, 2.6)       # IN-
add_pad("A1", "3", A1_X0 - 2.0, A1_YC + 2.54, "3V3_MOD", 1.3, 2.6, "rect")  # OUT+
add_pad("A1", "4", A1_X0 - 2.0, A1_YC - 2.54, "GND", 1.3, 2.6)              # OUT-

# ---- Montagebohrungen M3 (NPTH) ----------------------------------------------
MHOLES = [(2.6, 97.4), (97.4, 97.4), (97.4, 2.6), (2.6, 2.6)]
for _i, (_hx, _hy) in enumerate(MHOLES, 1):
    add_pad(f"H{_i}", "", _hx, _hy, "", 3.2, 3.2, "circle", npth=True)

VALUES = {
    "U1": "ESP32-DevKitC-V4", "J1": "nRF24_1", "J2": "nRF24_2", "J3": "nRF24_3",
    "J4": "nRF24_4", "J5": "nRF24_5", "J8": "OLED_0.96_I2C",
    "SW1": "Taster_OK", "SW2": "Taster_PREV", "SW3": "Taster_NEXT",
    "C1": "100uF", "C2": "100uF", "C3": "100uF", "C4": "100uF", "C5": "100uF", "C6": "100uF",
    "R1": "10k", "R2": "10k", "R3": "10k", "R4": "10k", "R5": "10k",
    "PD1": "USB-C-PD-Trigger", "A1": "MP1584_Buck", "SW4": "Kippschalter",
    "H1": "M3", "H2": "M3", "H3": "M3", "H4": "M3",
}

# =========================================================================== #
# Silkscreen (Umrisse + Beschriftung)
# =========================================================================== #
SILK_LINES: list[tuple] = []     # (layer, x0, y0, x1, y1)
SILK_POLYS: list[tuple] = []     # (layer, [(x,y),...])  zusammengehoerige Linien
SILK_RECTS: list[tuple] = []     # (layer, x0, y0, x1, y1)
SILK_CIRCLES: list[tuple] = []   # (layer, cx, cy, r)
SILK_TEXTS: list[dict] = []      # dict(txt, x, y, h, align, layer, rot, th)


def add_line(layer, x0, y0, x1, y1):
    SILK_LINES.append((layer, round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)))


def add_poly(layer, pts):
    SILK_POLYS.append((layer, [(round(x, 3), round(y, 3)) for x, y in pts]))


def add_rect(layer, x0, y0, x1, y1, clip=True):
    if clip:
        x0 = max(x0, EDGE_IN); y0 = max(y0, EDGE_IN)
        x1 = min(x1, BOARD_W - EDGE_IN); y1 = min(y1, BOARD_H - EDGE_IN)
    if x1 - x0 < 0.2 or y1 - y0 < 0.2:
        return
    SILK_RECTS.append((layer, round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3)))


def add_circle(layer, cx, cy, r):
    SILK_CIRCLES.append((layer, round(cx, 3), round(cy, 3), round(r, 3)))


def add_text(txt, x, y, h=1.0, align="center", layer="F", rot=0.0):
    SILK_TEXTS.append(dict(txt=txt, x=round(x, 3), y=round(y, 3), h=h, align=align,
                           layer=layer, rot=rot, th=round(max(0.10, h * 0.16), 2)))


def bview_x(xb):
    return BOARD_W - xb


def build_silk():
    # ---------------- U1 ESP32-DevKitC V4 ----------------
    add_rect("F", U1_XL, U1_YB, U1_XL + 27.94, U1_YB + 48.26)
    _ay0, _ay1 = U1_YB + 48.26 + 0.2, U1_YB + 48.26 + 6.04
    _ax0, _ax1 = U1_XL + 4.97, U1_XL + 22.97
    add_poly("F", [(_ax0, _ay0), (_ax0, _ay1), (_ax1, _ay1), (_ax1, _ay0)])
    _u1_lbl = [
        ("3V3", "GND"), ("EN", "23 N3_CE"), ("36", "22 SCL"), ("39", "TX"), ("34", "RX"),
        ("35", "21 SDA"), ("32 N5_CSN", "GND"), ("33 N5_CE", "19 N3_CSN"),
        ("25 BTN_OK", "18 N2_CE"), ("26 BTN_NEXT", "5 N4_CE"), ("27 BTN_PREV", "17 N2_CSN"),
        ("14 SCK", "16 N1_CE"), ("12 MISO", "4 N4_CSN"), ("GND", "0"), ("13 MOSI", "2"),
        ("9", "15 N1_CSN"), ("10", "8"), ("11", "7"), ("5V", "6"),
    ]
    for _i, (_l, _r) in enumerate(_u1_lbl, 1):
        _y = u1_y(_i)
        add_text(_l, U1_COL_L + 1.15, _y, 0.80, "left", "F")
        add_text(_r, U1_COL_R - 1.15, _y, 0.80, "right", "F")
    # Mitte zwischen den Pfostenreihen: Name (schmaler Streifen, keine Pad-Beruehrung)
    _xc = (U1_COL_L + U1_COL_R) / 2
    add_text("U1", _xc, 43.6, 1.6, "center", "F")
    add_text("ESP32", _xc, 41.3, 1.15, "center", "F")
    add_text("DevKitC", _xc, 39.1, 1.05, "center", "F")
    add_text("USB-C", _xc, 4.3, 1.05, "center", "F")
    add_text("WROOM", _xc, 6.6, 0.9, "center", "F")

    # ---------------- J8 OLED ----------------
    add_rect("F", J8_X0, J8_Y0, J8_X0 + 28.7, J8_Y0 + 27.8)
    add_rect("F", J8_X0 + 1.35, J8_Y0 + 8.5, J8_X0 + 27.35, J8_Y0 + 23.5)
    _ol = {"1": "SDA", "2": "SCL", "3": "VCC", "4": "GND"}
    for _pin, _dx, _net in J8_PINS:
        add_text(_ol[_pin], J8_XC + _dx, J8_PIN_Y + 2.15, 0.80, "center", "F")
    add_text('J8 OLED 0.96"', J8_XC, J8_Y0 + 25.6, 1.1, "center", "F")

    # ---------------- Taster ----------------
    _sw_lbl = {"SW1": "OK", "SW2": "PREV", "SW3": "NEXT"}
    for _ref, _xc, _net in SW_BTN:
        add_rect("F", _xc - 2.75, SW_YB + 1.15, _xc + 2.75, SW_YB + 5.35)
        add_text(_sw_lbl[_ref], _xc, SW_YB + 8.35, 0.85, "center", "F")
        add_text(_ref, _xc, SW_YB - 1.55, 0.80, "center", "F")

    # ---------------- C6 ----------------
    add_circle("F", 33.85, 60.5, 4.0)
    add_text("+", 32.6, 63.0, 1.15, "center", "F")
    add_text("C6", 33.85, 55.6, 1.0, "center", "F")

    # ---------------- Module (B + F) ----------------
    for _ref, _m in MODS.items():
        _k, _ori, _anc = _m["k"], _m["ori"], _m["anchor"]
        # Umriss B.SilkS (geclippt an den Platinenrand)
        _c = [mod_xy(_ori, _anc, U, V) for (U, V) in
              ((0, -7.65), (40.8, -7.65), (40.8, 7.65), (0, 7.65))]
        _xs = [p[0] for p in _c]; _ys = [p[1] for p in _c]
        add_rect("B", min(_xs), min(_ys), max(_xs), max(_ys))
        # Trennlinie SMA-Bereich (U = 33.5) auf B
        _p1 = mod_xy(_ori, _anc, 33.5, -7.0); _p2 = mod_xy(_ori, _anc, 33.5, 7.0)
        add_line("B", _p1[0], _p1[1], _p2[0], _p2[1])
        _p1 = mod_xy(_ori, _anc, 34.6, -7.0); _p2 = mod_xy(_ori, _anc, 34.6, 7.0)
        add_line("B", _p1[0], _p1[1], _p2[0], _p2[1])
        # B-Legende: im Blick von unten (Modul-Draufsicht) zentriert im Modul.
        # Textanker sind Platinenkoordinaten; auf B.SilkS wird gespiegelt
        # gezeichnet -> im Blick von unten liest er sich normal.
        _bx, _by = mod_xy(_ori, _anc, 16.0 if _ori == "D" else 20.4, 0.0)
        add_text(f"{_ref}  nRF{_k}", _bx, _by + 5.9, 1.5, "center", "B")
        _lines = ["1 GND  2 VCC", "3 CE  4 CSN", "5 SCK  6 MOSI", "7 MISO  8 IRQ"]
        for _j, _t in enumerate(_lines):
            add_text(_t, _bx, _by + 3.7 - 2.0 * _j, 0.9, "center", "B")
        # Pin-1-Markierung auf B
        _p1 = mod_xy(_ori, _anc, 1.9, -5.6)
        add_text("1", _p1[0], _p1[1], 0.9, "center", "B")
        # F-Legende (Top-Seite, ueber dem Modulkoerper)
        if _ori == "R":
            _fx, _fy_name, _fy0 = 82.0, _anc + 5.0, _anc + 1.9
        elif _ori == "U":
            _fx, _fy_name, _fy0 = _anc - 4.5, 84.6, 81.8
        else:
            _fx, _fy_name, _fy0 = _anc, 34.2, 31.4
        add_text(f"{_ref}  nRF{_k}", _fx, _fy_name, 1.45, "center", "F")
        for _j, _t in enumerate(_lines):
            add_text(_t, _fx, _fy0 - 2.2 * _j, 0.9, "center", "F")
        # Beschriftung Elko + Pull-up (F)
        _px, _py = mod_xy(_ori, _anc, -6.9, -2.56)
        add_text("+", _px, _py, 1.2, "center", "F")
        _px, _py = mod_xy(_ori, _anc, -8.5, -3.81)
        add_text(f"C{_k}", _px, _py, 1.0, "center", "F")
        _px, _py = mod_xy(_ori, _anc, -8.5, 3.81)
        add_text(f"R{_k}", _px, _py, 1.0, "center", "F")

    # ---------------- PD1 ----------------
    add_rect("F", PD1_X0, PD1_Y0, PD1_X0 + PD1_W, PD1_Y0 + PD1_H)
    add_text("PD1 USB-C 5V", PD1_X0 + PD1_W / 2, PD1_Y0 + PD1_H + 1.9, 1.0, "center", "F")
    add_text("5V+", PD1_PAD_X - 2.3, PD1_YC - 2.54, 0.85, "right", "F")
    add_text("GND", PD1_PAD_X - 2.3, PD1_YC + 2.54, 0.85, "right", "F")
    add_text("DIP: 5V", PD1_X0 + PD1_W / 2, 3.1, 0.95, "center", "F")

    # ---------------- SW4 Kippschalter ----------------
    _x0, _y0, _x1, _y1 = SW4_BODY
    add_rect("F", _x0, _y0, _x1, _y1)
    add_circle("F", 81.0, SW4_Y, 2.2)
    add_text("SW4  EIN/AUS", 81.0, _y1 + 1.8, 1.0, "center", "F")

    # ---------------- A1 MP1584 ----------------
    add_rect("F", A1_X0, A1_Y0, A1_X0 + A1_W, A1_Y0 + A1_H)
    add_text("A1 MP1584  IN+ 5V -> OUT+ 3V3", 47.0, 4.4, 0.9, "center", "F")
    add_text("Poti: erst 3V3 messen!", 47.0, 2.3, 0.9, "center", "F")
    add_text("OUT+", 34.0, 20.5, 0.8, "center", "F", rot=90)
    add_text("OUT-", 34.0, 8.4, 0.8, "center", "F", rot=90)
    add_text("IN+", A1_X0 + A1_W + 4.8, A1_YC + 2.54, 0.8, "left", "F")
    add_text("IN-", A1_X0 + A1_W + 4.8, A1_YC - 2.54, 0.8, "left", "F")

    # ---------------- Bohrungen (kein Silk-Kreis; zu nah am Platinenrand) ----------------


# =========================================================================== #
# Leiterbahn-Router (Gitter-A*, 2 Lagen, Vias, Naehe-Strafe, Rip-up)
# =========================================================================== #
TRACKS: list[tuple] = []     # (net, layer "F"/"B", [(x,y),...])
VIAS: list[tuple] = []       # (x, y, net)


def _route_all(widths=None):
    import heapq
    from collections import deque
    import numpy as np
    from shapely.geometry import Point, Polygon, box, LineString
    from shapely.ops import unary_union
    from shapely import contains_xy

    G = 0.4
    NC = int(round(BOARD_W / G)) + 1
    xs = np.arange(NC) * G
    X, Y = np.meshgrid(xs, xs)
    board = Polygon(OUTLINE).buffer(-0.75)
    outside = box(-10, -10, 110, 110).difference(board)
    CLR = 0.32
    VIA_COST = 2.5
    K_PROX = float(os.environ.get("K_PROX", "1.5"))
    R_PROX = 2
    B_BIAS = float(os.environ.get("B_BIAS", "2.6"))
    SOFT_COST = 60.0
    MAX_RIPS = int(os.environ.get("MAX_RIPS", "80"))
    MAX_NET_RIPS = 6
    TRACKS.clear()
    VIAS.clear()
    placed = []                          # (net, layer, LineString, halfwidth)
    NBR = [(-1, -1, 1.4142), (-1, 0, 1.0), (-1, 1, 1.4142), (0, -1, 1.0),
           (0, 1, 1.0), (1, -1, 1.4142), (1, 0, 1.0), (1, 1, 1.4142)]
    # Feste GND-Stiche je Modul: Pin 1 (GND) direkt zum Elko Ck.2 (GND) ->
    # kurzer Stromkreis fuer den 100-uF-Elko, und kein GND-Pad bleibt in einer
    # von Leiterbahnen eingeschlossenen Teilflaeche der Masseflaeche haengen.
    for _ref, _m in MODS.items():
        _k = _m["k"]
        _p1 = next(p for p in PADS if p.ref == _ref and p.pin == "1")
        _c2 = next(p for p in PADS if p.ref == f"C{_k}" and p.pin == "2")
        _pts = [(round(_p1.x, 3), round(_p1.y, 3)), (round(_c2.x, 3), round(_c2.y, 3))]
        TRACKS.append(("GND", "F", _pts))
        placed.append(("GND", "F", LineString(_pts), NETS["GND"]["width"] / 2))

    via_block_static = np.zeros(X.shape, bool)
    for p in PADS:
        r = max(p.drill / 2 + 0.2 + 0.30, pad_r(p) + 0.4 + CLR + 0.05)
        via_block_static |= (X - p.x) ** 2 + (Y - p.y) ** 2 <= r * r
    via_taken = np.zeros(X.shape, bool)

    def rebuild():
        placed[:] = [(n, l, LineString(p), NETS[n]["width"] / 2) for (n, l, p) in TRACKS]
        via_taken[:, :] = False
        for (vx, vy, vn) in VIAS:
            i = int(round(vy / G))
            j = int(round(vx / G))
            via_taken[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = True

    def dilate(mask, r):
        d = mask.copy()
        for _ in range(r):
            n = d.copy()
            n[1:, :] |= d[:-1, :]; n[:-1, :] |= d[1:, :]
            n[:, 1:] |= d[:, :-1]; n[:, :-1] |= d[:, 1:]
            n[1:, 1:] |= d[:-1, :-1]; n[:-1, :-1] |= d[1:, 1:]
            n[1:, :-1] |= d[:-1, 1:]; n[:-1, 1:] |= d[1:, :-1]
            d = n
        return d

    def own_masks(net):
        """eigenes Kupfer je Lage (mF, mB) und Durchkontakt-Zellen (mTH: Pads/Vias)."""
        mF = np.zeros(X.shape, bool)
        mB = np.zeros(X.shape, bool)
        mTH = np.zeros(X.shape, bool)
        for p in PADS:
            if p.net == net:
                r = pad_r(p) - 0.1 if p.shape == "circle" else p.size / 2 + 0.05
                mm = (X - p.x) ** 2 + (Y - p.y) ** 2 <= r * r
                mF |= mm
                mB |= mm
                mTH |= (X - p.x) ** 2 + (Y - p.y) ** 2 <= (p.size / 2) ** 2
        for (n2, lay, g, hw2) in placed:
            if n2 == net:
                mm = contains_xy(g.buffer(hw2 + 0.02), X, Y)
                if lay == "F":
                    mF |= mm
                else:
                    mB |= mm
        for (vx, vy, vn) in VIAS:
            if vn == net:
                mm = (X - vx) ** 2 + (Y - vy) ** 2 <= 0.4 ** 2
                mF |= mm
                mB |= mm
                mTH |= mm
        return mF, mB, mTH

    def island_masks(own, start):
        """3D-Flood (Lage beachten): verbundene eigene Kupferflaeche ab Startpad.
        Ebenenwechsel nur an Durchkontakten (eigene Vias / THT-Pads)."""
        mF = np.zeros(X.shape, bool)
        mB = np.zeros(X.shape, bool)
        ownL = (own[0], own[1])
        mTH = own[2]
        outL = (mF, mB)
        seed = own[0] & ((X - start.x) ** 2 + (Y - start.y) ** 2 <= (start.size / 2) ** 2)
        dq = deque()
        for (ii, jj) in zip(*np.nonzero(seed)):
            for lay in (0, 1):
                if ownL[lay][ii, jj] and not outL[lay][ii, jj]:
                    outL[lay][ii, jj] = True
                    dq.append((int(ii), int(jj), lay))
        while dq:
            i, j, lay = dq.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if 0 <= ni < NC and 0 <= nj < NC and ownL[lay][ni, nj] and not outL[lay][ni, nj]:
                    outL[lay][ni, nj] = True
                    dq.append((ni, nj, lay))
            ol = 1 - lay
            if mTH[i, j] and ownL[ol][i, j] and not outL[ol][i, j]:
                outL[ol][i, j] = True
                dq.append((i, j, ol))
        return mF, mB

    def solve(net, p_start, p_goal, soft=False):
        hw = NETS[net]["width"] / 2
        padgeom = [outside]
        for p in PADS:
            if p.net == net:
                continue
            padgeom.append(Point(p.x, p.y).buffer(pad_r(p) + CLR + hw, quad_segs=8))
        padB = contains_xy(unary_union(padgeom), X, Y)
        bF, bB = padB.copy(), padB.copy()
        softF = np.zeros(X.shape, bool)
        softB = np.zeros(X.shape, bool)
        for (n2, lay, g, hw2) in placed:
            if n2 == net:
                continue
            if soft:
                m = contains_xy(g.buffer(hw2 + CLR + hw), X, Y)
                if lay == "F":
                    softF |= m
                else:
                    softB |= m
            else:
                m = contains_xy(g.buffer(hw2 + CLR + hw), X, Y)
                if lay == "F":
                    bF |= m
                else:
                    bB |= m
        for (vx, vy, vn) in VIAS:
            if vn == net:
                continue
            r = 0.4 + CLR + hw
            m = (X - vx) ** 2 + (Y - vy) ** 2 <= r * r
            if soft:
                softF |= m
                softB |= m
            else:
                bF |= m
                bB |= m
        BL = (bF, bB)
        pen = [(1.0 + K_PROX * dilate(Bm, R_PROX)).astype(np.float64) for Bm in BL]
        if soft:
            pen = [pen[0] + SOFT_COST * softF, pen[1] + SOFT_COST * softB]
        pen = [pen[0], pen[1] * B_BIAS]
        goal = ((X - p_goal.x) ** 2 + (Y - p_goal.y) ** 2 <= (p_goal.size / 2 - 0.1) ** 2)
        if not goal.any():
            return None
        own = own_masks(net)
        islF, islB = island_masks(own, p_start)
        if ((islF | islB) & goal).any():
            return []
        srcL = (islF & ~goal, islB & ~goal)
        if not (srcL[0].any() or srcL[1].any()):
            return None
        Hh = np.maximum(0.0, (np.sqrt((X - p_goal.x) ** 2 + (Y - p_goal.y) ** 2)
                              - p_goal.size / 2) / G)
        dist = {}
        prev = {}
        pq = []
        for lay in (0, 1):
            for (ii, jj) in zip(*np.nonzero(srcL[lay])):
                if BL[lay][ii, jj]:
                    continue
                st = (int(ii), int(jj), lay)
                dist[st] = 0.0
                pq.append((float(Hh[ii, jj]), 0.0, st))
        if not pq:
            return None
        heapq.heapify(pq)
        while pq:
            f, d, st = heapq.heappop(pq)
            if d > dist.get(st, 1e18):
                continue
            i, j, lay = st
            if goal[i, j]:
                path = []
                cur = st
                while cur in prev:
                    path.append(cur)
                    cur = prev[cur]
                path.append(cur)
                return list(reversed(path))
            Bm = BL[lay]
            Cm = pen[lay]
            for di, dj, c in NBR:
                ni, nj = i + di, j + dj
                if not (0 <= ni < NC and 0 <= nj < NC):
                    continue
                if Bm[ni, nj]:
                    continue
                if di and dj and (Bm[i + di, j] or Bm[i, j + dj]):
                    continue
                nd = d + c * Cm[ni, nj]
                ns = (ni, nj, lay)
                if nd < dist.get(ns, 1e18):
                    dist[ns] = nd
                    prev[ns] = st
                    heapq.heappush(pq, (nd + float(Hh[ni, nj]), nd, ns))
            if (i > 0 and j > 0 and i < NC - 1 and j < NC - 1
                    and not via_block_static[i, j] and not via_taken[i - 1:i + 2, j - 1:j + 2].any()
                    and not BL[0][i - 1:i + 2, j - 1:j + 2].any()
                    and not BL[1][i - 1:i + 2, j - 1:j + 2].any()):
                ns = (i, j, 1 - lay)
                nd = d + VIA_COST * (0.5 + 0.5 * min(Cm[i, j], 3.0))
                if nd < dist.get(ns, 1e18):
                    dist[ns] = nd
                    prev[ns] = st
                    heapq.heappush(pq, (nd + float(Hh[i, j]), nd, ns))
        return None

    def smooth_pts(net, layer, pts):
        """Treppenlinien sofort beim Emittieren begradigen (gegen aktuelle Geometrie
        der anderen Netze, Abweichung <= 1 mm). Spaetere Verbindungen setzen auf der
        begradigten Bahn auf, deshalb bleibt die Konnektivitaet erhalten."""
        hw = NETS[net]["width"] / 2
        other_pads = [p for p in PADS if p.net != net]
        other_tr = [(LineString(p2), NETS[n2]["width"] / 2)
                    for (n2, l2, p2) in TRACKS if n2 != net and l2 == layer]
        other_vias = [(vx, vy) for (vx, vy, vn) in VIAS if vn != net]

        def clear(a, b):
            seg = LineString([a, b])
            if board.boundary.distance(seg) < 0.3 + hw:
                return False
            for p in other_pads:
                if Point(p.x, p.y).distance(seg) < pad_r(p) + 0.3 + hw:
                    return False
            for g, h2 in other_tr:
                if g.distance(seg) < 0.3 + hw + h2:
                    return False
            for (vx, vy) in other_vias:
                if Point(vx, vy).distance(seg) < 0.4 + 0.3 + hw:
                    return False
            return True

        n = len(pts)
        out = [pts[0]]
        i = 0
        while i < n - 1:
            j = n - 1
            while j > i + 1:
                seg = LineString([pts[i], pts[j]])
                near = max(Point(v).distance(seg) for v in pts[i + 1:j])
                if near <= 1.0 and clear(pts[i], pts[j]):
                    break
                j -= 1
            out.append(pts[j])
            i = j
        return out

    def emit(net, path):
        if not path:
            return []
        segs = []
        cur = [(path[0][0], path[0][1])]
        lay = path[0][2]
        for (i, j, l) in path[1:]:
            if l != lay:
                if len(cur) > 1:
                    segs.append(("F" if lay == 0 else "B", cur))
                VIAS.append((round(j * G, 3), round(i * G, 3), net))
                via_taken[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = True
                cur = [(i, j)]
                lay = l
            else:
                cur.append((i, j))
        if len(cur) > 1:
            segs.append(("F" if lay == 0 else "B", cur))
        hw = NETS[net]["width"] / 2
        new_vias = []
        for layer, cells in segs:
            pts = _simplify([(round(c[1] * G, 3), round(c[0] * G, 3)) for c in cells])
            pts = smooth_pts(net, layer, pts)
            TRACKS.append((net, layer, pts))
            placed.append((net, layer, LineString(pts), hw))
        return new_vias

    def conflicts(net, path):
        """Netze, deren Bahnen/Vias eine (weiche) Strecke kreuzen wuerde."""
        hw = NETS[net]["width"] / 2
        cross = set()
        chains = {"F": [], "B": []}
        cur = [(path[0][0], path[0][1])]
        lay = path[0][2]
        for (i, j, l) in path[1:]:
            if l != lay:
                chains["F" if lay == 0 else "B"].append(cur)
                cur = [(i, j)]
                lay = l
            else:
                cur.append((i, j))
        chains["F" if lay == 0 else "B"].append(cur)
        for lname, chs in chains.items():
            ls = [LineString([(c[1] * G, c[0] * G) for c in ch]) for ch in chs if len(ch) > 1]
            if not ls:
                continue
            for (n2, l2, g, hw2) in placed:
                if n2 == net or l2 != lname:
                    continue
                if any(g.distance(x) < hw + hw2 + CLR + 0.05 for x in ls):
                    cross.add(n2)
            for (vx, vy, vn) in VIAS:
                if vn == net:
                    continue
                if any(Point(vx, vy).distance(x) < hw + 0.4 + CLR + 0.05 for x in ls):
                    cross.add(vn)
        return cross

    def rip(n2):
        TRACKS[:] = [t for t in TRACKS if t[0] != n2]
        VIAS[:] = [v for v in VIAS if v[2] != n2]
        rebuild()

    failed = []
    rip_count = {n: 0 for n in NETS}
    rips_total = 0
    todo = deque(ROUTE_ORDER)

    def route_connections(net, stop_after_one=False):
        pads = [p for p in PADS if p.net == net]
        if len(pads) < 2:
            return None
        for p in pads[1:]:
            path = solve(net, pads[0], p, soft=False)
            if path is None:
                sp = solve(net, pads[0], p, soft=True)
                if sp is None:
                    return ("hard", p, None)
                cross = conflicts(net, sp)
                if not cross:
                    return ("hard", p, None)
                return ("rip", p, cross)
            emit(net, path)
        return None

    while todo:
        net = todo.popleft()
        while True:
            res = route_connections(net)
            if res is None:
                break
            kind, p, cross = res
            msg = f"{net} -> {p.ref}.{p.pin}"
            if kind == "hard":
                failed.append(msg)
                print(f"ROUTER: kein Weg fuer {msg}")
                break
            cross = sorted(c for c in cross if rip_count.get(c, 0) < MAX_NET_RIPS)
            if not cross or rips_total >= MAX_RIPS:
                failed.append(msg)
                print(f"ROUTER: kein Weg fuer {msg} (rip-Limit)")
                break
            for c in cross:
                rip(c)
                rip_count[c] = rip_count.get(c, 0) + 1
                rips_total += 1
                if c not in todo:
                    todo.append(c)
            if os.environ.get("DBG"):
                print(f"  RIP {net} -> {p.ref}.{p.pin}: {sorted(cross)}")
    if os.environ.get("DBG"):
        print("  rips_total", rips_total, "rip_count", {k: v for k, v in rip_count.items() if v})
    return failed


def _simplify(pts):
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[k]
        cx, cy = pts[k + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
            out.append(pts[k])
    out.append(pts[-1])
    return out


# =========================================================================== #
# Pruefung: DRC, Silkscreen, Konnektivitaet
# =========================================================================== #
def pad_geom(p):
    """Shapely-Geometrie der Pad-Kupferflaeche (Rechteck exakt, sonst Kreis)."""
    from shapely.geometry import Point, box as sbox
    if p.shape == "rect":
        return sbox(p.x - p.size / 2, p.y - p.size / 2, p.x + p.size / 2, p.y + p.size / 2)
    return Point(p.x, p.y).buffer(p.size / 2)


def drc():
    from shapely.geometry import LineString, Point, Polygon
    board = Polygon(OUTLINE)
    issues = []
    PG = [(p, pad_geom(p)) for p in PADS]
    for i, (a, ga) in enumerate(PG):
        for b, gb in PG[i + 1:]:
            if a.net == b.net and not a.npth and not b.npth:
                continue
            d = ga.distance(gb)
            if d < 0.25:
                issues.append(f"PAD-PAD {a.ref}.{a.pin}({a.net}) {b.ref}.{b.pin}({b.net}): {d:.2f} mm")
    for p in PADS:
        if not board.contains(Point(p.x, p.y)):
            issues.append(f"PAD AUSSERHALB {p.ref}.{p.pin}")
        if board.boundary.distance(Point(p.x, p.y)) < p.size / 2 + 0.2:
            issues.append(f"PAD RAND {p.ref}.{p.pin}: {board.boundary.distance(Point(p.x, p.y)) - p.size / 2:.2f} mm")
    for t_net, layer, pts in TRACKS:
        w = NETS[t_net]["width"]
        line = LineString(pts)
        if board.boundary.distance(line) < 0.3 + w / 2:
            issues.append(f"RAND {t_net} {pts[:2]}: {board.boundary.distance(line) - w / 2:.2f} mm")
        for p, pg in PG:
            if p.net == t_net:
                continue
            d = pg.distance(line) - w / 2
            if d < 0.25:
                issues.append(f"TRACK-PAD {t_net} vs {p.ref}.{p.pin}({p.net}): {d:.2f} mm @ {pts[:2]}")
    for i, (n1, l1, p1) in enumerate(TRACKS):
        for n2, l2, p2 in TRACKS[i + 1:]:
            if n1 == n2 or l1 != l2:
                continue
            d = LineString(p1).distance(LineString(p2)) - (NETS[n1]["width"] + NETS[n2]["width"]) / 2
            if d < 0.25:
                issues.append(f"TRACK-TRACK {n1} vs {n2} ({l1}): {d:.2f} mm")
    for (vx, vy, vn) in VIAS:
        for p, pg in PG:
            dh = math.hypot(vx - p.x, vy - p.y) - 0.2 - p.drill / 2
            if dh < 0.25:
                issues.append(f"VIA-LOCH {vn} @({vx},{vy}) vs {p.ref}.{p.pin}: {dh:.2f} mm")
            if p.npth or p.net == vn:
                continue
            d = Point(vx, vy).distance(pg) - 0.4
            if d < 0.25:
                issues.append(f"VIA-PAD {vn} @({vx},{vy}) vs {p.ref}.{p.pin}({p.net}): {d:.2f} mm")
    return issues


# 4x6-Stroke-Font fuer den eigenen Layout-Plot (nicht fuer KiCad noetig)
_F = {}


def _g(ch, *strokes):
    _F[ch] = [[(float(a.split(",")[0]), float(a.split(",")[1])) for a in s.split(" ")]
               for s in strokes if s.strip()]


_g("0", "0,0 0,4 1,6 3,6 4,4 4,2 3,0 1,0 0,0")
_g("1", "1,0 1,6", "0,4 1,6")
_g("2", "0,6 4,6 4,3 0,3 0,0 4,0")
_g("3", "0,6 4,6 4,0 0,0", "0,3 4,3")
_g("4", "0,6 0,3 4,3", "4,6 4,0")
_g("5", "4,6 0,6 0,3 4,3 4,0 0,0")
_g("6", "4,6 0,6 0,0 4,0 4,3 0,3")
_g("7", "0,6 4,6 4,0")
_g("8", "0,0 0,6 4,6 4,0 0,0", "0,3 4,3")
_g("9", "4,0 4,6 0,6 0,3 4,3")
_g("A", "0,0 0,4 2,6 4,4 4,0", "0,2 4,2")
_g("B", "0,0 0,6 3,6 4,5 4,4 3,3 0,3", "3,3 4,2 4,1 3,0 0,0")
_g("C", "4,6 0,6 0,0 4,0")
_g("D", "0,0 0,6 3,6 4,5 4,1 3,0 0,0")
_g("E", "4,6 0,6 0,0 4,0", "0,3 3,3")
_g("F", "4,6 0,6 0,0", "0,3 3,3")
_g("G", "4,6 0,6 0,0 4,0 4,3 2,3")
_g("H", "0,0 0,6", "4,0 4,6", "0,3 4,3")
_g("I", "2,0 2,6", "1,6 3,6", "1,0 3,0")
_g("J", "4,6 4,0 1,0 0,1 0,2")
_g("K", "0,0 0,6", "4,6 0,3 4,0")
_g("L", "0,6 0,0 4,0")
_g("M", "0,0 0,6 2,3 4,6 4,0")
_g("N", "0,0 0,6 4,0 4,6")
_g("O", "0,1 0,4 1,6 3,6 4,4 4,2 3,0 1,0 0,1")
_g("P", "0,0 0,6 3,6 4,5 4,4 3,3 0,3")
_g("Q", "0,1 0,4 1,6 3,6 4,4 4,2 3,0 1,0 0,1", "2,2 4,0")
_g("R", "0,0 0,6 3,6 4,5 4,4 3,3 0,3", "2,3 4,0")
_g("S", "4,6 0,6 0,3 4,3 4,0 0,0")
_g("T", "0,6 4,6", "2,6 2,0")
_g("U", "0,6 0,1 1,0 3,0 4,1 4,6")
_g("V", "0,6 2,0 4,6")
_g("W", "0,6 0,1 1,0 2,2 3,0 4,1 4,6")
_g("X", "0,0 4,6", "0,6 4,0")
_g("Y", "0,6 2,3 4,6", "2,3 2,0")
_g("Z", "0,6 4,6 0,0 4,0")
_g("-", "1,3 3,3")
_g("/", "0,0 4,6")
_g(".", "1,0 1,1")
_g(",", "1,0 0,-1")
_g(":", "1,1 1,2", "1,4 1,5")
_g("+", "2,1 2,5", "0,3 4,3")
_g(">", "0,6 4,3 0,0")
_g("(", "3,6 1,4 1,2 3,0")
_g(")", "1,6 3,4 3,2 1,0")
_g("'", "2,6 2,4")
_g('"', "1,6 1,4", "3,6 3,4")
_g(" ",)


def text_strokes(txt, x, y, h, align="center", rot=0.0):
    u = h / 6.0
    adv = 5.5 * u
    total = len(txt) * adv - 1.5 * u
    x0 = x - total / 2 if align == "center" else (x - total if align == "right" else x)
    out = []
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i, ch in enumerate(txt.upper()):
        glyph = _F.get(ch, _F[" "])
        for poly in glyph:
            pts = []
            for (gx, gy) in poly:
                lx = x0 + i * adv + gx * u - x
                ly = (gy - 3) * u
                pts.append((round(x + lx * ca - ly * sa, 2), round(y + lx * sa + ly * ca, 2)))
            out.append(pts)
    return out


def silk_check():
    """Text/Umrisse gegen Pads, Element gegen Element, alles innerhalb der Platine."""
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    board = Polygon(OUTLINE)
    inner = board.buffer(-0.35)
    issues = []
    items = []      # (layer, kind, label, geom)

    def _ls(p): 
        return LineString(p)

    for (layer, x0, y0, x1, y1) in SILK_RECTS:
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        items.append((layer, "Linie", f"Rechteck({x0:.1f},{y0:.1f})", _ls(c)))
    for (layer, pts) in SILK_POLYS:
        items.append((layer, "Linie", f"Linienzug({pts[0][0]:.1f},{pts[0][1]:.1f})", _ls(pts)))
    for (layer, x0, y0, x1, y1) in SILK_LINES:
        items.append((layer, "Linie", f"Linie({x0:.1f},{y0:.1f})", _ls([(x0, y0), (x1, y1)])))
    for (layer, cx, cy, r) in SILK_CIRCLES:
        pts = [(cx + r * math.cos(2 * math.pi * k / 36), cy + r * math.sin(2 * math.pi * k / 36)) for k in range(37)]
        items.append((layer, "Kreis", f"Kreis({cx:.1f},{cy:.1f})", _ls(pts)))
    for t in SILK_TEXTS:
        strokes = [LineString(p) for p in text_strokes(t["txt"], t["x"], t["y"], t["h"], t["align"], t["rot"])
                   if len(p) >= 2]
        if not strokes:
            continue
        items.append((t["layer"], "Text", f"'{t['txt']}'@({t['x']:.0f},{t['y']:.0f})", unary_union(strokes)))
    for (layer, kind, label, geom) in items:
        if not inner.contains(geom):
            issues.append(f"SILK RAND/AUSSERHALB {layer} {label}")
        for p in PADS:
            if geom.distance(Point(p.x, p.y)) < p.size / 2 + 0.15:
                issues.append(f"SILK ueber Pad {layer} {label} vs {p.ref}.{p.pin}")
                break
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][0] != items[j][0]:
                continue
            if items[i][3].distance(items[j][3]) < 0.15:
                issues.append(f"SILK UEBERLAPPEN {items[i][0]} {items[i][2]} / {items[j][2]}")
    return sorted(set(issues))


def connectivity():
    """Verbindungspruefung aller Signal-/Versorgungsnetze (GND = Zonen -> KiCad-DRC)."""
    import itertools
    from shapely.geometry import LineString, Point
    bad = []
    for net in NETS:
        if net == "GND":
            continue
        pads = [p for p in PADS if p.net == net]
        if len(pads) < 2:
            continue
        items = [(Point(p.x, p.y).buffer(pad_r(p) + 0.02), "*") for p in pads]
        items += [(LineString(pts).buffer(NETS[net]["width"] / 2), lay) for n, lay, pts in TRACKS if n == net]
        items += [(Point(vx, vy).buffer(0.4), "*") for vx, vy, vn in VIAS if vn == net]
        par = list(range(len(items)))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        for i, j in itertools.combinations(range(len(items)), 2):
            if items[i][1] != "*" and items[j][1] != "*" and items[i][1] != items[j][1]:
                continue
            if items[i][0].distance(items[j][0]) < 0.005:
                ra, rb = find(i), find(j)
                if ra != rb:
                    par[ra] = rb
        if len({find(i) for i in range(len(pads))}) > 1:
            g = {}
            for i, p in enumerate(pads):
                g.setdefault(find(i), []).append(f"{p.ref}.{p.pin}")
            bad.append((net, list(g.values())))
    return bad


# =========================================================================== #
# KiCad-Dateien
# =========================================================================== #
def _fp_groups():
    by = {}
    for p in PADS:
        by.setdefault(p.ref, []).append(p)
    return by


def _is_back(ref):
    return ref in MODS


def kicad_pcb() -> str:
    L = ['(kicad_pcb (version 20221018) (generator esp32_board_v2)',
         '  (general (thickness 1.6))',
         '  (paper "User" 120 120)',
         '  (layers',
         '    (0 "F.Cu" signal) (31 "B.Cu" signal)',
         '    (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")',
         '    (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user)',
         '    (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user))',
         '  (setup (pad_to_mask_clearance 0.05))',
         '  (net 0 "")']
    netid = {}
    for i, n in enumerate(NETS, 1):
        netid[n] = i
        L.append(f'  (net {i} "{n}")')
    for a, b in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        L.append(f'  (gr_line (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
                 f'(stroke (width 0.15) (type solid)) (layer "Edge.Cuts"))')
    # Silkscreen
    for (layer, x0, y0, x1, y1) in SILK_RECTS:
        L.append(f'  (gr_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
                 f'(stroke (width {SILK}) (type solid)) (fill none) (layer "{layer}.SilkS"))')
    for (layer, pts) in SILK_POLYS:
        for a, b in zip(pts, pts[1:]):
            L.append(f'  (gr_line (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
                     f'(stroke (width {SILK}) (type solid)) (layer "{layer}.SilkS"))')
    for (layer, x0, y0, x1, y1) in SILK_LINES:
        L.append(f'  (gr_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
                 f'(stroke (width {SILK}) (type solid)) (layer "{layer}.SilkS"))')
    for (layer, cx, cy, r) in SILK_CIRCLES:
        L.append(f'  (gr_circle (center {cx:.3f} {cy:.3f}) (end {cx + r:.3f} {cy:.3f}) '
                 f'(stroke (width {SILK}) (type solid)) (fill none) (layer "{layer}.SilkS"))')
    for t in SILK_TEXTS:
        just = ""
        if t["align"] == "left":
            just = "left"
        elif t["align"] == "right":
            just = "right"
        if t["layer"] == "B":
            just = (just + " mirror").strip()
        at = f'{t["x"]:.3f} {t["y"]:.3f}' + (f' {t["rot"]:g}' if t["rot"] else '')
        _tx = t["txt"].replace("\\", "\\\\").replace('"', '\\"')
        L.append(f'  (gr_text "{_tx}" (at {at}) (layer "{t["layer"]}.SilkS") '
                 f'(effects (font (size {t["h"]:.2f} {t["h"]:.2f}) (thickness {t["th"]:.2f}))'
                 + (f' (justify {just})' if just else '') + '))')
    # Footprints
    stamp = 0x1000
    for k, (ref, pads) in enumerate(_fp_groups().items(), 1):
        cx = sum(p.x for p in pads) / len(pads)
        cy = sum(p.y for p in pads) / len(pads)
        bl = _is_back(ref)
        lay = "B.Cu" if bl else "F.Cu"
        L.append(f'  (footprint "{ref}" (layer "{lay}") (tstamp {0xA00000 + k:08X}) '
                 f'(at {cx:.3f} {cy:.3f})')
        L.append('    (attr through_hole)')
        L.append(f'    (fp_text reference "{ref}" (at 0 0) (layer "F.Fab") '
                 f'(effects (font (size 1 1) (thickness 0.15))))')
        L.append(f'    (fp_text value "{VALUES.get(ref, ref)}" (at 0 0) (layer "F.Fab") '
                 f'(effects (font (size 1 1) (thickness 0.15))))')
        for p in pads:
            stamp += 1
            nid = netid.get(p.net, 0)
            kind = "np_thru_hole" if p.npth else "thru_hole"
            L.append(f'    (pad "{p.pin}" {kind} {p.shape} (at {p.x - cx:.3f} {p.y - cy:.3f}) '
                     f'(size {p.size:.2f} {p.size:.2f}) (drill {p.drill:.2f}) '
                     f'(layers "*.Cu" "*.Mask") (net {nid} "{p.net}") (tstamp {stamp:08X}))')
        mp = OUT / "models3d" / f"m_{ref}.step"
        if mp.exists():
            L.append(f'    (model "${{KIPRJMOD}}/models3d/m_{ref}.step" (offset (xyz 0 0 0)) '
                     f'(scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
        L.append('  )')
    # Leiterbahnen
    for net, layer, pts in TRACKS:
        w = NETS[net]["width"]
        lay = "F.Cu" if layer == "F" else "B.Cu"
        for a, b in zip(pts, pts[1:]):
            L.append(f'  (segment (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
                     f'(width {w:.2f}) (layer "{lay}") (net {netid[net]}))')
    for (vx, vy, vn) in VIAS:
        L.append(f'  (via (at {vx:.3f} {vy:.3f}) (size 0.8) (drill 0.4) '
                 f'(layers "F.Cu" "B.Cu") (net {netid.get(vn, 0)}))')
    # GND-Zonen F.Cu + B.Cu
    from shapely.geometry import Polygon
    zpoly = Polygon(OUTLINE).buffer(-0.45)
    zpts = " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in list(zpoly.exterior.coords)[:-1])
    for zi, zl in enumerate(("F.Cu", "B.Cu")):
        L.append(f'  (zone (net {netid["GND"]}) (net_name "GND") (layer "{zl}") '
                 f'(tstamp {0xB00000 + zi + 1:08X}) (hatch edge 0.5)')
        L.append('    (connect_pads yes (clearance 0.30))')
        L.append('    (min_thickness 0.30) (filled_areas_thickness no)')
        L.append('    (fill yes (thermal_gap 0.30) (thermal_bridge_width 0.40))')
        L.append(f'    (polygon (pts {zpts})))')
    L.append(')')
    return "\n".join(L) + "\n"


def kicad_pro() -> str:
    return json.dumps({
        "board": {"design_settings": {"rules": {
            "min_clearance": 0.25, "min_track_width": 0.2, "min_hole_clearance": 0.25,
            "min_through_hole_diameter": 0.3, "min_copper_edge_clearance": 0.3,
            "min_hole_to_hole": 0.25, "min_silk_clearance": 0.0}}},
        "meta": {"filename": "ESP32_NRF24_100x100.kicad_pro", "version": 1},
        "net_settings": {"classes": [{"name": "Default", "clearance": 0.25,
                                      "track_width": 0.2, "via_diameter": 0.8, "via_drill": 0.4}]},
        "sheets": [["1", "ESP32_NRF24_100x100"]],
    }, indent=2)


# =========================================================================== #
# BOM / CPL / Pin-Tabelle / Layoutbild
# =========================================================================== #
def write_bom():
    rows = [
        ("Pos", "Wert", "Footprint / Raster", "Bemerkung"),
        ("U1", "ESP32-DevKitC V4 (38 Pin, WROOM-32E)", "2x19 / 2,54 mm, Reihen 25,40 mm",
         "Steckplatz oben, USB-C unten; 5V-Pin (J2-19) = VIN5, 3V3 (J2-1) = 3V3_ESP (nur ESP)"),
        ("J1-J5", "nRF24L01+ PA+LNA (40,8 x 15,3 mm, SMA)", "2x4 / 2,54 mm, Buchsenleiste unten",
         "von unten gesteckt, Antenne/SMA nach aussen; 1=GND 2=VCC 3=CE 4=CSN 5=SCK 6=MOSI 7=MISO 8=IRQ"),
        ("J8", "OLED 0,96\" I2C 128x64 (28,7 x 27,8 mm)", "1x4 / 2,54 mm",
         "unten: SDA SCL VCC GND; VCC an 3V3_MOD"),
        ("SW1", "Taster OK (6x6 mm)", "4 Pins, 4,5 x 6,5 mm", "GPIO25 -> GND"),
        ("SW2", "Taster PREV (6x6 mm)", "4 Pins, 4,5 x 6,5 mm", "GPIO27 -> GND"),
        ("SW3", "Taster NEXT (6x6 mm)", "4 Pins, 4,5 x 6,5 mm", "GPIO26 -> GND"),
        ("PD1", "USB-C-PD-Trigger-Modul 28x11 mm", "2 Pol Klemme 5,08 mm", "DIP auf 5 V; VBUS-Pad (1) = PD_5V, GND-Pad (2)"),
        ("SW4", "Kippschalter MTS-102 (SPDT)", "3 Pins / 4,7 mm", "1=PD_5V 2=VIN5(COM) 3=frei; ON = Kipphebel zu Pin 1"),
        ("A1", "MP1584EN Step-Down-Modul 22x17 mm", "4 Loetpads (2 je Ende)", "IN+ = VIN5 (5V), OUT+ = 3V3_MOD; Poti VOR Bestueckung auf 3,3 V!"),
        ("C1-C5", "100 uF 16 V Elko", "D8 mm, Raster 2,5 mm", "je einer direkt am nRF-Header (VCC/GND), + an 3V3_MOD"),
        ("C6", "100 uF 16 V Elko", "D8 mm, Raster 2,5 mm", "an 3V3_ESP (ESP32)"),
        ("R1-R5", "10 kOhm Pull-up", "Raster 2,54 mm (stehend)", "CSN1..CSN5 -> 3V3_MOD (Modul bei Reset nicht aktiv, GPIO12-Boot)"),
        ("H1-H4", "M3 Schraube", "D3,2 NPTH", "4x Montagebohrung"),
    ]
    lines = ["\ufeff" + ";".join(rows[0])]
    for r in rows[1:]:
        lines.append(";".join('"' + str(c).replace('"', '""') + '"' for c in r))
    (OUT / "BOM_ESP32_NRF24.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


JLC_PARTS = [
    # (Comment, refs, footprint, qty)
    ("Buchsenleiste 1x19 2,54mm THT", ["U1"], "PinHeader_1x19_P2.54mm_Vertical", 2),
    ("Buchsenleiste 1x4 2,54mm THT", ["J1", "J2", "J3", "J4", "J5", "J8"], "PinSocket_1x04_P2.54mm_Vertical", 11),
    ("Schraubklemme 2-pol 5,08mm THT", ["PD1"], "TerminalBlock_2P_P5.08mm", 1),
    ("Elko 100uF 16V D8mm P2.5 THT", ["C1", "C2", "C3", "C4", "C5", "C6"], "CP_Radial_D8.0mm_P2.50mm", 6),
    ("Widerstand 10k 0,25W THT R2.54", ["R1", "R2", "R3", "R4", "R5"], "R_Axial_R2.54mm_stehend", 5),
    ("Taster 6x6mm THT", ["SW1", "SW2", "SW3"], "SW_Push_6mm_THT", 3),
    ("Kippschalter MTS-102 3P THT", ["SW4"], "SW_Toggle_MTS102_P4.7mm", 1),
    ("Step-Down Modul MP1584EN 22x17mm (steckbar/verdrahtet)", ["A1"], "MODULE_MP1584", 1),
    ("USB-C PD-Trigger Modul 28x11mm (steckbar/verdrahtet)", ["PD1"], "MODULE_PD_TRIGGER", 1),
]


def _pad_centroid(ref):
    ps = [p for p in PADS if p.ref == ref]
    return (sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps))


def _fp_bbox(ref):
    ps = [p for p in PADS if p.ref == ref]
    return (min(p.x for p in ps), min(p.y for p in ps), max(p.x for p in ps), max(p.y for p in ps))


def write_jlc_bom_cpl():
    # BOM: Comment, Designator, Footprint, LCSC Part #, Quantity
    lines = ["Comment,Designator,Footprint,LCSC Part #,Quantity"]
    for comment, refs, fp, qty in JLC_PARTS:
        lines.append(f'"{comment}","{",".join(refs)}","{fp}","",{qty}')
    (OUT / "BOM_JLCPCB_ESP32_NRF24.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # CPL: Designator, Val, Package, Mid X, Mid Y, Rotation, Layer   (Y negiert)
    cl = ["Designator,Val,Package,Mid X,Mid Y,Rotation,Layer"]
    for comment, refs, fp, qty in JLC_PARTS:
        for ref in refs:
            cx, cy = _pad_centroid(ref)
            cl.append(f'{ref},"{comment}","{fp}",{cx:.3f},{-cy:.3f},0,Top')
    (OUT / "CPL_JLCPCB_ESP32_NRF24.csv").write_text("\n".join(cl) + "\n", encoding="utf-8")


# Pin-Tabelle ESP32 (von unten gesehen)
ESP_PIN_FUNC = {
    "U1.1": "3V3", "U1.2": "EN", "U1.3": "GPIO36/VP", "U1.4": "GPIO39/VN",
    "U1.5": "GPIO34", "U1.6": "GPIO35", "U1.7": "GPIO32", "U1.8": "GPIO33",
    "U1.9": "GPIO25", "U1.10": "GPIO26", "U1.11": "GPIO27", "U1.12": "GPIO14",
    "U1.13": "GPIO12", "U1.14": "GND", "U1.15": "GPIO13", "U1.16": "GPIO9/SD2",
    "U1.17": "GPIO10/SD3", "U1.18": "GPIO11/CMD", "U1.19": "5V/VIN",
    "U1.101": "GND", "U1.102": "GPIO23", "U1.103": "GPIO22", "U1.104": "GPIO1/TX",
    "U1.105": "GPIO3/RX", "U1.106": "GPIO21", "U1.107": "GND", "U1.108": "GPIO19",
    "U1.109": "GPIO18", "U1.110": "GPIO5", "U1.111": "GPIO17", "U1.112": "GPIO16",
    "U1.113": "GPIO4", "U1.114": "GPIO0", "U1.115": "GPIO2", "U1.116": "GPIO15",
    "U1.117": "GPIO8/SD1", "U1.118": "GPIO7/SD0", "U1.119": "GPIO6/CLK",
}


def write_pin_table():
    from PIL import Image, ImageDraw, ImageFont
    # (x, y, net, func)
    rows = []
    for p in PADS:
        if p.ref != "U1":
            continue
        i = int(p.pin) if int(p.pin) < 100 else int(p.pin) - 100
        if p.net == "":
            others = []
        elif p.net == "GND":
            others = ["Masseflaeche (Zonen F+B)"]
        else:
            others = sorted({f"{q.ref}.{q.pin}" for q in PADS
                             if q.net == p.net and q.ref != "U1" and q.ref[0] != "H"})
        rows.append(dict(i=i, pin=p.pin, net=p.net, func=ESP_PIN_FUNC.get(f"U1.{p.pin}", ""),
                         to=", ".join(others)))
    # CSV
    csv = ["Pad_Leiterplatte,DevKit-Pin,GPIO/Funktion,Netz,Verbunden_mit,Sicht_von_unten_Spalte"]
    for r in sorted(rows, key=lambda r: (r["i"], int(r["pin"]))):
        side = "rechts (J2)" if r["pin"] == str(r["i"]) else "links (J3)"
        csv.append(f'{r["pin"]},{r["i"]},{r["func"]},{r["net"]},"{r["to"]}",{side}')
    (OUT / "ESP32_NRF24_PinTabelle_unten.csv").write_text("\ufeff" + "\n".join(csv) + "\n", encoding="utf-8")

    # PNG: Blick von unten -> x gespiegelt; links im Bild = J3 (Pads 101..119), rechts = J2 (1..19)
    W, H = 1640, 1520
    im = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(im)
    try:
        f_big = ImageFont.truetype("arialbd.ttf", 32)
        f_h = ImageFont.truetype("arialbd.ttf", 21)
        f_m = ImageFont.truetype("arial.ttf", 16)
        f_s = ImageFont.truetype("arial.ttf", 15)
    except Exception:
        f_big = f_h = f_m = f_s = ImageFont.load_default()
    dr.text((36, 20), "ESP32-DevKitC V4 (U1) - Pin-Tabelle, Blick von UNTEN auf die Platine (B.Cu)", fill="black", font=f_big)
    dr.text((36, 62), "Von unten gesehen sind die Spalten vertauscht: links im Bild = J3 (DevKit-Pins 20-38 / Loetpads 101-119), rechts = J2 (DevKit-Pins 1-19).",
            fill="#333333", font=f_s)
    dr.text((36, 84), "Reihenfolge von oben (Pin 1 = Antennenseite) nach unten (Pin 19 = USB-C-Seite).  OLED: SCL=GPIO22, SDA=GPIO21.  Taster: OK=GPIO25, PREV=GPIO27, NEXT=GPIO26.",
            fill="#333333", font=f_s)
    dr.text((36, 106), "3x GND (J3-1, J3-7, J2-14) haengen an der Masseflaeche; 3V3_ESP (J2-1) nur ESP32 + C6; 5V (J2-19) = VIN5 vom Kippschalter.",
            fill="#333333", font=f_s)

    def col_x(side_col):
        return 80 if side_col == 0 else 860
    y0 = 168
    dy = 70
    for cx, tt in ((col_x(0), "J3  (DevKit-Pin 20-38, Loetpads 101-119)"),
                   (col_x(1), "J2  (DevKit-Pin 1-19, Loetpads 1-19)")):
        dr.text((cx + 22, y0 - 40), tt, fill="#0b3d1f", font=f_h)
    for r in rows:
        col = 1 if r["pin"] == str(r["i"]) else 0
        cx = col_x(col)
        yy = y0 + (r["i"] - 1) * dy
        dr.rounded_rectangle((cx - 8, yy - 18, cx + 8, yy + 18), radius=5, fill="#d4a017", outline="#3a2a00")
        dr.text((cx - 16, yy), f"{r['pin']}", fill="#555555", font=f_s, anchor="rm")
        dr.text((cx + 26, yy - 15), f"Pin {r['i']}   {r['func']}", fill="black", font=f_h)
        if r["net"]:
            txt = f"Netz: {r['net']}" + (f"  ->  {r['to']}" if r["to"] else "")
            dr.text((cx + 26, yy + 8), txt, fill="#8a1c1c", font=f_m)
        else:
            dr.text((cx + 26, yy + 8), "frei (nicht beschaltet)", fill="#777777", font=f_s)
    dr.text((36, H - 40), "Erzeugt aus esp32_board.py (PADS).  DevKit-Pin 1-38 = uebliche Zaehlung (J2 = 1-19, J3 = 20-38); Loetpad-Nummern auf der Platine = 1..19 bzw. 101..119.",
            fill="#555555", font=f_s)
    im.save(OUT / "ESP32_NRF24_PinTabelle_unten.png")


def draw_layout():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MPoly, Rectangle

    fig, ax = plt.subplots(figsize=(12.5, 11.5), dpi=150)
    ax.set_aspect("equal")
    ax.add_patch(MPoly(OUTLINE, closed=True, facecolor="#0b3d1f", edgecolor="#f2c200", lw=2.2, zorder=1))
    for net, layer, pts in TRACKS:
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=NETS[net]["color"] if layer == "F" else "#e67e22",
                lw=NETS[net]["width"] * 2.0, solid_capstyle="round", alpha=0.95 if layer == "F" else 0.7,
                zorder=2 if layer == "F" else 3, ls="-" if layer == "F" else (0, (4, 2)))
    for p in PADS:
        if p.npth:
            ax.add_patch(Circle((p.x, p.y), p.size / 2 + 0.4, fill=False, ec="#f2c200", lw=0.8, zorder=4))
            continue
        ax.add_patch(Circle((p.x, p.y), p.size / 2, facecolor="#d4af37", edgecolor="#3a2a00", lw=0.4, zorder=5))
        ax.add_patch(Circle((p.x, p.y), p.drill / 2, facecolor="#101010", edgecolor="none", zorder=6))
    for (vx, vy, vn) in VIAS:
        ax.add_patch(Circle((vx, vy), 0.4, facecolor="#c0c0c0", edgecolor="#333333", lw=0.3, zorder=6))
    for (layer, x0, y0, x1, y1) in SILK_RECTS:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="white" if layer == "F" else "#9fd3ff",
                               lw=0.7, zorder=4, ls="-" if layer == "F" else (0, (3, 1.5))))
    for (layer, pts) in SILK_POLYS:
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color="white" if layer == "F" else "#9fd3ff", lw=0.7, zorder=4)
    for (layer, x0, y0, x1, y1) in SILK_LINES:
        ax.plot([x0, x1], [y0, y1], color="white" if layer == "F" else "#9fd3ff", lw=0.7, zorder=4)
    for (layer, cx, cy, r) in SILK_CIRCLES:
        ax.add_patch(Circle((cx, cy), r, fill=False, ec="white" if layer == "F" else "#9fd3ff", lw=0.7, zorder=4))
    for t in SILK_TEXTS:
        ha = {"left": "left", "center": "center", "right": "right"}[t["align"]]
        ax.text(t["x"], t["y"], t["txt"], color="white" if t["layer"] == "F" else "#9fd3ff",
                fontsize=t["h"] * 4.1, ha=ha, va="center", zorder=7, family="DejaVu Sans",
                rotation=t["rot"], alpha=0.95 if t["layer"] == "F" else 0.7)
    ax.set_xlim(-5, 105); ax.set_ylim(-6, 106)
    ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
    ax.set_title("ESP32-DevKitC V4 + 5x nRF24L01+ PA+LNA - Traegerplatine 100 x 100 mm\n"
                 "weiss = F.SilkS/TOP, hellblau gestrichelt = B.SilkS/Module auf der Unterseite; "
                 "Vias grau; GND = Kupferflaeche (nicht gezeichnet)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "ESP32_NRF24_Layout.png", facecolor="white")
    fig.savefig(OUT / "ESP32_NRF24_Layout.pdf")
    plt.close(fig)


# =========================================================================== #
# Main
# =========================================================================== #
def main():
    t0 = time.time()
    build_silk()
    cache_path = OUT / "route_cache.json"
    if os.environ.get("ROUTE_FAST") == "1" and cache_path.exists():
        _c = json.loads(cache_path.read_text(encoding="utf-8"))
        TRACKS[:] = [(t[0], t[1], [tuple(p) for p in t[2]]) for t in _c["tracks"]]
        VIAS[:] = [tuple(v) for v in _c["vias"]]
        failed = []
        print("ROUTE_FAST: ", len(TRACKS), "Bahnen /", len(VIAS), "Vias aus Cache")
    else:
        failed = _route_all()
        if os.environ.get("ROUTE_FAST") == "1":
            cache_path.write_text(json.dumps(dict(
                tracks=[[t[0], t[1], [list(p) for p in t[2]]] for t in TRACKS],
                vias=[list(v) for v in VIAS])), encoding="utf-8")
    issues = drc()
    sissues = silk_check()
    conn = connectivity()
    (OUT / "ESP32_NRF24_100x100.kicad_pcb").write_text(kicad_pcb(), encoding="utf-8")
    (OUT / "ESP32_NRF24_100x100.kicad_pro").write_text(kicad_pro(), encoding="utf-8")
    write_bom()
    write_jlc_bom_cpl()
    write_pin_table()
    draw_layout()
    from shapely.geometry import Polygon
    info = dict(
        board=dict(w=BOARD_W, h=BOARD_H, round_r=ROUND_R, outline=OUTLINE, thickness=THICKNESS,
                   area_mm2=round(Polygon(OUTLINE).area, 1)),
        pads=len(PADS), pads_by_ref={r: len([p for p in PADS if p.ref == r]) for r in _fp_groups()},
        tracks=len(TRACKS), track_segments=sum(len(t[2]) - 1 for t in TRACKS),
        vias=len(VIAS), nets=list(NETS), layer="2 Lagen, THT, GND-Flaeche F+B",
        router_failed=failed, drc_issues=issues, drc_ok=not issues,
        silk_issues=sissues, silk_ok=not sissues, connectivity_bad=conn,
        pins_u1={f"U1.{p.pin}": p.net for p in PADS if p.ref == "U1"},
    )
    (OUT / "ESP32_NRF24_board.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Pads {len(PADS)}, Tracks {info['track_segments']} Segmente, Vias {len(VIAS)}, "
          f"Dauer {time.time()-t0:.0f}s")
    print("Router-Fehler:", failed if failed else "keine")
    print("DRC:", "OK" if not issues else f"{len(issues)} Konflikte")
    for i in issues[:20]:
        print("   ", i)
    print("Silk:", "OK" if not sissues else f"{len(sissues)} Hinweise")
    for i in sissues[:25]:
        print("   ", i)
    print("Konnektivitaet:", "OK" if not conn else conn)


if __name__ == "__main__":
    main()
