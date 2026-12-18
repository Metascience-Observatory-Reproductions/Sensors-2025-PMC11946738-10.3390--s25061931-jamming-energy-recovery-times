"""Consistency checks on the supplementary files of Del-Valle-Soto et al., Sensors 2025, 25(6), 1931.

None of these needs a random-number generator except where stated (observation 3 reads
not_reproduced.csv, written by replay.py; observation 6 reads figure_comparison.csv, written by
make_overlays.py). Needs numpy and scipy.

Run:  python replay.py && python checks.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "datav2_supplement.csv")))
D = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "row"}
NETS = [("BLE", "BLE"), ("LoRa", "Lora"), ("BLE-LoRa hybrid", "BLE-Lora")]

RANGE = {"Energy-BLE-simple": (0, 1), "Energy-BLE-mit": (0, 0.3), "Energy-Lora-simple": (0, 1.1),
         "Energy-Lora-mit": (0, 0.3), "Energy-BLE-Lora-simple": (0, 0.5), "Energy-BLE-Lora-mit": (0, 0.2),
         "Resilience-BLE-simple": (3.5, 12), "Resilience-BLE-mit": (5, 10), "Resilience-Lora-simple": (4, 16),
         "Resilience-Lora-mit": (5, 12), "Resilience-BLE-Lora-simple": (4, 9), "Resilience-BLE-Lora-mit": (4, 8)}
REP = {}
for r in csv.DictReader(open(HERE / "compare.csv")):
    REP.setdefault(r["file"], set()).add(int(r["row"]))
print("1. Shape of the data. Every file has 207 values. min, max, mean and SD are of all 207 published values;")
print("   the chi-square test asks whether the reproduced cells are spread evenly over 10 equal bins of the")
print("   recipe's range (a high p fits a flat, uniform spread). Retransmission values are integers.")
print(f"   {'file':34s} {'min':>8s} {'max':>8s} {'mean':>8s} {'SD':>7s}  recipe range   chi-square p")
for name, v in D.items():
    if name.startswith("Retrans"):
        continue
    lo, hi = RANGE[name]
    rep = np.array([v[i - 1] for i in sorted(REP[name])])
    counts, _ = np.histogram(rep, np.linspace(lo, hi, 11))
    p = stats.chisquare(counts).pvalue
    print(f"   {name:34s} {v.min():8.4f} {v.max():8.4f} {v.mean():8.4f} {v.std(ddof=1):7.4f}  "
          f"{lo:>4g} to {hi:<5g}  {p:.2f}")
for name, v in D.items():
    if name.startswith("Retrans"):
        vals, cnt = np.unique(v.astype(int), return_counts=True)
        print(f"   {name:34s} counts per integer: " + ", ".join(f"{a}:{b}" for a, b in zip(vals, cnt)))

print("\n2. Stream positions (from replay.py). The 18 files sit at 0-based positions that are multiples of")
print("   207 (one file length), plus 18 for every file after position 621:")
starts = {"Energy-BLE-simple": 0, "Energy-BLE-Lora-mit": 0, "Retransmissions-BLE-Lora-mit": 207,
          "Resilience-BLE-Lora-mit": 414, "Retransmissions-BLE-simple": 639, "Resilience-BLE-simple": 846,
          "Energy-Lora-simple": 1881, "Retransmissions-Lora-simple": 2088, "Resilience-Lora-simple": 2295,
          "Energy-BLE-Lora-simple": 3123, "Retransmissions-BLE-Lora-simple": 3330,
          "Resilience-BLE-Lora-simple": 3537, "Energy-BLE-mit": 3744, "Retransmissions-BLE-mit": 3951,
          "Resilience-BLE-mit": 4158, "Energy-Lora-mit": 4365, "Retransmissions-Lora-mit": 4572,
          "Resilience-Lora-mit": 4779}
for name, s in starts.items():
    k, extra = divmod(s - (18 if s > 621 else 0), 207)
    print(f"   {name:34s} starts at {s:5d} = 207 x {k:2d}{' + 18' if s > 621 else '     '}  (remainder {extra})")
used = np.zeros(4986, int)
for s in starts.values():
    used[s:s + 207] += 1
gaps, i = [], 0
while i < len(used):
    if used[i] == 0:
        j = i
        while j < len(used) and used[j] == 0:
            j += 1
        gaps.append((i, j - 1))
        i = j
    else:
        i += 1
print(f"   Draws used by two files: {int((used == 2).sum())} (positions 0-206: Energy-BLE-simple = u and "
      f"Energy-BLE-Lora-mit = 0.2 u).")
print("   Draws not used by any file: " + ", ".join(f"{a}-{b} ({b - a + 1})" for a, b in gaps))
print("   Per network the order is energy, retransmissions, resilience on consecutive blocks.")

print("\n3. Cells that do not reproduce (not_reproduced.csv, written by replay.py).")
nr = list(csv.DictReader(open(HERE / "not_reproduced.csv")))


def kind(pub, gen):
    """How the printed published value differs from the generated value as printed."""
    if pub.count(".") == 0 and gen.count(".") == 0:
        return "integer"
    p, g = f"{float(pub):.4f}", gen
    if len(p) == len(g) and sum(a != b for a, b in zip(p, g)) == 1:
        return "one digit changed"
    ip, dp = p.split(".")
    ig, dg = g.split(".")
    if ip == ig:
        for k in (1, 2):
            for pos in range(0, 4):
                for ins in range(10 ** k):
                    if (dg[:pos] + f"{ins:0{k}d}" + dg[pos:])[:4] == dp:
                        return "digit(s) inserted"
    if len(p) == len(g) and sum(a != b for a, b in zip(p, g)) == 2:
        return "two digits changed"
    return "other"


by_kind, by_type, mod9, sign = {}, {}, [], {}
for r in nr:
    k = kind(r["published"], r["generated_as_printed"])
    by_kind[k] = by_kind.get(k, 0) + 1
    t = r["file"].split("-")[0]
    by_type[t] = by_type.get(t, 0) + 1
    mod9.append(int(r["row"]) % 9 == 0)
    d = float(r["published"]) - float(r["generated_as_printed"])
    key = ("mit" if r["file"].endswith("mit") else "simple", t)
    sign.setdefault(key, [0, 0])[0 if d > 0 else 1] += 1
print(f"   {len(nr)} cells: " + ", ".join(f"{k} {v}" for k, v in by_type.items()))
print("   Difference between the printed published value and the printed generated value: "
      + ", ".join(f"{k} {v}" for k, v in sorted(by_kind.items(), key=lambda x: -x[1])))
diffs = [round(float(r["published"]) - float(r["generated_as_printed"]), 4) for r in nr
         if not r["file"].startswith("Retrans")]
whole = sum(1 for d in diffs if abs(d * 10 - round(d * 10)) < 1e-6 or abs(d - round(d)) < 1e-6)
print(f"   Of the {len(diffs)} non-integer cells, {whole} differ by a whole multiple of 0.1 (or of 1).")
ener = [r for r in nr if r["file"].startswith("Energy")]
e9 = sum(1 for r in ener if int(r["row"]) % 9 == 0)
print(f"   Energy files: {e9} of {len(ener)} cells are in rows 9, 18, 27, ... (every 9th row; 23 of 207 rows,"
      f" 11%, are such rows).")
for key in sorted(sign):
    print(f"   {key[1]:15s} {key[0]:6s}: published above generated {sign[key][0]:2d}, below {sign[key][1]:2d}")
el = [r for r in nr if r["file"] == "Energy-Lora-simple"]
over1 = sum(1 for r in el if float(r["generated_as_printed"]) > 1)
print(f"   Energy-Lora-simple: {int((D['Energy-Lora-simple'] > 1).sum())} published values"
      f" are above 1 J; {over1} of its {len(el)} non-reproduced cells have a generated value above 1 J and a"
      " published value below it.")
out = []
rng = {"Retransmissions-BLE-mit": (2, 9), "Retransmissions-Lora-simple": (3, 10),
       "Retransmissions-Lora-mit": (3, 8), "Retransmissions-BLE-Lora-simple": (2, 7)}
for r in nr:
    if r["file"] in rng:
        lo, hi = rng[r["file"]]
        if not lo <= float(r["published"]) <= hi:
            out.append(f"{r['file']} row {r['row']} = {r['published']} (generator range {lo}-{hi})")
print(f"   Retransmission cells outside the generator's integer range: {len(out)}: " + "; ".join(out))

print("\n4. The paper's statistical tests (Section 3.5), recomputed from the files: Anderson-Darling at 5%")
print("   (1 = not normal), Levene's test (absolute deviations from the mean, MATLAB 'LeveneAbsolute'),")
print("   Wilcoxon rank-sum (normal approximation with continuity correction, as MATLAB ranksum).")
paper = {("Energy", "BLE"): ("1, 1", "0.00000", "0.00000"), ("Energy", "LoRa"): ("1, 1", "0.00000", "0.00000"),
         ("Energy", "BLE-LoRa hybrid"): ("1, 1", "0.00000", "0.00000"),
         ("Retransmissions", "BLE"): ("1, 1", "0.54121", "0.00000"),
         ("Retransmissions", "LoRa"): ("0, 1", "0.19191", "0.00205"),
         ("Retransmissions", "BLE-LoRa hybrid"): ("1, 1", "0.00000", "0.00040")}


def ad(x):
    r = stats.anderson(x, "norm")
    return int(r.statistic > r.critical_values[2])


print(f"   {'data':16s} {'network':16s} {'AD before, after':>17s} {'Levene p':>9s} {'rank-sum p':>11s}   "
      f"paper: AD / Levene / test")
for kind_ in ("Energy", "Retransmissions", "Resilience"):
    for label, tag in NETS:
        a, b = D[f"{kind_}-{tag}-simple"], D[f"{kind_}-{tag}-mit"]
        lev = stats.levene(a, b, center="mean").pvalue
        rs = stats.mannwhitneyu(a, b, method="asymptotic", use_continuity=True).pvalue
        pp = paper.get((kind_, label))
        ptxt = " / ".join(pp) if pp else "(not reported)"
        print(f"   {kind_:16s} {label:16s} {ad(a):>8d}, {ad(b):<7d} {lev:9.5f} {rs:11.5f}   {ptxt}")
print("   The paper reports 'a result of 0 indicates normality'; for LoRa retransmissions it says the data")
print("   'were normally distributed before mitigation'.")
for label, tag in NETS:
    a, b = D[f"Retransmissions-{tag}-simple"], D[f"Retransmissions-{tag}-mit"]
    print(f"   Retransmissions {label:16s} mean before {a.mean():.3f}, after {b.mean():.3f}")
for label, tag in NETS:
    a, b = D[f"Energy-{tag}-simple"], D[f"Energy-{tag}-mit"]
    print(f"   Energy (J)      {label:16s} mean before {a.mean():.4f}, after {b.mean():.4f}")

print("\n5. Fig. 2, 4, 5, 7, 8 and 10 have 'Device per hour' x axes that end at about 171, so bars 1-170 of")
print("   207 are shown. The paper says energy was 'collected every hour over 24 h'; 207 = 9 x 23.")

print("\n6. Figure comparison (figure_comparison.csv, written by make_overlays.py from the published images):")
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv")))
tot_ok = tot = 0
for r in fc:
    if r["reproduced_cells_agreeing"]:
        a1, n1 = (int(x) for x in r["reproduced_cells_agreeing"].split(" of "))
        a2, n2 = (int(x) for x in r["other_cells_agreeing"].split(" of "))
        tot_ok += a1 + a2
        tot += n1 + n2
        print(f"   Fig. {r['figure']:>2s} {r['panel']:28s} bars agreeing: reproduced cells {a1} of {n1}, "
              f"other cells {a2} of {n2} ({r['tolerance']}); {r['note']}")
    else:
        print(f"   Fig. {r['figure']:>2s} {r['panel']:28s} {r['plotted']}: {r['note']} ({r['tolerance']})")
print(f"   Bar figures: {tot_ok} of {tot} measured bars equal the file value.")
