"""Compare the Fig. 3d source data (fig3d.csv) with the published Fig. 3d.

Fig. 3 is one raster image on page 5 of the article PDF (sources/10.1038--s41467-024-55670-4.pdf).
This script reads that image, calibrates panel d's axes on its own tick marks (constants
below), measures the plotted marks (the six Vout pulses, the 0 V Vout baseline and the
EPSC spike-top markers), and pairs them with the file's values.

Writes:
  figure_points.csv      every measured mark, in image pixels and axis units
  figure_comparison.csv  one row per element of the panel, with the agreement counts
  overlays/figure_3d_replot.png   the file's values replotted on the panel's axes with the
                                  measured published positions (no published pixels: the
                                  article is CC BY-NC-ND)
  sources/overlays_local/figure_3d_overlay.png   the published panel with the file's values
                                  drawn on top (kept locally, not committed)

Needs numpy, pymupdf, matplotlib. Run after replay.py (reads compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-024-55670-4.pdf"
PAGE = 4                     # 0-based: page 5 of the article PDF
THRESHOLD_NA = 427           # "An activation threshold current of 427 nA" (Results)

# --- axis calibration, in pixels of the embedded Fig. 3 image (1697 x 2037) -------------------
# x (time, s), broken axis. Tick marks below the Vout panel's bottom axis (rows 1408-1411):
X_TICKS_LEFT = {6.0: 1337, 7.0: 1410}     # labelled ticks "6" and "7", left segment
X_TICKS_RIGHT = {11.0: 1563, 12.0: 1636}  # labelled ticks "11" and "12", right segment
X_BREAK = 1484                            # the "//" break mark on the bottom axis
X_AXIS_LEFT, X_AXIS_RIGHT = 1336, 1637    # left and right frame lines
# y, Vout panel. Tick marks left of the frame (column 1335):
Y_VOUT = {0.0: 1404.5, 5.0: 1288}         # "0.0" (centre of the 6-px axis line, rows 1402-1407) and "5.0"
# y, EPSC panel. Tick marks left of the frame (column 1335):
Y_EPSC = {200.0: 1149, 600.0: 979}        # labelled ticks "200" and "600"
VOUT_ROWS = (1255, 1401)                  # inside of the Vout panel frame
EPSC_ROWS = (930, 1230)                   # inside of the EPSC panel frame
MARKER_R = 3                              # radius of the EPSC circle markers, pixels

TOL_T = 0.03      # s, about 2 px
TOL_V = 0.15      # V, about 3.5 px
TOL_NA = 8.0      # nA, about 3.4 px


def lin(d):
    (a, pa), (b, pb) = sorted(d.items())
    k = (pb - pa) / (b - a)
    return (lambda v: pa + (v - a) * k), (lambda p: a + (p - pa) / k)


xl, xl_inv = lin(X_TICKS_LEFT)
xr, xr_inv = lin(X_TICKS_RIGHT)
yv, yv_inv = lin(Y_VOUT)
ye, ye_inv = lin(Y_EPSC)
T_LEFT_MAX = xl_inv(X_BREAK)    # times plotted left of the break
T_RIGHT_MIN = xr_inv(X_BREAK)   # times plotted right of the break
T_MIN, T_MAX = xl_inv(X_AXIS_LEFT), xr_inv(X_AXIS_RIGHT)


def tx(t):
    """Pixel column of time t, or None if t falls outside the plotted ranges."""
    if T_MIN <= t <= T_LEFT_MAX:
        return xl(t)
    if T_RIGHT_MIN <= t <= T_MAX:
        return xr(t)
    return None


def px_to_t(p):
    return xl_inv(p) if p < X_BREAK else xr_inv(p)


# --- the published image ----------------------------------------------------------------------
doc = fitz.open(PDF)
page = doc[PAGE]
xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
info = doc.extract_image(xref)
pix = fitz.Pixmap(info["image"])
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
img_rect = page.get_image_rects(xref)[0]
SX, SY = img_rect.width / pix.width, img_rect.height / pix.height
gray = img.sum(2) / 3
r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
teal = (g > 140) & (r < 120) & (g - r > 80)
orange = (r > 200) & (g < 175) & (b < 120) & (r - b > 120)

# --- the file ---------------------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "fig3d.csv", encoding="utf-8")))
cmp_rows = {int(c["file_row"]): c for c in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
reproduced = {k for k, c in cmp_rows.items() if c["role"].startswith("baseline") and float(f'{float(c["generated"]):.3g}') == float(c["published"])}
tr1 = [(float(x["Time(s)"]), float(x["EPSC(nA)"])) for x in rows if x["Time(s)"]]
tr2 = [(float(x["Time(s).2"]), float(x["EPSC(nA).2"])) for x in rows if x["Time(s).2"]]
vout = [(int(x["file_row"]), float(x["Time(s).3"]), float(x["Vout"])) for x in rows]
pulses = [(row, t, v) for row, t, v in vout if v == 5]
base = [(row, t, v) for row, t, v in vout if v != 5]

points = []        # measured marks
comparison = []

# 1. Vout pulses: dark vertical lines rising from the baseline to 2.5 V and above.
mid = round(yv(2.5))
dark_cols = [x for x in range(X_AXIS_LEFT + 3, X_AXIS_RIGHT - 3) if gray[mid, x] < 120]
groups = []
for x in dark_cols:
    if groups and x - groups[-1][-1] <= 1:
        groups[-1].append(x)
    else:
        groups.append([x])
meas_pulses = []
for gcols in groups:
    xc = float(np.mean(gcols))
    lo, hi = int(min(gcols)) - 4, int(max(gcols)) + 5
    wide = [y for y in range(VOUT_ROWS[0], mid) if (gray[y, lo:hi] < 120).sum() >= 4]   # the square cap
    yc = float(np.mean(wide)) if wide else float("nan")
    meas_pulses.append((xc, yc))
    points.append({"element": "Vout pulse", "x_px": f"{xc:.1f}", "y_px": f"{yc:.1f}",
                   "time_s": f"{px_to_t(xc):.3f}", "value": f"{yv_inv(yc):.2f}"})
pulse_ok = 0
dt_max = dv_max = 0.0
for (row, t, v), (xc, yc) in zip(pulses, meas_pulses):
    pulse_ok += abs(px_to_t(xc) - t) <= TOL_T and abs(yv_inv(yc) - v) <= TOL_V
    dt_max = max(dt_max, abs(px_to_t(xc) - t))
    dv_max = max(dv_max, abs(yv_inv(yc) - v))
comparison.append({"element": "Vout pulses (file rows set to 5)", "file_values": len(pulses),
                   "file_values_plotted": sum(tx(t) is not None for _, t, _ in pulses),
                   "measured": len(pulses),
                   "published_marks": len(meas_pulses), "agree": pulse_ok if len(meas_pulses) == len(pulses) else 0,
                   "tolerance": f"+-{TOL_T} s, +-{TOL_V} V", "reproduced_cells": 0,
                   "largest_difference": f"{dt_max:.3f} s, {dv_max:.2f} V"})

# 2. Vout baseline: the dark line along 0 V. Measure its extent at every plotted baseline time.
base_ok = 0
base_plotted = 0
base_skipped = 0   # on the left frame line or the "//" break mark, where the 0 V line is not clean
band = []
for row, t, v in base:
    p = tx(t)
    if p is None:
        continue
    base_plotted += 1
    if abs(p - X_AXIS_LEFT) < 3 or abs(p - X_BREAK) < 6:
        base_skipped += 1
        continue
    col = gray[VOUT_ROWS[0]:VOUT_ROWS[1] + 8, int(round(p))]
    ys = np.where(col < 120)[0] + VOUT_ROWS[0]
    ys = ys[ys > yv(0.5)]                       # the line along the bottom only
    if len(ys) == 0:
        continue
    vlo, vhi = yv_inv(ys.max() + 0.5), yv_inv(ys.min() - 0.5)
    band.append((vlo, vhi))
    base_ok += vlo <= v <= vhi
band_lo = min(b[0] for b in band)
band_hi = max(b[1] for b in band)
points.append({"element": "Vout baseline line", "x_px": "", "y_px": "", "time_s": "",
               "value": f"{band_lo:.2f} to {band_hi:.2f}"})
comparison.append({"element": "Vout baseline (generated cells)", "file_values": len(base),
                   "file_values_plotted": base_plotted, "measured": base_plotted - base_skipped,
                   "published_marks": "line",
                   "agree": base_ok, "tolerance": f"inside the 0 V line ({band_lo:.2f} to {band_hi:.2f} V); "
                                                f"{base_skipped} on the frame or break mark not measured",
                   "reproduced_cells": sum(1 for row, t, v in base if row in reproduced and tx(t) is not None),
                   "largest_difference": "inside the line"})


# 3. EPSC spike tops: the circle marker at the top of each spike line.
def spike_tops(trace):
    """File samples that are local maxima above 150 nA (the spike tops)."""
    out = []
    for i in range(1, len(trace) - 1):
        t, v = trace[i]
        if v > 150 and v > trace[i - 1][1] and v > trace[i + 1][1]:
            out.append((t, v))
    return out


for name, trace, mask in [("EPSC trace 1 (teal) spike tops", tr1, teal),
                          ("EPSC trace 2 (orange) spike tops", tr2, orange)]:
    tops = spike_tops(trace)
    ok = 0
    dmax = 0.0
    for t, v in tops:
        p = tx(t)
        lo, hi = int(round(p)) - 2, int(round(p)) + 3
        ys = [y for y in range(EPSC_ROWS[0], EPSC_ROWS[1]) if mask[y, lo:hi].any()]
        yc = min(ys) + MARKER_R
        vm = ye_inv(yc)
        ok += abs(vm - v) <= TOL_NA
        dmax = max(dmax, abs(vm - v))
        points.append({"element": name, "x_px": f"{p:.1f}", "y_px": f"{yc:.1f}",
                       "time_s": f"{t:.3f}", "value": f"{vm:.1f}"})
    comparison.append({"element": name, "file_values": len(tops), "file_values_plotted": len(tops),
                       "measured": len(tops), "published_marks": len(tops), "agree": ok, "tolerance": f"+-{TOL_NA} nA",
                       "reproduced_cells": 0, "largest_difference": f"{dmax:.1f} nA"})

with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(points[0]))
    w.writeheader()
    w.writerows(points)
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(comparison[0]))
    w.writeheader()
    w.writerows(comparison)
for c in comparison:
    print(f'{c["element"]}: {c["agree"]} of {c["measured"]} measured file values agree ({c["tolerance"]})')

# --- local overlay on the published panel (CC BY-NC-ND: not committed) ----------------------------
CLIP = fitz.Rect(398, 286, 528, 431)    # page points around panel d
ZOOM = 6
render = page.get_pixmap(clip=CLIP, matrix=fitz.Matrix(ZOOM, ZOOM))
crop = np.frombuffer(render.samples, dtype=np.uint8).reshape(render.height, render.width, render.n)[:, :, :3]


def to_render(px, py):
    return ((img_rect.x0 + px * SX - CLIP.x0) * ZOOM, (img_rect.y0 + py * SY - CLIP.y0) * ZOOM)


def draw_file(ax, to_xy):
    for trace in (tr1, tr2):
        pts = [to_xy(tx(t), ye(v)) for t, v in trace if tx(t) is not None and v > -50]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "o", ms=2.2, mfc="none", mec="blue", mew=0.6)
    yth = to_xy(0, ye(THRESHOLD_NA))[1]
    ax.plot([to_xy(X_AXIS_LEFT, 0)[0], to_xy(X_AXIS_RIGHT, 0)[0]], [yth, yth], color="0.4", lw=0.6, ls=":")
    pb = [to_xy(tx(t), yv(v)) for row, t, v in base if tx(t) is not None]
    ax.plot([p[0] for p in pb], [p[1] for p in pb], "_", color="red", ms=4, mew=1.0)
    pp = [to_xy(tx(t), yv(v)) for row, t, v in pulses]
    ax.plot([p[0] for p in pp], [p[1] for p in pp], "_", color="blue", ms=6, mew=1.2)


(OUT_LOCAL := HERE / "sources" / "overlays_local").mkdir(parents=True, exist_ok=True)
fig, axs = plt.subplots(1, 2, figsize=(10, 6.4), dpi=110)
for ax in axs:
    ax.imshow(crop)
    ax.set_axis_off()
axs[0].set_title("Fig. 3d as published", fontsize=9)
draw_file(axs[1], to_render)
axs[1].plot([], [], "_", color="red", ms=6, mew=1.2, label="Vout baseline cells reproduced by replay.py")
axs[1].plot([], [], "_", color="blue", ms=6, mew=1.2, label="Vout cells equal to 5")
axs[1].plot([], [], "o", ms=3, mfc="none", mec="blue", label="EPSC values in fig3d.txt")
axs[1].plot([], [], ":", color="0.4", lw=0.8, label="427 nA threshold (Results)")
axs[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), fontsize=7, framealpha=0.9, ncol=2)
n_agree = sum(c["agree"] for c in comparison)
n_plot = sum(c["measured"] for c in comparison)
n_skip = base_skipped
axs[1].set_title(f"Fig. 3d with fig3d.txt drawn on top: {n_agree} of {n_plot} measured\n"
                 f"file values agree with the published marks", fontsize=9)
fig.tight_layout()
fig.savefig(OUT_LOCAL / "figure_3d_overlay.png")
plt.close(fig)

# --- committed replot: file values and the measured published positions, no published pixels ---
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.6), dpi=120, sharex=True,
                             gridspec_kw={"height_ratios": [1.6, 1]})
for ax in (a1, a2):
    ax.set_xlim(X_AXIS_LEFT, X_AXIS_RIGHT)
    ax.axvline(X_BREAK, color="0.7", lw=0.6, ls="--")
a2.set_xticks([xl(6), xl(7), xr(11), xr(12)], ["6", "7", "11", "12"])
a2.set_xlabel("Time (s)  (broken axis as in Fig. 3d: about 8.0 | 9.9 s at the dashed line)")
for trace, col in ((tr1, "blue"), (tr2, "blue")):
    xs = [tx(t) for t, v in trace if tx(t) is not None]
    vs = [v for t, v in trace if tx(t) is not None]
    a1.plot(xs, vs, "o-", ms=2.5, mfc="none", color=col, lw=0.5)
a1.axhline(THRESHOLD_NA, color="0.5", lw=0.6, ls=":", label="427 nA threshold (Results)")
a1.set_ylim(ye_inv(EPSC_ROWS[1]), ye_inv(EPSC_ROWS[0]))
a1.set_ylabel("EPSC (nA)")
m = [p for p in points if p["element"].startswith("EPSC")]
a1.plot([float(p["x_px"]) for p in m], [float(p["value"]) for p in m], "kx", ms=5, mew=1.0,
        label="spike tops measured on the published panel")
a1.plot([], [], "o-", ms=3, mfc="none", color="blue", lw=0.5, label="EPSC values in fig3d.txt")
a1.legend(fontsize=6.5, loc="upper left")
xb = [tx(t) for row, t, v in base if tx(t) is not None]
vb = [v for row, t, v in base if tx(t) is not None]
a2.plot(xb, vb, "_", color="red", ms=5, mew=1.2, label="Vout baseline cells reproduced by replay.py (0-0.01 V)")
a2.plot([tx(t) for row, t, v in pulses], [v for row, t, v in pulses], "_", color="blue", ms=8, mew=1.5,
        label="Vout cells equal to 5")
a2.vlines([tx(t) for row, t, v in pulses], 0, 5, color="blue", lw=0.6)
mp = [p for p in points if p["element"] == "Vout pulse"]
a2.plot([float(p["x_px"]) for p in mp], [float(p["value"]) for p in mp], "kx", ms=6, mew=1.0,
        label="pulses measured on the published panel")
a2.axhspan(band_lo, band_hi, color="0.6", alpha=0.35, lw=0,
           label=f"published 0 V line ({band_lo:.2f} to {band_hi:.2f} V)")
a2.set_ylim(yv_inv(VOUT_ROWS[1] + 6), yv_inv(VOUT_ROWS[0]))
a2.set_ylabel("Vout (V)")
a2.legend(fontsize=6.0, loc="center left")
fig.suptitle(f"Fig. 3d replotted from fig3d.txt: {n_agree} of {n_plot} measured file values agree\n"
             f"with the marks measured on the published panel ({n_skip} baseline points on the frame or break not measured)",
             fontsize=8.5)
fig.tight_layout()
(HERE / "overlays").mkdir(exist_ok=True)
fig.savefig(HERE / "overlays" / "figure_3d_replot.png")
plt.close(fig)
print("wrote figure_points.csv, figure_comparison.csv, overlays/figure_3d_replot.png, sources/overlays_local/figure_3d_overlay.png")
