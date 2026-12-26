# TONITRUS AUDIO — BALLISTA
## Quad BBD Analog Reverb · Engineering 014A · 2026-12-21

**HOLD — electrical design review completed; SPQR silkscreen added; not released for manufacturing.** No quote upload, supplier inquiry, order or purchase.

### Current editable design
- `project/BALLISTA_MAIN_4L_SPQR_014A.kicad_pcb` + matching .kicad_pro: main PCB, four copper layers, 96 × 112 mm.
- `project/BALLISTA_PANEL_2L_MECH_013.kicad_pcb` + matching .kicad_pro: unchanged panel PCB, two layers, 96 × 112 mm.
- `project/BALLISTA.kicad_pro` + schematic hierarchy and local libraries: unchanged circuit.
- `mechanical/`: 013 nominal faceplate (20HP, 101.30 × 128.50 mm, 15 holes) and assembly envelope. HOLD geometry only; user discussion of design and material next. No final panel finish, material decision or artwork.

### 014A update
- Rear silkscreen adds mirrored SPQR, 1.7 mm character height / 0.22 mm stroke at (148,169) mm in KiCad coordinates. No overlap with 013 component envelope estimate. Direct serialized board diff adds exactly one gr_text; no copper, tracks, fills, pad, schematic or placement change. Fresh DRC reports zero violations/opens.
- See `results/BALLISTA_baksida_014A.png` (actual KiCad bottom render of **unassembled PCB**, annotated J6 and -12 V end). Green is a rendering setting, not a selection of final solder mask.
- Mandatory pre-order simulation gate defined in `PREORDER_SIMULATION_GATE.md`; not yet run.

### 014 results
- Local reroute of /BBD 2/OUT1_2 and MIX_OUT removes 4.999 mm estimated unshielded adjacent-layer overlap/proximity within 1 mm of timing traces. 21 mm additional total trace, two additional vias. No placement/pad/component/schematic changes. R9 long input track (99.379 mm, In2) retained after no free placement candidates in conservative local search. Measure actual crosstalk.
- Fresh KiCad 10.0.8 ERC and main/panel DRC all report zero violations/opens; stricter via-centre rerun also passes. Inherited project rule exclusions documented. 687 logical pins agree with fresh schematic netlist; exact two-board mapping, four independent clock pairs, matrix and power pins checked. No measured sound, current, calibration or stability.
- BOM 229 installed electronic reference designators, 50 candidate MPNs; additional 14 sockets, hardware, panel and ribbon cable. 7 directly on procurement hold; all require actual PCBWay sourcing confirmation. Exact 16V electrolytic spec unchanged; new conditional Panasonic 50V candidate, Rubycon EOL issue noted. No alternate approved or applied.

### Review files
- `ELECTRONICS_REVIEW_014.md`: full review in Swedish.
- `results/electrical_audit_014.json`, `verification_014.net.xml`, `DRC_*_014.json`, `ERC_014.json`.
- `results/analogue_audit_{baseline,final}_014.json`, proximity and net geometry CSVs, route trial/placement records.
- `procurement/bom_review_grouped_014.csv`, `refdes_candidates.csv`, `assembly_items.csv`, `release_blockers_014.csv`, `SOURCES.md`.
- `project/audit_014.py` reproduces invariant checks using saved fresh reports. Historical CAD and generators are retained only as prior design evidence; do not rerun historical generators over current routed files.

