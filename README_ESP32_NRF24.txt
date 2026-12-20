ESP32-DevKitC V4 + 5x nRF24L01+ PA+LNA  -  Traegerplatine 100 x 100 mm (Neuaufbau)
====================================================================================

Dateien
-------
  esp32_board.py                 Generator (Layout, Router, Silk, Pruefungen, BOM/CPL/Pin-Tabelle)
  make_3d_models.py              erzeugt die 3D-Modelle (STEP, farbig) in models3d/ (CadQuery)
  models3d/m_<REF>.step          24 vereinfachte Bauteil-Modelle (Groessen nach Datenblatt)
  build_board.py                 Build-Pipeline: Generator -> kicad-cli upgrade -> DRC -> Gerber -> STEP -> Render
  verify_board.py                Pad-Kontrolle gegen KiCad-Datei (pcbnew)
  ESP32_NRF24_100x100.kicad_pcb  KiCad-10-Platine (Format 20260206, 2 Lagen, 1,6 mm, R3-Ecken),
                                 mit 3D-Modell-Verweisen (model ${KIPRJMOD}/models3d/m_<REF>.step)
  ESP32_NRF24_100x100.kicad_pro  Projektregeln (min_clearance 0,25 / min_track 0,20 / Rand 0,30)
  ESP32_NRF24_3D.step            STEP-Modell der bestueckten Platine
  ESP32_NRF24_3D_oben.png / _unten.png   bestueckte 3D-Ansicht (oben / unten)
  ESP32_NRF24_3D_bestueckt_iso.png       bestueckte 3D-Ansicht schraeg (Isometrie)
  ESP32_NRF24_Layout.png / .pdf  Layoutzeichnung (F.Cu durchgezogen, B.Cu gestrichelt, F.Silk weiss, B.Silk hellblau)
  ESP32_NRF24_PinTabelle_unten.png / .csv Pin-Tabelle des ESP32, Blick von UNTEN (B.Cu)
  BOM_ESP32_NRF24.csv            Stueckliste (lesbar)
  BOM_JLCPCB_ESP32_NRF24.csv     Bestueckliste JLCPCB-Format
  CPL_JLCPCB_ESP32_NRF24.csv     Pick&Place (nur THT-Bauteile; Module werden gesteckt)
  DRC_ESP32.json                 kicad-cli-DRC-Bericht (0 Fehler, 0 unverbundene Elemente, 4 Warnungen)
  ESP32_NRF24_board.json         Pruefbericht des Generators (DRC, Silk, Konnektivitaet, Pads)
  gerber/                        Gerber (F/B Cu, F/B Mask, F/B Silk, Edge_Cuts), Excellon PTH/NPTH, ZIP
  gerber/ESP32_NRF24_gerber.zip  fertiges JLCPCB-Upload-ZIP

Aufbau (100 x 100 mm, 2 Lagen, THT, JLCPCB-Guenstigstufe)
-----------------------------------------------------------
OBERSEITE (F.Cu) - Bedienung und Strom:
  U1   ESP32-DevKitC V4 (38 Pin, WROOM-32E), USB-C unten an der Platinenkante,
       Antenne oben. Pfostenreihen 25,40 mm auseinander, Pin 1 (3V3) oben.
  J8   OLED 0,96" I2C (28,7 x 27,8 mm), Anschlussleiste unten: SDA SCL VCC GND
  SW1  OK (GPIO25)    SW2 PREV (GPIO27)    SW3 NEXT (GPIO26)   6x6-mm-Taster
  PD1  USB-C-PD-Trigger-Modul 28x11 mm, USB-C-Buchse rechts an der Platinenkante
  SW4  Kippschalter MTS-102 (3 Pins, 4,7 mm): 1=PD_5V 2=VIN5(COM) 3=frei  -> EIN/AUS
  A1   MP1584EN Step-Down-Modul 22x17 mm: IN+ = 5 V (VIN5), OUT+ = 3V3_MOD
  C6   100 uF an 3V3_ESP (nur ESP32)      C1..C5  100 uF je nRF24 direkt am Header
  R1..R5  10 k Pull-up CSN1..CSN5 -> 3V3_MOD (Module bei Reset nicht aktiv)
  H1..H4  Montagebohrungen M3 (3,2 mm)

UNTENSEITE (B.Cu) - 5x nRF24L01+ PA+LNA (40,8 x 15,3 mm, SMA am Ende):
  J1 oben (Antenne nach oben)   J2/J3 rechts (Antenne nach rechts)   J4/J5 unten (Antenne nach unten)
  Module werden von UNTEN gesteckt (Buchsenleisten auf B.Cu), die SMA-Buchsen liegen an
  der Platinenkante, die Antennen werden von aussen angeschraubt.
  Pinfolge des Moduls (Draufsicht Modul = Blick von unten auf die Platine):
     1 GND   2 VCC   3 CE   4 CSN   5 SCK   6 MOSI   7 MISO   8 IRQ
  Raster 2,54 mm; Spalten 1,9 / 4,44 mm von der Kopfkante, 4 Reihen mittig auf der
  15,3-mm-Breite (+/-3,81 / +/-1,27 mm) - Masse aus der Modul-Masszeichnung.

Stromversorgung - WICHTIG vor dem Bestuecken lesen
--------------------------------------------------
 1. PD1: DIP-Schalter auf 5 V stellen. Klemme: VBUS -> Pad "5V+" (Pin 1 = PD_5V),
    GND -> Pad "GND" (Pin 2).  (Beschriftung des Moduls mit unseren Lötpads vergleichen!)
 2. SW4 (Kippschalter) schaltet 5 V auf VIN5: PD_5V -> SW4.1, SW4.2 -> VIN5 (ESP32 5V-Pin
    J2-19 und MP1584 IN+).
 3. A1 (MP1584): Modul-Pads mit kurzen Draehten an die 4 Lötpads: IN+ / IN- (rechts) an
    5 V / GND, OUT+ / OUT- (links) an 3V3_MOD / GND.
    POTI VOR DEM STECKEN DER nRF-MODULE AUF 3,3 V EINSTELLEN und am OUT+-Pad messen!
    (PA+LNA-Module vertragen max. 3,6 V.)
 4. 3V3_ESP (ESP32-Pin 3V3, J2-1) ist NUR mit C6 verbunden und absichtlich NICHT mit
    3V3_MOD verbunden (getrennte Versorgung; der ESP32 versorgt sich ueber 5 V/USB,
    die Module haengen am MP1584).
 5. Stromaufnahme: 5 Module x ca. 115 mA Sende-Peak + OLED ca. 20 mA -> 3V3_MOD ca. 0,7 A.

Loeten / Montage
----------------
 1. THT-Bauteile von oben: U1-Buchsenleisten (2x 1x19), J8 (1x4), SW1..SW3, C1..C6
    (+ an 3V3_MOD: C1..C5 "+" = Pin 1, C6 "+" = Pin 1), R1..R5, PD1 (2-pol Klemme),
    SW4, A1 (4 Draehte), dann von unten: J1..J5 Buchsenleisten 1x4 / 2x4.
    HINWEIS: J1..J5 sind normale 2x4-Buchsenleisten (2,54 mm) auf der Unterseite.
 2. Erst nach 3V3-Messung die 5 nRF-Module von unten aufstecken (Pin 1 = GND ist das
    eckige Pad, auf B.Silk mit "1" markiert).
 3. Antennen (SMA) von aussen an die ueberstehenden SMA-Buchsen schrauben.

Silkscreen
----------
  Oben: Pin-Beschriftung des ESP32 (GPIO/Netz), OLED-Pins (SDA SCL VCC GND),
  Taster (OK/PREV/NEXT + SW1..SW3), J1..J5 mit Pin-Legende (1 GND 2 VCC / 3 CE 4 CSN /
  5 SCK 6 MOSI / 7 MISO 8 IRQ), C1..C6 mit "+", R1..R5, A1 mit OUT+/OUT-/IN+/IN- und
  "Poti: erst 3V3 messen!", PD1 mit 5V+/GND und "DIP: 5V", SW4 "EIN/AUS".
  Unten: Modulumrisse J1..J5, SMA-Bereich, Pin-Legende (lesbar beim Stecken von unten),
  "1"-Markierung an Pin 1 (zusaetzlich eckiges Lötpad).

Routing / Pruefung
------------------
  - 0,2 mm Signale, 0,8 mm 3V3_MOD/VIN5/PD_5V, 0,5 mm GND-Stiche, Vias 0,8/0,4 mm.
  - GND: Kupferflaeche auf F.Cu und B.Cu (Thermal-Reliefs) + GND-Stich je Modul
    (Pin 1 -> Elko Ck.2).
  - Generator-Pruefung: DRC 0, Silk 0, Konnektivitaet 0 (alle Netze ausser GND ueber
    Bahnen; GND ueber Flaeche + Stiche).
  - kicad-cli-DRC (--refill-zones): 0 Fehler, 0 unverbundene Elemente, 4 Warnungen
    (2x Kupfersplitter F.Cu in der Masseflaeche, 2x Silk-Abstand) - alle "warning".
  - Pad-Kontrolle mit pcbnew: alle 129 Pads (Position, Netz, Lage F/B) stimmen mit dem
    Generator ueberein (verify_board.py), insbesondere die von unten gesteckten Module.

Bauen
-----
  python make_3d_models.py   (nur noetig, wenn sich Bauteil-Modelle aendern)
  python esp32_board.py      (Generator, ca. 1 min)
  python build_board.py      (komplett inkl. kicad-cli: Upgrade -> DRC -> Gerber/Drill -> STEP -> Render)
  kicad-cli-Pfad: C:\Program Files\KiCad\10.0\bin\kicad-cli.exe  (KiCad 10.0.9)

3D-Ansicht (bestueckt)
----------------------
  Alle Footprints tragen ein (model "${KIPRJMOD}/models3d/m_<REF>.step"). Die Modelle sind
  vereinfachte, farbige Nachbauten mit den Datenblatt-Massen (ESP32-DevKitC mit WROOM und
  USB-C, OLED mit Glas, nRF24 PA+LNA mit SMA-Buchse und Schirmblech, PD-Trigger mit
  Schraubklemme/USB-C/DIP, MP1584 mit Induktor/Poti, Elkos, Widerstaende, Taster, Kippschalter).
  In KiCad: Ansicht -> 3D-Viewer zeigt die bestueckte Platine; "3D-Ansicht" (kicad-cli render)
  liegt als PNG bei (oben, unten, isometrisch).  Module J1..J5 sitzen auf der Unterseite,
  ihre SMA-Buchsen ragen an den Kanten heraus.
