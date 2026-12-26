# Engineering 017 · Quotation and DFM review only

**HOLD. No order or production approval.** The 29 CAM files under [017-RFQ](017-RFQ/) are a snapshot. Board changes require fresh exports. Read the notes in each directory before interpreting the layers. The assembly CSVs in 01_MAIN and 02_CONTROL contain candidate parts.

## Rebuild the Impetus panel

Use Inkscape, Python 3, NumPy, SciPy and Pillow. From the root run

```sh
python3 tools/build_faceplate.py
diff -qr build/faceplate/CAM manufacturing/017-RFQ/03_FACEPLATE/CAM
```

The generator reads the [outlined ink](../mechanical/artwork/front_ink_path.svg) and [drill coordinates](../mechanical/faceplate_drill_013.csv). All output stays under build/faceplate. Review the [process notes](017-RFQ/03_FACEPLATE/PROCESS_EN.md) and check a physical print proof.
