# ESP32-DevKitC V4 + 5× nRF24L01+ PA+LNA – Trägerplatine (100 × 100 mm)

[English version → README.en.md](README.en.md)

Fertigungsdateien, Stückliste, KiCad-10-Projekt und Dokumentation für eine Labor- und Testplatine:
Ein **ESP32-DevKitC V4** (38 Pin, WROOM-32E) steuert **fünf nRF24L01+ PA+LNA-Module** (SMA-Antenne),
dazu **OLED 0,96″ I²C**, **drei Taster** (OK / PREV / NEXT) und eine **USB-C-PD-Stromversorgung**
(PD-Trigger → Kippschalter → MP1584-Step-Down → 3,3 V für die Module; der ESP32 wird getrennt versorgt).

> ⚠️ **Nur für Labor- und Testzwecke** – Hobby-/Entwicklungsplatine, kein zertifiziertes Produkt.
> 2,4-GHz-Funk: lokale Bestimmungen beachten. nRF-Module vertragen max. 3,6 V → Step-Down **vor** dem Stecken auf 3,3 V messen.

![Bestückte 3D-Ansicht](ESP32_NRF24_3D_bestueckt_iso.png)

| Oben (bestückt) | Unten (Module von unten gesteckt) |
|---|---|
| ![Oben](ESP32_NRF24_3D_oben.png) | ![Unten](ESP32_NRF24_3D_unten.png) |

![Layout](ESP32_NRF24_Layout.png)

## Bestellen (JLCPCB)

1. **Leiterplatte**: `gerber/ESP32_NRF24_gerber.zip` bei JLCPCB hochladen → 100 × 100 mm, 2 Lagen, 1,6 mm, FR4,
   THT, runde Ecken R3 (Standard-Günstigststufe). Im ZIP: `F_Cu`, `B_Cu`, `F/B_Mask`, `F/B_Silkscreen`,
   `Edge_Cuts` sowie Excellon-Bohrdateien `PTH` / `NPTH`.
2. **Bestückung** (THT, optional): `BOM_JLCPCB_ESP32_NRF24.csv` + `CPL_JLCPCB_ESP32_NRF24.csv` im JLC-Assembly-Dialog.
   Die Module (nRF24, ESP32-DevKitC, OLED, PD-Trigger, MP1584) werden **nicht** von JLC bestückt, sondern
   gesteckt/verdrahtet; die LCSC-Spalte ist absichtlich leer (Teil pro Zeile auswählen). Alternativ alles selbst löten –
   es sind ausschließlich THT-Bauteile.
3. **Bauteile**: siehe [BOM_ESP32_NRF24.csv](BOM_ESP32_NRF24.csv) (komplette Liste unten).

## Bauteilliste (Auszug)

| Pos | Bauteil | Footprint / Raster | Menge |
|---|---|---|---|
| U1 | ESP32-DevKitC V4 (38 Pin, WROOM-32E) | 2×19, 2,54 mm, Reihen 25,40 mm | 1 |
| J1–J5 | nRF24L01+ PA+LNA (40,8 × 15,3 mm, SMA) | 2×4, 2,54 mm (Buchsenleiste auf B.Cu) | 5 |
| J8 | OLED 0,96″ I²C 128×64 (28,7 × 27,8 mm) | 1×4, 2,54 mm | 1 |
| SW1–SW3 | Taster 6 × 6 mm (OK, PREV, NEXT) | 4 Pins, 4,5 × 6,5 mm | 3 |
| SW4 | Kippschalter MTS-102 (1P2T, Raster 4,7 mm) | 3 Pins | 1 |
| PD1 | USB-C-PD-Trigger-Modul 28 × 11 mm (DIP 5 V) | 2-pol. Klemme 5,08 mm | 1 |
| A1 | MP1584EN Step-Down-Modul 22 × 17 mm | 4 Lötpads (2 je Ende) | 1 |
| C1–C6 | Elko 100 µF / 16 V, Ø 8 mm, Raster 2,5 mm | C1–C5 je nRF-Modul, C6 = ESP32 | 6 |
| R1–R5 | Widerstand 10 kΩ (Pull-up CSN → 3V3_MOD) | Raster 2,54 mm stehend | 5 |
| H1–H4 | M3-Bohrung Ø 3,2 mm (NPTH) | – | 4 |

## Aufbau und Anwendung

**Oberseite**: U1 ESP32 (USB-C unten an der Kante), J8 OLED, Taster SW1–SW3, SW4 Ein/Aus, PD1 (USB-C rechts an der Kante),
A1 MP1584, Elkos C1–C6, Pull-ups R1–R5. **Unterseite**: fünf nRF24-Module J1–J5 (J1 oben, J2/J3 rechts, J4/J5 unten),
SMA-Buchsen ragen über die Platinenkante, Antennen werden von außen angeschraubt. Module werden **von unten** gesteckt.

**Pinfolge nRF24 (Blick von unten auf die Platine = Modul-Draufsicht)**:
`1 GND · 2 VCC · 3 CE · 4 CSN · 5 SCK · 6 MOSI · 7 MISO · 8 IRQ` – Pin 1 ist das eckige Pad und auf B.Silk mit „1“ markiert.
Silk-Legende steht in jedem Modulrahmen (bevor das Modul gesteckt wird lesbar).

**Inbetriebnahme (Reihenfolge!)**:

1. PD1: DIP-Schalter auf **5 V** stellen; Klemme: VBUS → Pad „5V+“, GND → „GND“ (mit Aufdruck des Moduls vergleichen).
2. SW4: Pin 1 = PD_5V, Pin 2 (Mitte) = VIN5, Pin 3 frei → Kipphebel = Ein/Aus.
3. A1 (MP1584): IN+ / IN− an 5 V / GND (rechts), OUT+ / OUT− an 3V3_MOD / GND (links). **Poti zuerst auf 3,3 V**
   einstellen und am OUT+-Pad messen, **dann erst** die nRF-Module stecken (PA+LNA max. 3,6 V).
4. 3V3_ESP (ESP32-Pin 3V3, J2-1) ist nur mit C6 verbunden und **absichtlich nicht** mit 3V3_MOD gekoppelt –
   getrennte Versorgung: Module am MP1584, ESP32 über 5V-Pin (J2-19 = VIN5) oder eigenes USB-C.
   Das DevKitC V4 hat eine BAT760-Diode zwischen USB-VBUS und 5V-Pin → USB und VIN5 dürfen gleichzeitig anliegen.
   (SW4 aus + USB am ESP32 versorgt über den 5V-Pin auch den MP1584 – zum Testen; USB max. 500 mA.)
5. Module von unten aufstecken, Antennen aufschrauben, fertig.

**10-kΩ-Pull-ups (R1–R5)**: halten CSN der Module während Reset/Boot auf HIGH (Modul abgewählt, keine Zufallssendungen).

## Pinbelegung ESP32 – Blick von **unten** (B.Cu, Spalten vertauscht)

Bild: [ESP32_NRF24_PinTabelle_unten.png](ESP32_NRF24_PinTabelle_unten.png) · CSV: [ESP32_NRF24_PinTabelle_unten.csv](ESP32_NRF24_PinTabelle_unten.csv)

| Pin | links im Bild = J3 (Pad 101–119) | rechts im Bild = J2 (Pad 1–19) |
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
OLED: SCL = GPIO22, SDA = GPIO21 · Taster: OK = 25, PREV = 27, NEXT = 26.

## Prüfstand / Qualität

- **kicad-cli 10.0.9** (`pcb upgrade` → Format 20260206, DRC mit `--refill-zones`): **0 Fehler, 0 unverbundene Elemente**,
  2 Warnungen (Kupfersplitter in der F_Cu-Massefläche). Bericht: [DRC_ESP32.json](DRC_ESP32.json)
- **Generator-Prüfung**: 129 Pads, 510 Bahnsegmente, 201 Vias (0,8/0,4 mm); Router 0 Fehlschläge; eigene DRC, Silk- und
  Konnektivitätsprüfung 0 Konflikte; GND-Fläche F.Cu + B.Cu mit Thermal-Reliefs plus GND-Stich je Modul. [ESP32_NRF24_board.json](ESP32_NRF24_board.json)
- **Pad-Kontrolle mit pcbnew**: alle 129 Pads (Position, Netz, Lage F/B) stimmen mit dem Generator überein
  (inkl. der von unten gesteckten Module, `verify_board.py`).
- Regeln: 0,25 mm Clearance, 0,20 mm Mindestbahn, 0,30 mm Randabstand; Bahnen 0,2 mm (Signale) / 0,5 mm (GND) / 0,8 mm (3V3_MOD, VIN5, PD_5V).

## Dateien

| Datei | Inhalt |
|---|---|
| `gerber/ESP32_NRF24_gerber.zip` | **Fertigungsdaten zum Bestellen** (Gerber + Excellon + Job) |
| `BOM_ESP32_NRF24.csv`, `BOM_JLCPCB_*.csv`, `CPL_JLCPCB_*.csv` | Stücklisten, JLCPCB-Bestückung |
| `ESP32_NRF24_100x100.kicad_pcb` / `.kicad_pro` | KiCad-10-Platine (2 Lagen, THT, R3-Ecken, mit 3D-Modellen) |
| `models3d/m_<REF>.step` | 24 farbige 3D-Modelle der Bauteile (CadQuery, Datenblatt-Maße) |
| `ESP32_NRF24_3D.step` | STEP-Modell der bestückten Platine |
| `ESP32_NRF24_3D_*.png` | 3D-Ansichten (oben / unten / isometrisch, bestückt) |
| `ESP32_NRF24_Layout.png/.pdf` | Layoutzeichnung (2D, Maße, Silk) |
| `ESP32_NRF24_PinTabelle_unten.png/.csv` | Pin-Tabelle ESP32 von unten |
| `README_ESP32_NRF24.txt` | ausführliche ASCII-Beschreibung (Aufbau, Bestückung, Hinweise) |
| `esp32_board.py`, `make_3d_models.py`, `build_board.py`, `verify_board.py` | Generator, 3D-Modelle, Build-Pipeline, Pad-Prüfung |

## Selbst bauen

```bash
python make_3d_models.py     # 3D-Modelle (nur nötig bei Änderungen)
python esp32_board.py        # Layout + Routing + Silk + BOM/Pin-Tabelle
python build_board.py        # Upgrade -> DRC -> Gerber/Drill -> STEP -> 3D-Render (kicad-cli)
python verify_board.py       # Pad-Kontrolle (pcbnew)
```

Benötigt Python 3.12 mit `shapely`, `numpy`, `matplotlib`, `Pillow`, `cadquery` sowie KiCad 10 (`kicad-cli`,
KiCad-eigenes Python mit `pcbnew`).

## Hinweise / Haftung

Dieses Projekt ist für **Labor-, Versuchs- und Testaufbauten** gedacht (z. B. Mehrknoten-Funktests mit nRF24,
Reichweiten-/Antennentests, OLED-/Tasten-Bedienung, USB-C-PD-Versorgung). Es ist keine geprüfte Serienentwicklung:
Eigenverantwortung für Bestückung, Spannungen (max. 3,6 V an den Funkmodulen, 5 V PD-Ausgang), Polarität und
funkrechtliche Vorgaben. Keine Gewährleistung.
