# ESP32-DevKitC V4 + 5× nRF24L01+ PA+LNA – Carrier Board (100 × 100 mm)

[Deutsche Version → README.md](README.md)

Fabrication files, bill of materials, KiCad 10 project and documentation for a lab/test carrier board:
an **ESP32-DevKitC V4** (38-pin, WROOM-32E) controls **five nRF24L01+ PA+LNA modules** (SMA antennas),
plus a **0.96″ I²C OLED**, **three push buttons** (OK / PREV / NEXT) and a **USB-C PD power supply**
(PD trigger → toggle switch → MP1584 buck → 3.3 V for the modules; the ESP32 is powered separately).

> ⚠️ **For laboratory and test use only** – hobby/development board, not a certified product.
> 2.4 GHz radio: follow local regulations. nRF modules are rated 3.6 V max → set the buck to 3.3 V and **measure before** plugging in the modules.

![Assembled 3D view](ESP32_NRF24_3D_bestueckt_iso.png)

| Top (assembled) | Bottom (modules plugged from below) |
|---|---|
| ![Top](ESP32_NRF24_3D_oben.png) | ![Bottom](ESP32_NRF24_3D_unten.png) |

![Layout](ESP32_NRF24_Layout.png)

## Ordering (JLCPCB)

1. **PCB**: upload `gerber/ESP32_NRF24_gerber.zip` to JLCPCB → 100 × 100 mm, 2 layers, 1.6 mm FR4, THT,
   rounded corners R3 (standard cheapest option). The ZIP contains `F.Cu`, `B.Cu`, `F/B.Mask`, `F/B.Silkscreen`,
   `Edge.Cuts` plus Excellon drill files `PTH` / `NPTH`.
2. **Assembly** (THT, optional): `BOM_JLCPCB_ESP32_NRF24.csv` + `CPL_JLCPCB_ESP32_NRF24.csv` in the JLC assembly dialog.
   The modules (nRF24, ESP32-DevKitC, OLED, PD trigger, MP1584) are **not** placed by JLC – they are plugged in / wired
   by hand; the LCSC column is intentionally empty (pick a part per line). Alternatively solder everything yourself –
   all parts are THT.
3. **Parts**: see [BOM_ESP32_NRF24.csv](BOM_ESP32_NRF24.csv) (full list below).

## Bill of materials (excerpt)

| Ref | Part | Footprint / pitch | Qty |
|---|---|---|---|
| U1 | ESP32-DevKitC V4 (38-pin, WROOM-32E) | 2×19, 2.54 mm, rows 25.40 mm apart | 1 |
| J1–J5 | nRF24L01+ PA+LNA (40.8 × 15.3 mm, SMA) | 2×4, 2.54 mm (female socket on B.Cu) | 5 |
| J8 | 0.96″ I²C OLED 128×64 (28.7 × 27.8 mm) | 1×4, 2.54 mm | 1 |
| SW1–SW3 | 6 × 6 mm tactile switch (OK, PREV, NEXT) | 4 pins, 4.5 × 6.5 mm | 3 |
| SW4 | Toggle switch MTS-102 (SPDT 1P2T, 4.7 mm pitch) | 3 pins | 1 |
| PD1 | USB-C PD trigger module 28 × 11 mm (DIP set to 5 V) | 2-pin terminal 5.08 mm | 1 |
| A1 | MP1584EN buck module 22 × 17 mm | 4 solder pads (2 per end) | 1 |
| C1–C6 | Electrolytic cap 100 µF / 16 V, Ø 8 mm, 2.5 mm pitch | C1–C5 one per nRF module, C6 = ESP32 | 6 |
| R1–R5 | Resistor 10 kΩ (CSN pull-up → 3V3_MOD) | 2.54 mm, vertical | 5 |
| H1–H4 | M3 mounting holes Ø 3.2 mm (NPTH) | – | 4 |

## Assembly and use

**Top side**: U1 ESP32 (USB-C at the bottom edge), J8 OLED, buttons SW1–SW3, SW4 power switch, PD1 (USB-C at the right edge),
A1 MP1584, caps C1–C6, pull-ups R1–R5. **Bottom side**: five nRF24 modules J1–J5 (J1 top, J2/J3 right, J4/J5 bottom);
the SMA jacks overhang the board edge and the antennas are screwed on from the outside. Modules are plugged in **from below**.

**nRF24 pin order (looking at the bottom side = module top view)**:
`1 GND · 2 VCC · 3 CE · 4 CSN · 5 SCK · 6 MOSI · 7 MISO · 8 IRQ` – pin 1 is the square pad and marked “1” on B.Silk.
The silk legend is printed inside each module outline (readable before plugging the module in).

**Bring-up (in this order!)**:

1. PD1: set the DIP switch to **5 V**; terminal: VBUS → pad “5V+”, GND → “GND” (compare with the module's own print).
2. SW4: pin 1 = PD_5V, pin 2 (centre) = VIN5, pin 3 unused → toggle = on/off.
3. A1 (MP1584): IN+ / IN− to 5 V / GND (right), OUT+ / OUT− to 3V3_MOD / GND (left). **Set the pot to 3.3 V first**
   and measure at the OUT+ pad, **then** plug in the nRF modules (PA+LNA max. 3.6 V).
4. 3V3_ESP (ESP32 pin 3V3, J2-1) is connected only to C6 and **deliberately not** tied to 3V3_MOD –
   separate rails: modules on the MP1584, ESP32 via its 5 V pin (J2-19 = VIN5) or its own USB-C.
   The DevKitC V4 has a BAT760 diode between USB VBUS and the 5 V pin → USB and VIN5 may be connected at the same time.
   (SW4 off + USB on the ESP32 also feeds the MP1584 through the 5 V pin – handy for bench tests; USB is limited to 500 mA.)
5. Plug the modules in from below, screw on the antennas – done.

**10 kΩ pull-ups (R1–R5)**: hold each module's CSN high during reset/boot (module deselected, no spurious transmissions).

## ESP32 pinout – view from **below** (B.Cu, columns swapped)

Image: [ESP32_NRF24_PinTabelle_unten.png](ESP32_NRF24_PinTabelle_unten.png) · CSV: [ESP32_NRF24_PinTabelle_unten.csv](ESP32_NRF24_PinTabelle_unten.csv)

| Pin | left in view = J3 (pad 101–119) | right in view = J2 (pad 1–19) |
|---|---|---|
| 1 | GND | 3V3_ESP → C6.1 |
| 2 | GPIO23 → N3_CE (J3.3) | EN |
| 3 | GPIO22 → SCL (J8.2) | GPIO36 VP |
| 4 | GPIO1 TX | GPIO39 VN |
| 5 | GPIO3 RX | GPIO34 |
| 6 | GPIO21 → SDA (J8.1) | GPIO35 |
| 7 | GND | GPIO32 → N5_CSN (J5.4, R5.2) |
| 8 | GPIO19 → N3_CSN (J3.4, R3.2) | GPIO33 → N5_CE (J5.3) |
| 9 | GPIO18 → N2_CE (J2.3) | GPIO25 → BTN_OK (SW1) |
| 10 | GPIO5 → N4_CE (J4.3) | GPIO26 → BTN_NEXT (SW3) |
| 11 | GPIO17 → N2_CSN (J2.4, R2.2) | GPIO27 → BTN_PREV (SW2) |
| 12 | GPIO16 → N1_CE (J1.3) | GPIO14 → SCK (J1–J5.5) |
| 13 | GPIO4 → N4_CSN (J4.4, R4.2) | GPIO12 → MISO (J1–J5.7) |
| 14 | GPIO0 | GND |
| 15 | GPIO2 | GPIO13 → MOSI (J1–J5.6) |
| 16 | GPIO15 → N1_CSN (J1.4, R1.2) | GPIO9 SD2 |
| 17 | GPIO8 SD1 | GPIO10 SD3 |
| 18 | GPIO7 SD0 | GPIO11 CMD |
| 19 | GPIO6 CLK | 5V/VIN → VIN5 (A1.1, SW4.2) |

SPI (HSPI): SCK = GPIO14, MISO = GPIO12, MOSI = GPIO13 · CE/CSN: nRF1 16/15, nRF2 18/17, nRF3 23/19, nRF4 5/4, nRF5 33/32
OLED: SCL = GPIO22, SDA = GPIO21 · Buttons: OK = 25, PREV = 27, NEXT = 26.

## Verification

- **kicad-cli 10.0.9** (`pcb upgrade` → format 20260206, DRC with `--refill-zones`): **0 errors, 0 unconnected items**,
  2 warnings (copper sliver in the F.Cu ground pour). Report: [DRC_ESP32.json](DRC_ESP32.json)
- **Generator checks**: 129 pads, 510 track segments, 201 vias (0.8/0.4 mm); router 0 failures; own DRC, silk and
  connectivity checks 0 conflicts; GND pour on F.Cu + B.Cu with thermal reliefs plus one GND stub per module. [ESP32_NRF24_board.json](ESP32_NRF24_board.json)
- **pcbnew pad check**: all 129 pads (position, net, layer F/B) match the generator
  (including the bottom-mounted modules, `verify_board.py`).
- Rules: 0.25 mm clearance, 0.20 mm min track, 0.30 mm edge clearance; tracks 0.2 mm (signals) / 0.5 mm (GND) / 0.8 mm (3V3_MOD, VIN5, PD_5V).

## Files

| File | Content |
|---|---|
| `gerber/ESP32_NRF24_gerber.zip` | **Fabrication data for ordering** (Gerber + Excellon + job file) |
| `BOM_ESP32_NRF24.csv`, `BOM_JLCPCB_*.csv`, `CPL_JLCPCB_*.csv` | Bill of materials, JLCPCB assembly |
| `ESP32_NRF24_100x100.kicad_pcb` / `.kicad_pro` | KiCad 10 board (2 layers, THT, R3 corners, with 3D models) |
| `models3d/m_<REF>.step` | 24 coloured 3D part models (CadQuery, datasheet dimensions) |
| `ESP32_NRF24_3D.step` | STEP model of the assembled board |
| `ESP32_NRF24_3D_*.png` | 3D views (top / bottom / isometric, assembled) |
| `ESP32_NRF24_Layout.png/.pdf` | 2D layout drawing |
| `ESP32_NRF24_PinTabelle_unten.png/.csv` | ESP32 pin table, view from below |
| `README_ESP32_NRF24.txt` | detailed ASCII description (German) |
| `esp32_board.py`, `make_3d_models.py`, `build_board.py`, `verify_board.py` | generator, 3D models, build pipeline, pad check |

## Rebuild

```bash
python make_3d_models.py     # 3D models (only needed after changes)
python esp32_board.py        # layout + routing + silk + BOM/pin table
python build_board.py        # upgrade -> DRC -> Gerber/drill -> STEP -> 3D render (kicad-cli)
python verify_board.py       # pad check (pcbnew)
```

Requires Python 3.12 with `shapely`, `numpy`, `matplotlib`, `Pillow`, `cadquery`, and KiCad 10 (`kicad-cli`,
KiCad's own Python with `pcbnew`).

## Notes / liability

This project is intended for **lab, prototyping and test setups** (e.g. multi-node nRF24 functional tests,
range/antenna tests, OLED/button UI, USB-C PD supply). It is not a certified production design: you are responsible for
assembly, voltages (max. 3.6 V on the radio modules, 5 V PD output), polarity and radio regulations. No warranty.
