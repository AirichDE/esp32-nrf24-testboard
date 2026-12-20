#!/usr/bin/env python3
"""Build-Pipeline ESP32_NRF24: Generator -> KiCad-10-Upgrade -> DRC -> Gerber/Drill -> STEP -> 3D-Render.
Aufruf:  python build_board.py            (alles)
         python build_board.py --no-gen   (nur kicad-cli Schritte)
"""
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KICAD = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = HERE / "ESP32_NRF24_100x100.kicad_pcb"
DRC = HERE / "DRC_ESP32.json"
GERBER = HERE / "gerber"


def run(*args, check=True):
    print("$", " ".join(str(a) for a in args[:6]), "...")
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print("   " + out.replace("\n", "\n   ")[:1500])
    if check and r.returncode != 0:
        raise SystemExit(f"FEHLER rc={r.returncode}: {' '.join(str(a) for a in args[:4])}")
    return r


def main():
    if "--no-gen" not in sys.argv:
        run(sys.executable, HERE / "esp32_board.py", check=True)
    # 1) KiCad-10-Format
    run(KICAD, "pcb", "upgrade", "--force", PCB)
    # 2) DRC inkl. Zonen fuellen + speichern
    run(KICAD, "pcb", "drc", "--format", "json", "--output", DRC,
        "--severity-error", "--severity-warning", "--refill-zones", "--save-board", PCB, check=False)
    if DRC.exists():
        d = json.loads(DRC.read_text(encoding="utf-8"))
        v, u = d.get("violations", []), d.get("unconnected_items", [])
        kinds = {}
        for x in v:
            kinds[x["type"]] = kinds.get(x["type"], 0) + 1
        print(f"KICAD-DRC: {len(v)} Verstoesse {kinds} | {len(u)} unverbundene Elemente")
        for x in v[:12]:
            print("   V:", x["type"], "-", x["description"][:110])
        for x in u[:12]:
            print("   U:", x["description"][:110])
    # 3) Gerber + Drill
    if GERBER.exists():
        for f in GERBER.iterdir():
            f.unlink()
    GERBER.mkdir(exist_ok=True)
    run(KICAD, "pcb", "export", "gerbers", "--output", GERBER,
        "--layers", "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts",
        "--check-zones", PCB)
    run(KICAD, "pcb", "export", "drill", "--output", GERBER, "--format", "excellon",
        "--excellon-units", "mm", "--excellon-separate-th", PCB)
    zpath = GERBER / "ESP32_NRF24_gerber.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(GERBER.iterdir()):
            if f.is_file() and f.suffix.lower() not in (".zip",) and f.name != zpath.name:
                z.write(f, f.name)
    print("   ZIP:", zpath.name, [f.name for f in sorted(GERBER.iterdir())])
    # 4) STEP
    run(KICAD, "pcb", "export", "step", "--output", HERE / "ESP32_NRF24_3D.step", "--force", PCB)
    # 5) 3D-Render (oben / unten / schraeg, bestueckt mit 3D-Modellen)
    run(KICAD, "pcb", "render", "--output", HERE / "ESP32_NRF24_3D_oben.png", "--width", "1700",
        "--height", "1700", "--side", "top", "--quality", "high", "--floor", PCB)
    run(KICAD, "pcb", "render", "--output", HERE / "ESP32_NRF24_3D_unten.png", "--width", "1700",
        "--height", "1700", "--side", "bottom", "--quality", "high", "--floor", PCB)
    run(KICAD, "pcb", "render", "--output", HERE / "ESP32_NRF24_3D_bestueckt_iso.png", "--width", "1900",
        "--height", "1500", "--side", "top", "--quality", "high", "--floor",
        "--rotate", "-38,0,-38", "--zoom", "0.92", PCB)
    print("FERTIG.")


if __name__ == "__main__":
    main()
