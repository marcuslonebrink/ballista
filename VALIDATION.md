# Validation record · 2026-12-26

**HOLD for fabrication.** The checks below establish CAD consistency and numerical reproducibility. Actual clock rate, transistor spread, CV stability, distortion, heat, noise and fit still need bench evidence.

| Check | Result | Scope |
| --- | --- | --- |
| 017 checksums | Pass | Original technical selection in archive/SHA256SUMS |
| KiCad 10.0.8 schematic ERC | 0 reported violations | [Archived ERC settings](docs/engineering/ERC_017.json) |
| KiCad 10.0.8 PCB DRC | 0 reported violations and 0 unconnected items on each board | [Main](docs/engineering/DRC_MAIN.json) and [control](docs/engineering/DRC_CONTROL.json), project exclusions retained |
| Panel regeneration | All seven CAM files byte-identical | Inkscape 1.4, Pillow 13.0.0, [instructions](manufacturing/README.md) |
| 016A clean run | Four CSVs byte-identical, 227 data rows | [Reproduction steps](simulation/README.md) |

The rerun used only the published model inputs. The clock sweep had 192 rows, direct transient metrics 3, headroom 6 and hybrid metrics 26. The hybrid results include simulated runaway cases. Reproducing those rows does not resolve the [stability review](reviews/018.md).

Run from a fresh checkout with KiCad on the path

```sh
sha256sum -c archive/SHA256SUMS
sha256sum -c archive/018-evidence.sha256
mkdir -p build
kicad-cli sch erc --format json -o build/erc.json hardware/BALLISTA.kicad_sch
for pcb in hardware/*.kicad_pcb; do
  kicad-cli pcb drc --format json -o "build/$(basename "$pcb").json" "$pcb"
done
```

Check each JSON report for ignored rules and violations. Recheck after changes to the layout or libraries.
