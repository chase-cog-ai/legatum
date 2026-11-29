#!/usr/bin/env python3
"""Charts for the Scout sentry measurement (issue #524) from analyze.py's summary.json.

    python3 make_charts.py summary.json OUTDIR
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open(sys.argv[1]))
out = sys.argv[2]
TURNS = ["40", "80", "120", "160", "200"]
BLOCKS = [("primary", "Primary seeds"), ("heldout", "Held-out seeds")]
ON, OFF = "#8a6d3b", "#1f6fb2"
SUB = "Rules 69, six Hard seats, measured seat only; 95% seed bootstrap intervals"


def knowledge(upto, path):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6), sharex=True)
    rows = [("explored_pct", "Map explored (%)", 45), ("city_share", "Rival cities known (%)", 70)]
    for r, (field, label, top) in enumerate(rows):
        for c, (block, title) in enumerate(BLOCKS):
            ax = axes[r][c]
            ts = TURNS[:upto]
            ms = [d[block][f"t{t}_{field}"] for t in ts]
            x = [int(t) for t in ts]
            ax.plot(x, [m["on"] for m in ms], "o-", color=ON, label="sentry on (default)")
            ax.plot(x, [m["off"] for m in ms], "o-", color=OFF, label="sentry off")
            for xi, m in zip(x, ms):
                lo, hi = m["ci95"]
                ax.annotate(f"+{m['diff']:.1f}\n[{lo:.1f}, {hi:.1f}]", (xi, m["off"]),
                            textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8)
            ax.set_xlim(25, 215)
            ax.set_ylim(0, top)
            ax.set_xticks([int(t) for t in TURNS])
            ax.grid(alpha=0.25)
            ax.set_title(f"{title}: {label.lower()}", fontsize=10)
            if c == 0:
                ax.set_ylabel(label)
            if r == 1:
                ax.set_xlabel("Turn (seats still alive at that turn)")
            if r == 0 and c == 0:
                ax.legend(loc="lower right", fontsize=9)
    fig.suptitle("What the measured seat knows, sentry on vs off (labels: off minus on)\n" + SUB,
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def outcomes(path):
    metrics = [("win_pct", "Win rate (points)"), ("vp_share_pct", "VP share (points)"),
               ("eliminated_pct", "Eliminated (points)"), ("cities_lost", "Cities lost"),
               ("cities_taken", "Cities taken"), ("end_cities", "Cities at the end"),
               ("scouts_lost", "Scouts lost")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, (block, title) in zip(axes, BLOCKS):
        for i, (key, label) in enumerate(metrics):
            m = d[block][key]
            lo, hi = m["ci95"]
            ax.plot([lo, hi], [i, i], color="#444", lw=2)
            ax.plot([m["diff"]], [i], "o", color=OFF)
            ax.annotate(f"{m['diff']:+.2f}", (hi, i), textcoords="offset points",
                        xytext=(6, -3), fontsize=8)
        ax.axvline(0, color="#999", lw=1)
        ax.set_yticks(range(len(metrics)))
        ax.set_yticklabels([m[1] for m in metrics])
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=0.25)
        ax.set_title(f"{title} ({d[block]['pairs']} pairs)", fontsize=10)
        ax.set_xlabel("sentry off minus sentry on")
    fig.suptitle("Game outcomes for the measured seat, sentry off minus on\n" + SUB,
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


knowledge(5, f"{out}/knowledge.png")
outcomes(f"{out}/outcomes.png")
for n in range(1, 6):
    knowledge(n, f"{out}/frame{n}.png")
from PIL import Image

frames = [Image.open(f"{out}/frame{n}.png").convert("P", palette=Image.ADAPTIVE) for n in range(1, 6)]
frames[0].save(f"{out}/knowledge.gif", save_all=True, append_images=frames[1:],
               duration=[1000, 1000, 1000, 1000, 4000], loop=0)
