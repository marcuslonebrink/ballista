# Reproduce Engineering 016A

Use a fresh checkout on Linux in a path without spaces. Tested with Python 3.12.16 and the ngspice 44.2 shared library (`libngspice.so.0`). Keep Python assertions enabled. From the repository root run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r simulation/016A/requirements.txt
sh simulation/016A/reproduce.sh
python3 tools/check_results.py
```

The six stages generate analog sweeps, clock calibration, transient runs, headroom diagnostics, sampled delay responses and summary plots. Generated audio, plots, SPICE decks and raw data stay local under 016A. Use the CSVs here as frozen references. The comparator tests four numerical tables, not physical performance. Different numerical libraries may yield small differences.

The model reads a frozen KiCad XML export, not the live PCB. Its source path is relative. The parts list contains only the four columns consumed by the model. Re-export and review the netlist, reference mapping and model assumptions before analysing a changed design. Clock proxies are assumptions. Stop conditions are part of the results.

See the [original report](../docs/engineering/SIMULATION_016A_REPORT.md) and [open questions](../reviews/018.md).
