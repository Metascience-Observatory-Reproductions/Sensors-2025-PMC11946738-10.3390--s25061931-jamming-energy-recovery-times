"""Draw the supplementary files' values on the published figures (raster images) and count agreement.

Reads the figure images sources/sensors-25-01931-g0NN.jpg (from the PMC Open Access bucket,
https://pmc-oa-opendata.s3.amazonaws.com/PMC11946738.1/sensors-25-01931-g0NN.jpg), the transcription
datav2_supplement.csv and compare.csv (written by replay.py). Writes overlays/figure_<N>_overlay.png
and figure_comparison.csv.

Axis calibration comes only from the figures' own labelled ticks: for each axis, the pixel positions
of two labelled ticks (measured on the image, listed below). Nothing is fitted to the data.

Measured values: for every bar (Figs. 2, 4, 5, 7, 8, 10) the top of the bar is read off the image
in the bar's centre column (the highest coloured pixel); for Fig. 11 the box edges (blue), median
(red) and whisker caps (dark) in the box's centre column; for Fig. 12 the top of each histogram bar.
A file value agrees when it is within TOL_PX pixels of the measured position.

Run:  python replay.py && python make_overlays.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
from matplotlib.lines import Line2D   # noqa: E402
from PIL import Image             # noqa: E402

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
OUT = HERE / "overlays"
TOL_PX = 1.5          # agreement tolerance, in image pixels
CHECK_TICKS = False  # True: draw a short mark at every labelled tick value (calibration check)
RED, BLUE = "#e8000b", "#0040ff"

rows = list(csv.DictReader(open(HERE / "datav2_supplement.csv")))
DATA = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "row"}
REPRO = {}
for r in csv.DictReader(open(HERE / "compare.csv")):
    REPRO.setdefault(r["file"], set()).add(int(r["row"]))
GEN_OTHER = {}   # generated value of each cell that does not reproduce
for r in csv.DictReader(open(HERE / "not_reproduced.csv")):
    GEN_OTHER[(r["file"], int(r["row"]))] = float(r["generated_as_printed"])


def lin(v1, p1, v2, p2):
    """Axis value -> pixel, from two labelled ticks (value, pixel)."""
    return lambda v: p1 + (np.asarray(v, float) - v1) * (p2 - p1) / (v2 - v1)


def inv(v1, p1, v2, p2):
    return lambda p: v1 + (np.asarray(p, float) - p1) * (v2 - v1) / (p2 - p1)


# --- bar figures: two panels each (top: without mitigation, bottom: with mitigation) ---------------
# x ticks: (value, pixel column) of two labelled "Device per hour" ticks; y ticks: (value, pixel row)
# of two labelled ticks of each panel; rows top/bottom of each panel's axes box; right axis column.
BAR_FIGS = {
    "2": dict(img="g002", what="Energy (J), BLE",
              x=((0, 36), (160, 681)), right=725.5,
              panels=[("Energy-BLE-simple", (0, 122), (1, 9), 9, 122),          # ticks 0 and 1
                      ("Energy-BLE-mit", (0.2, 258), (0.8, 190), 167, 280)]),  # ticks 0.2 and 0.8
    "4": dict(img="g004", what="Resilience (s), BLE",
              x=((0, 36), (160, 692)), right=737,
              panels=[("Resilience-BLE-simple", (5, 85), (15, 10), 10, 122),    # ticks 5 and 15
                      ("Resilience-BLE-mit", (10, 204), (15, 167), 167, 279)]),  # ticks 10 and 15
    "5": dict(img="g005", what="Energy (J), LoRa",
              x=((0, 40), (160, 694)), right=739,
              panels=[("Energy-Lora-simple", (0, 127), (1, 11), 11, 127),       # ticks 0 and 1
                      ("Energy-Lora-mit", (0, 290), (1, 173), 173, 290)]),      # ticks 0 and 1
    "7": dict(img="g007", what="Resilience (s), LoRa",
              x=((20, 128), (160, 688)), right=732,
              panels=[("Resilience-Lora-simple", (5, 90), (15, 16), 9, 127),    # ticks 5 and 15
                      ("Resilience-Lora-mit", (5, 255), (15, 181), 174, 292)]),  # ticks 5 and 15
    "8": dict(img="g008", what="Energy (J), BLE-LoRa",
              x=((20, 129), (160, 690)), right=734,
              panels=[("Energy-BLE-Lora-simple", (0, 125), (1, 9), 9, 125),     # ticks 0 and 1
                      ("Energy-BLE-Lora-mit", (0, 287), (1, 171), 171, 287)]),  # ticks 0 and 1
    "10": dict(img="g010", what="Resilience (s), BLE-LoRa",
               x=((20, 131), (160, 691)), right=735,
               panels=[("Resilience-BLE-Lora-simple", (5, 94), (15, 17), 9, 132),   # ticks 5 and 15
                       ("Resilience-BLE-Lora-mit", (5, 266), (15, 189), 181, 304)]),  # ticks 5 and 15
}
BAR_TICKS_X = range(0, 161, 20)
BAR_TICKS_Y = {"Energy": [0, 0.2, 0.4, 0.6, 0.8, 1], "Resilience": [0, 5, 10, 15]}

# Fig. 11: box plots of the three "with mitigation" energy files; x ticks are the box positions 1, 2, 3
FIG11 = dict(img="g011", x=((1, 183.5), (3, 629.5)), y=((0, 409), (0.5, 21)),   # ticks 0 and 0.5
             boxes=["Energy-BLE-mit", "Energy-Lora-mit", "Energy-BLE-Lora-mit"])
# Fig. 12: histograms (probability density) of the same three files; x ticks 0 and 0.5 (J)
FIG12 = dict(img="g012", x=((0, 56), (0.5, 683)),
             panels=[("Energy-BLE-mit", 0.05, (0, 128), (6, 16)),        # bin width as drawn; y ticks 0, 6
                     ("Energy-Lora-mit", 0.05, (0, 299), (6, 188)),
                     ("Energy-BLE-Lora-mit", 0.03, (0, 471), (6, 359))])


def load(img):
    return np.asarray(Image.open(SRC / f"sensors-25-01931-{img}.jpg").convert("RGB")).astype(int)


def coloured(rgb):
    return (rgb.max(2) - rgb.min(2)) > 45


def two_panels(rgb, title):
    h, w = rgb.shape[:2]
    fig, axs = plt.subplots(2, 1, figsize=(w / 55, 2 * h / 55 + 0.9), dpi=100)
    for ax in axs:
        ax.imshow(rgb.astype(np.uint8), interpolation="lanczos")
        ax.set_xlim(-0.5, w - 0.5)
        ax.set_ylim(h - 0.5, -0.5)
        ax.axis("off")
    axs[0].set_title("as published", fontsize=11)
    fig.suptitle(title, fontsize=12)
    return fig, axs


comparison = []


def record(fig_no, panel, what, n_marks, n_file, agree_r, n_r, agree_o, n_o, tol, note):
    comparison.append({"figure": fig_no, "panel": panel, "plotted": what, "marks_measured": n_marks,
                       "file_values": n_file,
                       "reproduced_cells_agreeing": f"{agree_r} of {n_r}" if n_r != "" else "",
                       "other_cells_agreeing": f"{agree_o} of {n_o}" if n_o != "" else "",
                       "tolerance": tol, "note": note})


def bar_figure(no, spec):
    rgb = load(spec["img"])
    col = coloured(rgb)
    (xv1, xp1), (xv2, xp2) = spec["x"]
    xpix = lin(xv1, xp1, xv2, xp2)
    sx = (xp2 - xp1) / (xv2 - xv1)
    titles, tot_agree, tot_bars = [], 0, 0
    fig, axs = two_panels(rgb, "")
    ax = axs[1]
    worst = 0.0
    for name, t1, t2, top, bottom in spec["panels"]:
        ypix, yval = lin(*t1, *t2), inv(*t1, *t2)
        vals = DATA[name]
        units_per_px = abs(yval(1) - yval(0))
        tol = TOL_PX * units_per_px
        n_vis = 0
        agree = {True: 0, False: 0}
        count = {True: 0, False: 0}
        above = hidden = 0
        for i, v in enumerate(vals, start=1):
            xc = float(xpix(i))
            if xc + 0.4 * sx > spec["right"]:        # bar outside the axes (the x axis stops at ~171)
                continue
            n_vis += 1
            rep = i in REPRO[name]
            c = int(round(xc))
            colrows = np.where(col[top + 1:bottom, c])[0]
            meas = float(yval(top + 1 + colrows[0] - 0.5)) if len(colrows) else float(yval(bottom))
            ymax = float(yval(top))
            if i % 20 == 0 and abs(float(ypix(v)) - float(ypix(0))) < 5:
                hidden += 1                            # bar shorter than the x-axis tick mark drawn over it
                ok = None
            elif v > ymax:                             # drawn bar is cut at the top of the axes
                above += 1
                ok = meas >= ymax - tol
            else:
                ok = abs(meas - v) <= tol
                worst = max(worst, abs(meas - v)) if ok else worst
            if ok is not None:
                count[rep] += 1
                agree[rep] += ok
            yv = min(v, ymax)
            ax.plot([xc - 0.45 * sx, xc + 0.45 * sx], [ypix(yv)] * 2, color=RED if rep else BLUE,
                    lw=1.3 if rep else 2.2, solid_capstyle="butt")
            if not rep:
                ax.plot([xc], [ypix(min(GEN_OTHER[(name, i)], ymax))], marker="x", color="black", ms=4, mew=1)
        if CHECK_TICKS:
            kind = name.split("-")[0]
            for tv in BAR_TICKS_Y[kind]:
                ax.plot([spec["right"] - 6, spec["right"] + 4], [ypix(tv)] * 2, color="magenta", lw=1)
            for tv in BAR_TICKS_X:
                ax.plot([xpix(tv)] * 2, [bottom - 6, bottom + 4], color="magenta", lw=1)
        n_meas = n_vis - hidden
        tot_agree += agree[True] + agree[False]
        tot_bars += n_meas
        record(no, name, f"bars 1-{n_vis} ({spec['what']})", n_meas, len(vals), agree[True], count[True],
               agree[False], count[False], f"±{tol:.3g}",
               f"rows {n_vis + 1}-207 are not plotted" + (f"; {above} bars cut at the axis top" if above else "")
               + (f"; {hidden} bars hidden under an x-axis tick mark, not measured" if hidden else ""))
        titles.append(f"{name}: {agree[True] + agree[False]} of {n_meas} bars")
    ax.set_title(f"with the supplementary file values drawn on top: {'; '.join(titles)}", fontsize=9.5)
    handles = [Line2D([], [], color=RED, lw=1.5, label="file value reproduced by MATLAB rand (rng default)"),
               Line2D([], [], color=BLUE, lw=2.5, label="file value not reproduced"),
               Line2D([], [], color="black", marker="x", ls="", ms=5,
                      label="generated value at that row (not reproduced cells)")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.16), ncol=3, fontsize=8.5,
              frameon=False)
    fig.suptitle(f"Fig. {no}: {tot_agree} of {tot_bars} plotted bars equal a supplementary-file value "
                 f"(±{TOL_PX:g} px)", fontsize=12)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(OUT / f"figure_{no}_overlay.png")
    plt.close(fig)


def matlab_quantile(x, p):
    """MATLAB prctile/quantile: sorted values at positions (i - 0.5)/n, linear in between."""
    s = np.sort(x)
    n = len(s)
    pos = n * p + 0.5
    if pos < 1:
        return s[0]
    if pos >= n:
        return s[-1]
    lo = int(np.floor(pos))
    return s[lo - 1] + (pos - lo) * (s[lo] - s[lo - 1])


def figure_11():
    rgb = load(FIG11["img"])
    (xv1, xp1), (xv2, xp2) = FIG11["x"]
    (yv1, yp1), (yv2, yp2) = FIG11["y"]
    xpix, ypix, yval = lin(xv1, xp1, xv2, xp2), lin(yv1, yp1, yv2, yp2), inv(yv1, yp1, yv2, yp2)
    tol = TOL_PX * abs(yval(1) - yval(0))
    fig, axs = two_panels(rgb, "")
    ax = axs[1]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    isblue = (b > 150) & (r < 120) & (g < 120)
    isred = (r > 150) & (g < 110) & (b < 110)
    isdark = rgb.max(2) < 110
    total_ok, total = 0, 0
    for k, name in enumerate(FIG11["boxes"], start=1):
        v = DATA[name]
        q1, med, q3 = (matlab_quantile(v, p) for p in (0.25, 0.5, 0.75))
        iqr = q3 - q1
        lo_w = v[v >= q1 - 1.5 * iqr].min()
        hi_w = v[v <= q3 + 1.5 * iqr].max()
        c = int(round(float(xpix(k)))) - 20            # a column inside the box, off the whisker line
        brows = np.where(isblue[:, c])[0]
        rrows = np.where(isred[:, c])[0]
        cc = int(round(float(xpix(k))))
        drows = np.where(isdark[16:419, cc])[0] + 16   # rows between the tick marks at the top and bottom axes
        meas = {"q3": yval(brows.min()), "q1": yval(brows.max()), "median": yval(rrows.mean()),
                "upper whisker": yval(drows.min()), "lower whisker": yval(drows.max())}
        calc = {"q3": q3, "q1": q1, "median": med, "upper whisker": hi_w, "lower whisker": lo_w}
        oks = {s: abs(float(meas[s]) - calc[s]) <= tol for s in calc}
        total_ok += sum(oks.values())
        total += len(oks)
        x0 = float(xpix(k))
        for s, val in calc.items():
            if "whisker" in s:
                row = int(np.where(v == val)[0][0]) + 1
                colr = RED if row in REPRO[name] else BLUE
                ax.plot([x0 - 30, x0 + 30], [ypix(val)] * 2, color=colr, lw=2)
            else:
                ax.plot([x0 - 75, x0 + 75], [ypix(val)] * 2, color="#ff8c00", lw=1.6, ls=(0, (4, 2)))
        hi_row = int(np.where(v == hi_w)[0][0]) + 1
        record("11", name, "box: quartiles, median, whisker ends (energy, J)", 5, len(v),
               "", "", "", "", f"±{tol:.3g}",
               f"{sum(oks.values())} of 5 statistics agree; upper whisker = row {hi_row} "
               f"({v[hi_row - 1]:g}), {'reproduced' if hi_row in REPRO[name] else 'not reproduced'}")
    if CHECK_TICKS:
        for tv in np.arange(0, 0.51, 0.1):
            ax.plot([60, 85], [ypix(tv)] * 2, color="magenta", lw=1)
        for tv in (1, 2, 3):
            ax.plot([xpix(tv)] * 2, [yp1 - 8, yp1 + 8], color="magenta", lw=1)
    handles = [Line2D([], [], color="#ff8c00", lw=1.6, ls=(0, (4, 2)),
                      label="quartiles and median recomputed from the file (MATLAB method)"),
               Line2D([], [], color=RED, lw=2, label="whisker end: a reproduced file value"),
               Line2D([], [], color=BLUE, lw=2, label="whisker end: a file value not reproduced")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8.5,
              frameon=False)
    ax.set_title("with the box statistics of Energy-{BLE,Lora,BLE-Lora}-mit.txt drawn on top", fontsize=10)
    fig.suptitle(f"Fig. 11: {total_ok} of {total} box-plot statistics equal those of the 'mit' energy files "
                 f"(±{tol:.4f} J)", fontsize=12)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(OUT / "figure_11_overlay.png")
    plt.close(fig)


def figure_12():
    rgb = load(FIG12["img"])
    col = coloured(rgb)
    (xv1, xp1), (xv2, xp2) = FIG12["x"]
    xpix = lin(xv1, xp1, xv2, xp2)
    fig, axs = two_panels(rgb, "")
    ax = axs[1]
    tot_ok, tot = 0, 0
    for name, width, t1, t2 in FIG12["panels"]:
        ypix, yval = lin(*t1, *t2), inv(*t1, *t2)
        tol = TOL_PX * abs(yval(1) - yval(0))
        v = DATA[name]
        edges = np.round(np.arange(0, 0.5 + width / 2, width), 10)
        edges = edges[edges <= 0.5 + 1e-9] if width == 0.05 else edges[edges <= 0.3 + 1e-9]
        counts, _ = np.histogram(v, edges)
        dens = counts / (len(v) * width)
        top, bottom = int(round(t2[1])), int(round(t1[1]))
        ok_n = 0
        for j in range(len(dens)):
            xc = int(round(float(xpix((edges[j] + edges[j + 1]) / 2))))
            # bar fill (coloured) or its dark top edge, above the bottom axis line
            rr = np.where(col[top + 1:bottom, xc] | (rgb[top + 1:bottom, xc].max(1) < 120))[0]
            meas = float(yval(top + 1 + rr[0])) if len(rr) else 0.0
            ok = abs(meas - dens[j]) <= tol
            ok_n += ok
            ax.plot([xpix(edges[j]), xpix(edges[j + 1])], [ypix(dens[j])] * 2, color="black", lw=1.6)
        ax.step(xpix(edges), ypix(np.r_[dens, dens[-1]]), where="post", color="black", lw=0.8)
        above = (v > 0.3).sum()
        above_rep = sum(1 for i in np.where(v > 0.3)[0] if i + 1 in REPRO[name])
        note = f"{ok_n} of {len(dens)} bins agree; bins of width {width:g} J from 0"
        if width == 0.05:
            note += (f"; {above} values above 0.3 J ({above_rep} reproduced)")
        else:
            note += (f"; {(v > 0.21).sum()} values above 0.21 J "
                     f"({sum(1 for i in np.where(v > 0.21)[0] if i + 1 in REPRO[name])} reproduced)")
        record("12", name, "histogram, probability density", len(dens), len(v), "", "", "", "",
               f"±{tol:.3g}", note)
        tot_ok += ok_n
        tot += len(dens)
        if CHECK_TICKS:
            for tv in (0, 2, 4, 6):
                ax.plot([xp2 - 8, xp2 + 6], [ypix(tv)] * 2, color="magenta", lw=1)
    if CHECK_TICKS:
        for tv in np.arange(0, 0.51, 0.05):
            ax.plot([xpix(tv)] * 2, [FIG12["panels"][2][2][1] - 6, FIG12["panels"][2][2][1] + 6],
                    color="magenta", lw=1)
    handles = [Line2D([], [], color="black", lw=1.6,
                      label="histogram recomputed from the 'mit' energy file (density, bins as drawn)")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.09), fontsize=8.5, frameon=False)
    ax.set_title("with the histograms of Energy-{BLE,Lora,BLE-Lora}-mit.txt drawn on top", fontsize=10)
    fig.suptitle(f"Fig. 12: {tot_ok} of {tot} histogram bars equal the 'mit' energy files' histograms "
                 f"(±{TOL_PX:g} px)", fontsize=12)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(OUT / "figure_12_overlay.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for no, spec in BAR_FIGS.items():
        bar_figure(no, spec)
    figure_11()
    figure_12()
    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(comparison[0]))
        w.writeheader()
        w.writerows(comparison)
    for c in comparison:
        print(f"Fig. {c['figure']:>2s} {c['panel']:24s} {c['plotted']:46s} "
              f"reproduced {c['reproduced_cells_agreeing']:>11s}  other {c['other_cells_agreeing']:>9s}  "
              f"{c['tolerance']:>8s}  {c['note']}")
