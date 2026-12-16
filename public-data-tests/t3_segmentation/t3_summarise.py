"""Summarise t3_per_painting.json (P57 test 3).  Usage: python3 t3_summarise.py <outdir>"""
import json, sys
import numpy as np
out = sys.argv[1]
R = json.load(open(f"{out}/t3_per_painting.json"))
J = len(R); L = []
p = L.append
y = 0; u = sum(r["verdict"] == "unresolved" for r in R); n = sum(r["verdict"] == "negative" for r in R)
p(f"frame J={J} Met public-domain European landscapes; definite positive y={y}, definite negative n={n}, unresolved u={u}")
p(f"Proposition 4 interval for the legacy-rule positive share in this frame: [{y}/{J}, {y+u}/{J}] = [{y/J:.2f}, {(y+u)/J:.2f}] (valid only if the segmenter's labels were correct; they are not validated)")
from collections import Counter
p("reasons for definite negatives: " + str(Counter(w for r in R if r["verdict"] == "negative" for w in r["why"]).most_common()))
G = [r for r in R if r["G"] is not None]
p(f"G interval (H/L over two LAND and two H definitions): upper end below 0.50 in {sum(r['G'][1] < 0.5 for r in G)} of {len(G)}; G upper end exactly 0 in {sum(r['G'][1] == 0 for r in G)}; widest interval {max(r['G'][1]-r['G'][0] for r in G):.3f}")
qw = [r["q"][1] - r["q"][0] for r in R]
p(f"q = L/F interval width: median {np.median(qw):.3f}, max {max(qw):.3f} (mountain/hill/rock in or out of LAND)")
for tb in ("Tmax_loose", "Tmax_col"):
    c = Counter(r[f"O50_{tb}"] for r in R)
    lows = [r[f"O_low_{tb}"] for r in R if r[f"O_low_{tb}"] is not None]
    p(f"legacy O >= 0.50 under {tb}: {dict(c)}; lower end of O: median {np.median(lows):.3f}, min {min(lows):.3f}")
Nl = [r["N_proxy"] for r in R]
p(f"tree regions of at least 0.1% of the picture (N proxy, undercounts touching crowns): median {np.median(Nl):.0f}, >=3 in {sum(x >= 3 for x in Nl)} of {J}")
ar = np.array([r["agree_resize"] for r in R]); ash = np.array([r["agree_shuffle"] for r in R])
p(f"POSITIVE CONTROL (0.75 resize): group agreement median {np.median(ar):.2f}; >= 0.80 in {(ar >= 0.8).sum()} of {J}; below: {[(r['objectID'], r['artist'], round(r['agree_resize'],2)) for r in R if r['agree_resize'] < 0.8]}")
p(f"NEGATIVE CONTROL (pixel shuffle): group agreement median {np.median(ash):.2f}; < 0.50 in {(ash < 0.5).sum()} of {J} (fires when all < 0.50: {bool((ash < 0.5).all())})")
lo = np.array([r["land_lower_half"] for r in R]); lf = np.array([r["land_lower_half_flipped"] for r in R])
p(f"upside-down copy: share of ground pixels in the lower half, original median {np.median(lo):.2f} vs flipped median {np.median(lf):.2f}; flipped below original in {(lf < lo).sum()} of {J}")
open(f"{out}/t3_summary.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
