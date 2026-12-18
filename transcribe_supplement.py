"""Transcribe the 18 text files of the supplement (sensors-25-01931-s001.zip, folder Datav2/) into one CSV.

The zip is the article's only supplementary file:
https://pmc-oa-opendata.s3.amazonaws.com/PMC11946738.1/sensors-25-01931-s001.zip
(also https://www.mdpi.com/article/10.3390/s25061931/s1). Unzip it into sources/s001/ and run
    python transcribe_supplement.py
Each file is one column of 207 numbers, one per line. The CSV keeps the printed text exactly.
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources" / "s001" / "Datav2"
FILES = [f"{kind}-{net}-{mode}" for kind in ("Energy", "Retransmissions", "Resilience")
         for net in ("BLE", "Lora", "BLE-Lora") for mode in ("simple", "mit")]

cols = {}
for name in FILES:
    lines = (SRC / f"{name}.txt").read_text().split()
    assert len(lines) == 207, (name, len(lines))
    cols[name] = lines

with open(HERE / "datav2_supplement.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row"] + FILES)
    for i in range(207):
        w.writerow([i + 1] + [cols[n][i] for n in FILES])
print(f"wrote datav2_supplement.csv: 207 rows x {len(FILES)} files")
