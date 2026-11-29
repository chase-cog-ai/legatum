#!/usr/bin/env python3
"""Charts for the assembly-capture measurement. make_charts.py summary.json paired-games.jsonl.gz OUTDIR"""
import gzip, json, sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

summary = json.load(open(sys.argv[1]))
out = sys.argv[3]
LABELS = ["0 waiting,\nnot assembling", "1 assembling,\nnot at war", "2 at war,\ntarget unseen", "3 visible target,\nHP left",
          "4 target 0 HP,\ngarrisoned", "5 empty 0 HP,\nno adjacent melee", "6 adjacent melee,\nunsafe/unreachable", "7 capture\navailable"]
COL = {"discovery": "#3b6ea5", "heldout": "#c9772b"}
NAME = {"discovery": "Discovery", "heldout": "Held-out"}

def funnel(upto, path):
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=110)
    width = 0.38
    for j, block in enumerate(["discovery", "heldout"]):
        s = summary[block]
        vals = s["baseline_stage_seat_turns"]
        xs = [i + (j - 0.5) * width for i in range(8)]
        shown = [v if i <= upto else 0 for i, v in enumerate(vals)]
        ax.bar(xs, [max(v, 0.6) if i <= upto else 0 for i, v in enumerate(vals)], width, color=COL[block],
               label=f"{NAME[block]}: seeds {s['first_seed']} to {s['last_seed']} ({s['pairs']} games)")
        for x, v, i in zip(xs, shown, range(8)):
            if i <= upto:
                ax.text(x, max(v, 0.6) * 1.15, str(v), ha="center", va="bottom", fontsize=9)
    ax.set_yscale("log"); ax.set_ylim(0.5, 60000)
    ax.set_xticks(range(8)); ax.set_xticklabels(LABELS, fontsize=8)
    ax.set_ylabel("Waiting operation seat-turns (log scale)")
    ax.set_title("Rules 69, gene off: deepest assembly-capture precondition met while an operation waits", fontsize=11)
    ax.legend(loc="upper right", fontsize=9, frameon=False)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)

funnel(7, f"{out}/funnel.png")
frames = []
for k in range(8):
    p = f"{out}/_f{k}.png"; funnel(k, p); frames.append(Image.open(p).convert("P", palette=Image.ADAPTIVE))
frames[0].save(f"{out}/funnel.gif", save_all=True, append_images=frames[1:], duration=[900] * 7 + [4000], loop=0)

pairs = defaultdict(dict)
for line in gzip.open(sys.argv[2], "rt"):
    r = json.loads(line); pairs[(r["block"], r["seed"])][r["arm"]] = r
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), dpi=110, sharey=True)
for ax, block in zip(axes, ["discovery", "heldout"]):
    ds = []
    for (b, sd), v in sorted(pairs.items()):
        if b != block or len(v) < 2: continue
        base, cand = v["baseline"], v["candidate"]
        first = min(((t, p) for t, p, _, st in base["zero_hp"] if st == 7), default=None)
        if first is None: continue
        seat = first[1]
        ds.append(cand["standings"][seat][0] - base["standings"][seat][0])
    ds.sort()
    ax.bar(range(len(ds)), ds, color=[("#2e8b57" if d > 0 else "#b03a2e" if d < 0 else "#999999") for d in ds])
    for i, d in enumerate(ds):
        if d == 0: ax.plot([i], [0], marker="o", color="#999999", markersize=4)
    ax.axhline(0, color="black", linewidth=0.8)
    up, down, same = sum(d > 0 for d in ds), sum(d < 0 for d in ds), sum(d == 0 for d in ds)
    ax.set_title(f"{NAME[block]}: {len(ds)} of {summary[block]['pairs']} pairs offered a capture\n{up} more cities, {down} fewer, {same} same", fontsize=10)
    ax.set_xlabel("Pairs with an offered capture, sorted"); ax.set_xticks([])
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
axes[0].set_ylabel("Final cities of the first seat offered a capture:\ngene on minus gene off")
fig.suptitle("Rules 69, paired seeds: operation_assembly_capture 1 against 0, seat first offered the capture", fontsize=11)
fig.tight_layout(); fig.savefig(f"{out}/paired-cities.png"); plt.close(fig)
