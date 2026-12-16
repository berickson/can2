"""Plot floor-position error vs distance from eval.json (static PNG for the README).

    python detector/plot_eval.py detector/results/m1280_v1/eval.json docs/images/detector-error-vs-distance.png
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

d = json.load(open(sys.argv[1]))
mids = []
for b in d["bins"]:
    lo, hi = (float(x) for x in b["bin"].split()[0].split("-"))
    mids.append((lo + hi) / 2 if hi < 4 else 3.4)
series = [("rays", "Floor rays, exact camera pose", "#257de0"),
          ("pnp", "PnP, camera pose ±0.5°", "#f47230"),
          ("rays_noisy", "Floor rays, camera pose ±0.5°", "#00b894")]
fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
ax.set_facecolor("#ffffff")
# targets as an upper-limit step: a few mm (5) near grasp range, a few cm (50) out to 3.5 m
ax.plot([0.2, 0.8, 0.8, 3.6], [5, 5, 50, 50], color="#666666", lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(0.83, 4.0, "← target ≤ 5 mm", color="#666666", fontsize=8)
ax.text(0.85, 58, "target ≤ 5 cm", color="#666666", fontsize=8)
for key, label, col in series:
    xs = [m for m, b in zip(mids, d["bins"]) if b[key]]
    med = [b[key]["median_mm"] for b in d["bins"] if b[key]]
    p90 = [b[key]["p90_mm"] for b in d["bins"] if b[key]]
    ax.plot(xs, med, color=col, lw=2, marker="o", ms=5, mec="#ffffff", mew=2, zorder=3)
    ax.fill_between(xs, med, p90, color=col, alpha=0.12, lw=0, zorder=2)
    ax.annotate(label, (xs[-1], med[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8, color="#191919")
ax.set_yscale("log")
ax.set_ylim(0.3, 1000)
ax.set_xlim(0.2, 3.6)
ax.set_xlabel("Camera-to-can distance (m)", color="#666666")
ax.set_ylabel("Floor position error (mm, log scale)", color="#666666")
ax.set_title(f"Standing cans in sim: median error (line) to 90th percentile (band), {d['images']} renders",
             fontsize=9, color="#191919", loc="left")
ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color("#bbbbbb")
ax.tick_params(colors="#666666", labelsize=8)
fig.subplots_adjust(right=0.72)
fig.savefig(sys.argv[2], facecolor="#ffffff")
