"""Print the README's tables (markdown/HTML) from compare.csv, not_reproduced.csv and figure_comparison.csv.

Run:  python replay.py && python make_overlays.py && python readme_tables.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
cells = {}
for name, fn in (("ok", "compare.csv"), ("bad", "not_reproduced.csv")):
    for r in csv.DictReader(open(HERE / fn)):
        cells[(r["file"], int(r["row"]))] = (name, r)


def show(file, row):
    kind, r = cells[(file, row)]
    g = float(r["generated"])
    gp = str(int(g)) if file.startswith("Retrans") else f"{round(g, 4):g}"
    star = "" if kind == "ok" else "*"
    return f"<td>{r['published']}{star}</td><td>{gp}</td>"


order = sorted({f for f, _ in cells}, key=lambda f: int(cells[(f, 1)][1]["stream_position"]))
print("<table>")
print('<tr><th rowspan="2">file (.txt)</th><th rowspan="2">stream positions</th>'
      + "".join(f'<th colspan="2">row {i}</th>' for i in (1, 2, 3, 207)) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * 4 + "</tr>")
for f in order:
    s = int(cells[(f, 1)][1]["stream_position"])
    print(f"<tr><td>{f}</td><td>{s}-{s + 206}</td>" + "".join(show(f, i) for i in (1, 2, 3, 207)) + "</tr>")
print("</table>\n")

print("| file (.txt) | row | published | generated, as printed | difference |")
print("|---|---|---|---|---|")
bad = [r for k, r in cells.values() if k == "bad"]
for r in bad[:12]:
    d = float(r["published"]) - float(r["generated_as_printed"])
    print(f"| {r['file']} | {r['row']} | {r['published']} | {r['generated_as_printed']} | {d:+.4g} |")
print()

def short(r):
    """The README's condensed wording of figure_comparison.csv (formatting only)."""
    what = r["plotted"].split(" (")[0].replace("box: quartiles, median, whisker ends", "box statistics")
    what = what.replace("histogram, probability density", "histogram")
    note = r["note"].replace("rows 171-207 are not plotted", "").lstrip("; ")
    note = note.replace(" bars hidden under an x-axis tick mark, not measured", " bars under a tick mark")
    note = note.replace("1 bars under", "1 bar under")
    note = note.replace("5 of 5 statistics agree; upper whisker = ", "5 of 5 agree; upper whisker ")
    note = note.replace("10 of 10 bins agree; bins of width 0.05 J from 0; ", "10 of 10 bins; ")
    note = note.replace("10 of 10 bins agree; bins of width 0.03 J from 0; ", "10 of 10 bins (width 0.03 J); ")
    return what, note


print("| Fig. | panel (file) | what is compared | measured | reproduced cells agreeing | other cells agreeing | tolerance | note |")
print("|---|---|---|---|---|---|---|---|")
for r in csv.DictReader(open(HERE / "figure_comparison.csv")):
    what, note = short(r)
    print(f"| {r['figure']} | {r['panel']} | {what} | {r['marks_measured']} | "
          f"{r['reproduced_cells_agreeing'] or '-'} | {r['other_cells_agreeing'] or '-'} | {r['tolerance']} | {note} |")
