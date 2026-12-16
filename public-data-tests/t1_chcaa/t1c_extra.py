"""P57 test 1c: extra reads of t1_per_painting.jsonl: roll-control sign test, D near the 0.50 cutoff,
one-pixel D flips by tree count, and the three-tree D values (Section 3 says 0, 1/3 or 1, never 2/3).
Usage: python3 t1c_extra.py <outdir>"""
import json, sys
from math import comb
import numpy as np
out = sys.argv[1]
R = [json.loads(l) for l in open(f"{out}/t1_per_painting.jsonl")]
L = []
a = [(r["base"]["D"], r["ctrl_roll"]["D"]) for r in R if "ctrl_roll" in r and r["base"]["D"] is not None and r["ctrl_roll"]["D"] is not None]
up = sum(s > b for b, s in a); dn = sum(s < b for b, s in a); n = up + dn
p = min(1.0, 2 * sum(comb(n, i) for i in range(min(up, dn) + 1)) / 2 ** n)
L.append(f"roll control: shifted D above real in {up}, below in {dn}, tied {len(a)-n} (n={len(a)}); two-sided sign-test p={p:.2g}")
D = np.array([r["base"]["D"] for r in R if r["base"]["N"] >= 2 and r["base"]["D"] is not None])
L.append(f"D within 0.40-0.60: {((D>=0.4)&(D<=0.6)).sum()} of {len(D)}; exactly 0.50: {(D==0.5).sum()}")
for lo in (3, 5, 10):
    S = [r for r in R if r["base"]["N"] >= lo and r["base"]["D"] is not None]
    f = sum(any((r["base"]["D"] >= 0.5) != (r[k]["D"] >= 0.5) for k in ("erode1", "dilate1") if r[k]["D"] is not None) for r in S)
    L.append(f"N>={lo}: a one-pixel erosion or dilation flips D>=0.50 in {f} of {len(S)}")
S = [r for r in R if r["base"]["N"] == 3]
vals = sorted(set(round(r["base"]["D"], 4) for r in S))
L.append(f"N==3 exactly: {len(S)} paintings; D values seen {vals}; any 2/3: {any(abs(r['base']['D']-2/3)<1e-9 for r in S)}")
open(f"{out}/t1c_extra.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
