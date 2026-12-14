"""Figures 1-6 of the JAIC manuscript (English labels).
Usage:  python jaic_gambar.py <data_raw> <notebook_output> <out_dir>
Fig. 1 is a flow diagram (no data); Fig. 2 uses point coordinates and the NASA POWER grid size;
Fig. 3-4 are computed from the NASA POWER data; Fig. 5 reads matriks_konfusi_*.csv and Fig. 6
reads permutation_importance.csv written by the notebook."""
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap

data_dir, nb_out, out = sys.argv[1:4]
points = {"hulu": "hulu_batutegi", "tengah": "tengah_argoguruh", "hilir": "hilir_sekampung"}
data = {z: pd.read_csv(f"{data_dir}/power_{n}_2015_2025.csv", parse_dates=["date"]) for z, n in points.items()}

LABEL = {"hulu": "Upstream", "tengah": "Middle", "hilir": "Downstream"}
COLOR = {"hulu": "#257de0", "tengah": "#f47230", "hilir": "#00b894"}
LINE = {"hulu": ("-", "o"), "tengah": ("--", "s"), "hilir": ("-.", "^")}
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
import os
from matplotlib import font_manager
for f in ("Cambria.ttc", "Cambriab.ttf", "Cambriai.ttf"):
    q = "/Applications/Microsoft Word.app/Contents/Resources/DFonts/" + f
    if os.path.exists(q):
        font_manager.fontManager.addfont(q)
plt.rcParams.update({"font.family": ["Cambria", "Times New Roman", "DejaVu Serif"], "font.size": 8,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": "#999999", "axes.linewidth": 0.7, "svg.fonttype": "none"})


def recessive(ax, axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis=axis, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(f"{out}/{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


# ---------- Fig. 1: research flow (snake layout) ----------
fig, ax = plt.subplots(figsize=(5.8, 2.45))
ax.set_xlim(0, 30); ax.set_ylim(0, 12.6); ax.axis("off")
W, H = 8.2, 2.6
X = (4.3, 15.0, 25.7)
Y = (11.0, 6.4, 1.8)


def box(x, y, text, w=W, h=H):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.25",
                                fc="white", ec=INK, lw=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=7.6, linespacing=1.2)


def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, shrinkA=0, shrinkB=0, mutation_scale=8))


box(X[0], Y[0], "NASA POWER daily data\n(three grid points,\n2015–2025)")
box(X[1], Y[0], "Data cleaning and\nengineering of\n24 features")
box(X[2], Y[0], "Target: rainfall class\nof the next day (t+1)")
box(X[2], Y[1], "Chronological split:\ntraining, validation,\nand test sets")
box(X[1], Y[1], "Training of RF,\nXGBoost, and SVM\non the training set")
box(X[0], Y[1], "Model selection by\nhighest validation\nmacro-F1")
box(X[0], Y[2], "Final evaluation\non the test set")
box(X[1], Y[2], "Permutation feature\nimportance")
box(X[2], Y[2], "Sensitivity to\nrandom_state\n(30 seeds)")
arrow(X[0] + W / 2, Y[0], X[1] - W / 2, Y[0])
arrow(X[1] + W / 2, Y[0], X[2] - W / 2, Y[0])
arrow(X[2], Y[0] - H / 2, X[2], Y[1] + H / 2)
arrow(X[2] - W / 2, Y[1], X[1] + W / 2, Y[1])
arrow(X[1] - W / 2, Y[1], X[0] + W / 2, Y[1])
arrow(X[0], Y[1] - H / 2, X[0], Y[2] + H / 2)
arrow(X[0] + W / 2, Y[2], X[1] - W / 2, Y[2])
arrow(X[1] + W / 2, Y[2], X[2] - W / 2, Y[2])
save(fig, "Figure_1_research_flow")

# ---------- Fig. 2: points and grid cells ----------
DLAT, DLON = 0.5, 0.625
NAME = {"hulu": "Upstream (Batutegi Dam)", "tengah": "Middle (Argoguruh)", "hilir": "Downstream (lower Sekampung)"}
SHIFT = {"hulu": (0.08, -0.115), "tengah": (0.05, 0.29), "hilir": (-0.02, -0.22)}
COORD = {"hulu": "(−5.255°, 104.781°)", "tengah": "(−5.16°, 105.11°)", "hilir": "(−5.45°, 105.60°)"}
fig, ax = plt.subplots(figsize=(4.9, 3.15))
for z, df in data.items():
    la, lo = df.lat.iloc[0], df.lon.iloc[0]
    cla, clo = round(la / DLAT) * DLAT, round(lo / DLON) * DLON
    ax.add_patch(Rectangle((clo - DLON / 2, cla - DLAT / 2), DLON, DLAT, facecolor=COLOR[z], alpha=0.16,
                           edgecolor=COLOR[z], linewidth=1.2))
    ax.plot(clo, cla, "+", color=COLOR[z], ms=9, mew=1.5)
    ax.plot(lo, la, LINE[z][1], color=COLOR[z], ms=8, mec="black", mew=0.8, zorder=3)
    dx, dy = SHIFT[z]
    ax.text(lo + dx, la + dy, f"{NAME[z]}\n{COORD[z]}", ha="center", va="center", fontsize=7.5, zorder=4,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#999999", lw=0.6))
ax.set_xlim(104.55, 106.05); ax.set_ylim(-5.85, -4.65)
ax.set_aspect(1 / np.cos(np.radians(5.25)))
fmt = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.2f}".replace("-", "−"))
ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Latitude (°)"); ax.tick_params(labelsize=7.5)
save(fig, "Figure_2_grid_points")

# ---------- Fig. 3: monthly mean rainfall ----------
fig, ax = plt.subplots(figsize=(5.2, 2.5))
for z, df in data.items():
    m = df.groupby(df.date.dt.month).PRECTOTCORR.mean()
    ls, mk = LINE[z]
    ax.plot(m.index, m.values, ls, marker=mk, color=COLOR[z], lw=1.8, ms=5, mec="white", mew=0.6, label=LABEL[z])
ax.set_xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_ylabel("Mean rainfall (mm/day)"); ax.set_ylim(0)
recessive(ax); ax.legend(frameon=False)
save(fig, "Figure_3_monthly_mean")

# ---------- Fig. 4: distribution of daily rainfall ----------
fig, ax = plt.subplots(figsize=(5.2, 2.5))
edges = np.linspace(0, max(d.PRECTOTCORR.max() for d in data.values()), 41)
for z, df in data.items():
    ax.hist(df.PRECTOTCORR, bins=edges, histtype="step", linewidth=1.4, color=COLOR[z], ls=LINE[z][0], label=LABEL[z])
ax.set_yscale("log"); ax.set_xlabel("Daily rainfall (mm)"); ax.set_ylabel("Number of days (log scale)")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
recessive(ax); ax.legend(frameon=False)
save(fig, "Figure_4_distribution")

# ---------- Fig. 5: confusion matrices (three panels, one colour scale) ----------
cms = [pd.read_csv(f"{nb_out}/matriks_konfusi_{k}.csv").to_numpy() for k in ("Random", "XGBoost", "SVM")]
cmap = LinearSegmentedColormap.from_list("blue", ["#f4f9fe", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
vmax = max(c.max() for c in cms)
fig, axes = plt.subplots(1, 3, figsize=(6.0, 2.15), sharey=True)
for ax, cm, title in zip(axes, cms, ("(a) Random Forest", "(b) XGBoost", "(c) SVM (RBF)")):
    ax.imshow(cm, cmap=cmap, vmin=0, vmax=vmax)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=8,
                    color="white" if cm[i, j] > 0.5 * vmax else INK)
    ax.set_xticks(range(4)); ax.set_yticks(range(4))
    ax.set_xlabel("Predicted class"); ax.set_title(title, fontsize=8.5, pad=4)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, 4, 1), minor=True); ax.set_yticks(np.arange(-.5, 4, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="minor", length=0)
axes[0].set_ylabel("Actual class")
fig.tight_layout(w_pad=1.0)
save(fig, "Figure_5_confusion_matrices")

# ---------- Fig. 6: permutation importance ----------
def english(name):
    return name.replace("hulu", "upstream").replace("tengah", "middle").replace("hilir", "downstream")


imp = pd.read_csv(f"{nb_out}/permutation_importance.csv").iloc[::-1]
fig, ax = plt.subplots(figsize=(5.2, 4.3))
ax.barh([english(f) for f in imp["fitur"]], imp["mean"], xerr=imp["std"], color="#257de0", height=0.62,
        capsize=2, error_kw={"lw": 0.8, "ecolor": INK})
ax.axvline(0, color=INK, lw=0.7)
ax.set_xlabel("Decrease in macro-F1 after permuting the feature")
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.3f}".replace("-", "−")))
recessive(ax, "x"); ax.tick_params(axis="y", length=0, labelcolor=INK, labelsize=7.2); ax.margins(y=0.01)
save(fig, "Figure_6_permutation_importance")
print("done")
