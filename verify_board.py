import json, sys
sys.path.insert(0, r"C:\Users\AIRICH\Documents\Esp32")
import esp32_board as m

bp = {(d["ref"], d["pin"]): d for d in json.load(open(r"C:\Users\AIRICH\AppData\Local\hermes\cache\scratch\board_pads_dump.json"))}
errs = 0
n = 0
for p in m.PADS:
    key = (p.ref, p.pin)
    if key not in bp:
        print("FEHLT", key); errs += 1; continue
    d = bp[key]
    n += 1
    if abs(d["x"] - p.x) > 0.002 or abs(d["y"] - p.y) > 0.002:
        print("POS-FEHLER", key, (p.x, p.y), (d["x"], d["y"])); errs += 1
    if not p.npth and d["net"] != p.net:
        print("NET-FEHLER", key, p.net, d["net"]); errs += 1
    exp_layer = "B.Cu" if p.ref in m.MODS else "F.Cu"
    if d["layer"] != exp_layer:
        print("LAGE-FEHLER", key, exp_layer, d["layer"]); errs += 1
print("Pad-Pruefung:", n, "Pads (inkl. NPTH), Fehler:", errs)
print("J2 Pins (Blick von unten: x_view=100-x):")
for pin in "12345678":
    pp = next(p for p in m.PADS if p.ref == "J2" and p.pin == pin)
    print(f"  {pin}: board=({pp.x:.2f},{pp.y:.2f}) view=({100 - pp.x:.2f},{pp.y - 0.0:.2f}) net={pp.net}")
j = json.load(open(r"C:\Users\AIRICH\Documents\Esp32\ESP32_NRF24_board.json", encoding="utf-8"))
print("GEN:", {k: j[k] for k in ("pads", "tracks", "track_segments", "vias", "router_failed", "drc_ok", "silk_ok", "connectivity_bad")})
d = json.load(open(r"C:\Users\AIRICH\Documents\Esp32\DRC_ESP32.json", encoding="utf-8"))
from collections import Counter
print("KICAD-DRC:", len(d["violations"]), Counter(x["type"] for x in d["violations"]), "severity", Counter(x.get("severity") for x in d["violations"]), "unconnected:", len(d["unconnected_items"]))
