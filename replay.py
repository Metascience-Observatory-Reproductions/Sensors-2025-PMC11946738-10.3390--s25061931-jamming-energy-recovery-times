"""Replay the supplementary data of Del-Valle-Soto et al., Sensors 2025, 25(6), 1931, from MATLAB's
default random stream (Mersenne Twister, seed 5489), using NumPy only.

MATLAB's `rand` after `rng('default')` gives the same doubles as NumPy's legacy
`RandomState(5489).random_sample()`; that stream has not changed between NumPy versions.

Every one of the 18 supplementary files (sensors-25-01931-s001.zip, folder Datav2/) is 207 consecutive
draws of that one stream, mapped as
    a + b * u                      (energy and resilience files, printed to 4 decimals)
    lo - 1 + ceil((hi - lo + 1) * u)   (retransmission files, integers lo..hi)
The published value of a cell is "reproduced" when it equals the generated value rounded as printed
(4 decimals, or the integer). Cells that do not reproduce are written to not_reproduced.csv.

Run:  python replay.py     (writes compare.csv and not_reproduced.csv; exit status 0 on success)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 207

# file: (first stream position, 0-based; recipe)
RECIPES = {
    "Energy-BLE-simple":               (0,    ("uniform", 0.0, 1.0)),
    "Energy-BLE-Lora-mit":             (0,    ("uniform", 0.0, 0.2)),
    "Retransmissions-BLE-Lora-mit":    (207,  ("randi", 3, 5)),
    "Resilience-BLE-Lora-mit":         (414,  ("uniform", 4.0, 4.0)),
    "Retransmissions-BLE-simple":      (639,  ("randi", 1, 8)),
    "Resilience-BLE-simple":           (846,  ("uniform", 3.5, 8.5)),
    "Energy-Lora-simple":              (1881, ("uniform", 0.0, 1.1)),
    "Retransmissions-Lora-simple":     (2088, ("randi", 3, 10)),
    "Resilience-Lora-simple":          (2295, ("uniform", 4.0, 12.0)),
    "Energy-BLE-Lora-simple":          (3123, ("uniform", 0.0, 0.5)),
    "Retransmissions-BLE-Lora-simple": (3330, ("randi", 2, 7)),
    "Resilience-BLE-Lora-simple":      (3537, ("uniform", 4.0, 5.0)),
    "Energy-BLE-mit":                  (3744, ("uniform", 0.0, 0.3)),
    "Retransmissions-BLE-mit":         (3951, ("randi", 2, 9)),
    "Resilience-BLE-mit":              (4158, ("uniform", 5.0, 5.0)),
    "Energy-Lora-mit":                 (4365, ("uniform", 0.0, 0.3)),
    "Retransmissions-Lora-mit":        (4572, ("randi", 3, 8)),
    "Resilience-Lora-mit":             (4779, ("uniform", 5.0, 7.0)),
}

# Number of cells per file that do not equal the generated value (documented in the README,
# "Not explained"); replay.py fails if the count changes.
EXPECTED_NOT_REPRODUCED = {
    "Energy-BLE-simple": 3, "Energy-BLE-mit": 14, "Energy-Lora-simple": 12, "Energy-Lora-mit": 12,
    "Energy-BLE-Lora-simple": 20, "Energy-BLE-Lora-mit": 15,
    "Retransmissions-BLE-simple": 0, "Retransmissions-BLE-mit": 2, "Retransmissions-Lora-simple": 2,
    "Retransmissions-Lora-mit": 5, "Retransmissions-BLE-Lora-simple": 2, "Retransmissions-BLE-Lora-mit": 0,
    "Resilience-BLE-simple": 0, "Resilience-BLE-mit": 3, "Resilience-Lora-simple": 2,
    "Resilience-Lora-mit": 5, "Resilience-BLE-Lora-simple": 7, "Resilience-BLE-Lora-mit": 0,
}

# --- the stream: one MATLAB session after rng('default') ------------------------------------
u = np.random.RandomState(5489).random_sample(4986)   # MATLAB: rng('default'); u = rand(4986, 1)


def generate(name):
    start, recipe = RECIPES[name]
    draws = u[start:start + N]
    if recipe[0] == "uniform":
        _, a, b = recipe
        return a + b * draws
    _, lo, hi = recipe
    return lo - 1 + np.ceil((hi - lo + 1) * draws)


def printed(name, g):
    """The generated value rounded as the file prints it."""
    return float(int(g)) if RECIPES[name][1][0] == "randi" else round(float(g), 4)


rows = list(csv.DictReader(open(HERE / "datav2_supplement.csv")))
compare, missing = [], []
failed = False
print(f"{'file':34s} {'stream':>11s}  {'recipe':28s} reproduced")
for name in sorted(RECIPES, key=lambda n: RECIPES[n][0]):
    start, recipe = RECIPES[name]
    gen = generate(name)
    ok_count = 0
    for i, r in enumerate(rows):
        text = r[name]
        pub, g = float(text), float(gen[i])
        rec = {"file": name, "row": i + 1, "stream_position": start + i, "published": text,
               "generated": repr(g), "diff": "0" if pub == g else f"{pub - g:.2e}"}
        if pub == printed(name, g):
            ok_count += 1
            compare.append(rec)
        else:
            rec["generated_as_printed"] = (f"{printed(name, g):.4f}" if recipe[0] == "uniform"
                                           else str(int(g)))
            missing.append(rec)
    n_bad = N - ok_count
    if n_bad != EXPECTED_NOT_REPRODUCED[name]:
        failed = True
    form = (f"{recipe[1]:g} + {recipe[2]:g} * u" if recipe[0] == "uniform"
            else f"{recipe[1] - 1} + ceil({recipe[2] - recipe[1] + 1} * u)")
    print(f"{name:34s} {start:5d}-{start + N - 1:<5d}  {form:28s} {ok_count:3d} of {N}")

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["file", "row", "stream_position", "published", "generated", "diff"])
    w.writeheader()
    w.writerows(compare)
with open(HERE / "not_reproduced.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["file", "row", "stream_position", "published", "generated_as_printed",
                           "generated", "diff"])
    w.writeheader()
    w.writerows(missing)

n_all = N * len(RECIPES)
print(f"\n{len(missing)} of {n_all} published values differ from the generated value "
      f"(listed in not_reproduced.csv; expected {sum(EXPECTED_NOT_REPRODUCED.values())}).")
print(f"{len(compare)} of {n_all - sum(EXPECTED_NOT_REPRODUCED.values())} claimed values reproduced "
      f"({n_all} values in 18 files examined).")
sys.exit(1 if failed or len(compare) != n_all - sum(EXPECTED_NOT_REPRODUCED.values()) else 0)
