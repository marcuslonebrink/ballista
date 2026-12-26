"""Compare the reproducible 016A tables to their 017 snapshots."""
import csv
import math
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1] / "simulation"


def matches(a, b):
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-6, abs_tol=1e-9)
    except ValueError:
        return False


def compare(name):
    old = root / name
    new = root / "016A" / "results" / name
    with old.open(newline="") as a, new.open(newline="") as b:
        rows = list(csv.reader(a))
        actual = list(csv.reader(b))
    if len(rows) != len(actual) or not rows or rows[0] != actual[0]:
        sys.exit(f"{name} row count or header mismatch")
    for line, (x, y) in enumerate(zip(rows, actual), 1):
        if len(x) != len(y) or not all(matches(i, j) for i, j in zip(x, y)):
            sys.exit(f"{name} difference on line {line}")
    kind = "byte-identical" if old.read_bytes() == new.read_bytes() else "within tolerance"
    print(name, len(rows) - 1, "rows", kind)


if __name__ == "__main__":
    for table in ("clock_calibrated_sweep", "direct_transient_metrics", "headroom", "hybrid_metrics"):
        compare(table + ".csv")
