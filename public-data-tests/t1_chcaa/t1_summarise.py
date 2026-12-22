"""Summarise t1_per_painting.jsonl (P57 Savannah public-data test 1).  Usage: python3 t1_summarise.py <outdir>"""
import json
import sys

import numpy as np

out = sys.argv[1]
R = [json.loads(l) for l in open(f"{out}/t1_per_painting.jsonl")]
L = []
p = L.append
n = len(R)
p(f"paintings analysed: {n}")
p(f"mask shape equals stated original size: {sum(r['shape_matches'] for r in R)} of {n}")
N = np.array([r["base"]["N"] for r in R])
p(f"paintings with 0 / 1 / 2 / >=3 detected trees: {(N==0).sum()} / {(N==1).sum()} / {(N==2).sum()} / {(N>=3).sum()}")
T1 = [r for r in R if r["base"]["N"] >= 1]
T2 = [r for r in R if r["base"]["N"] >= 2]
T3 = [r for r in R if r["base"]["N"] >= 3]
q = lambda a: "median %.4g, IQR %.4g to %.4g, max %.4g" % (np.median(a), *np.percentile(a, [25, 75]), np.max(a))
C = np.array([r["base"]["C"] for r in T1]); p(f"C (tree union / picture), N>=1 (n={len(T1)}): {q(C)}")
p(f"  C within the legacy band 0.05-0.40: {((C>=0.05)&(C<=0.40)).sum()} of {len(T1)}")
D = np.array([r["base"]["D"] for r in T2 if r["base"]["D"] is not None])
p(f"D (share of trees apart), N>=2 (n={len(D)}): {q(D)}; D>=0.50 in {(D>=0.5).sum()}; D==0 in {(D==0).sum()}; D==1 in {(D==1).sum()}")
nc = np.array([r["base"]["ncomp"] for r in T2]); Nn = np.array([r["base"]["N"] for r in T2])
p(f"separate tree regions (4-components) vs detected trees, N>=2: regions < trees in {(nc<Nn).sum()} of {len(T2)}; regions > trees in {(nc>Nn).sum()}")
LP = np.array([r["base"]["LP"] for r in T1]); p(f"LP (largest tree patch / picture), N>=1: {q(LP)}")
g = np.array([r["base"]["gain1"] for r in T1])
br = np.array([r["base"]["bridges"] for r in T1])
p(f"one-pixel bridge: paintings with at least one background pixel touching two separate tree regions: {(br>0).sum()} of {len(T1)}")
p(f"largest exact one-pixel rise in LP (fraction of picture), N>=1: {q(g)}")
p(f"  share of paintings where one pixel can raise LP by >=0.01 / >=0.05 / >=0.10 of the picture: {(g>=0.01).sum()} / {(g>=0.05).sum()} / {(g>=0.10).sum()} of {len(T1)}")
rel = g / np.where(LP > 0, LP, np.nan)
p(f"  same rise relative to the current LP: {q(rel[~np.isnan(rel)])}; >=10% of LP in {(rel>=0.10).sum()}, >=50% in {(rel>=0.5).sum()}, >=100% in {(rel>=1).sum()}")
F = np.array([r["F"] for r in T1]); p(f"  theoretical ceiling 3/4+1/(4F): max over sample {np.max(0.75+0.25/F):.6f}; largest observed rise {g.max():.4f} (must be <= ceiling: {bool((g <= 0.75+0.25/F+1e-12).all())})")
p(f"  one pixel as a fraction of the picture: median {np.median(1/F):.3g}; observed rise / one-pixel fraction (Lipschitz-type ratio) median {np.median(g*F):.4g}, max {np.max(g*F):.4g}")
p("")
p("edits (each tree mask eroded or dilated by k pixels, four-neighbour cross), paintings with N>=1:")
for kind in ("erode", "dilate"):
    for k in (1, 2, 3):
        key = f"{kind}{k}"
        b = np.array([r["base"]["LP"] for r in T1]); e = np.array([r[key]["LP"] for r in T1])
        ch = np.array([r[key]["changed_frac"] for r in T1])
        relc = np.abs(e - b) / np.where(b > 0, b, np.nan)
        ratio = np.abs(e - b) / np.where(ch > 0, ch, np.nan)
        th = sum(r["base"]["tree_half"] != r[key]["tree_half"] for r in T1)
        dflip = sum((r["base"]["D"] is not None and r[key]["D"] is not None and (r["base"]["D"] >= 0.5) != (r[key]["D"] >= 0.5)) for r in T2)
        dnone = sum((r["base"]["D"] is None) != (r[key]["D"] is None) for r in T2)
        cflip = sum(((0.05 <= r["base"]["C"] <= 0.40) != (0.05 <= r[key]["C"] <= 0.40)) for r in T1)
        ncch = sum(r["base"]["ncomp"] != r[key]["ncomp"] for r in T1)
        p(f"  {key}: pixels changed median {np.nanmedian(ch):.4f} of picture; |dLP|/LP median {np.nanmedian(relc):.3f}, >=10% in {(relc>=0.1).sum()}, >=25% in {(relc>=0.25).sum()}, >=50% in {(relc>=0.5).sum()} of {len(T1)}; "
          f"|dLP|/(share of pixels changed) median {np.nanmedian(ratio):.3g}, max {np.nanmax(ratio):.3g}; region count changed in {ncch}; "
          f"D>=0.50 verdict flipped in {dflip} of {len(T2)} (D defined/undefined switch {dnone}); C-band verdict flipped in {cflip}; tree-half verdict flipped in {th} of {len(T1)}")
any_th = sum(any(r["base"]["tree_half"] != r[f"{kd}{k}"]["tree_half"] for kd in ("erode", "dilate") for k in (1, 2, 3)) for r in T1)
any_d = sum(any(r["base"]["D"] is not None and r[f"{kd}{k}"]["D"] is not None and (r["base"]["D"] >= 0.5) != (r[f"{kd}{k}"]["D"] >= 0.5) for kd in ("erode", "dilate") for k in (1, 2, 3)) for r in T2)
any_d1 = sum(any(r["base"]["D"] is not None and r[f"{kd}1"]["D"] is not None and (r["base"]["D"] >= 0.5) != (r[f"{kd}1"]["D"] >= 0.5) for kd in ("erode", "dilate")) for r in T2)
pos = sum(r["base"]["tree_half"] for r in T1)
p(f"  any 1-3 pixel edit flips the tree-half verdict: {any_th} of {len(T1)} (tree half positive at baseline in {pos})")
p(f"  any 1-3 pixel edit flips the D>=0.50 verdict: {any_d} of {len(T2)}; a 1-pixel edit alone: {any_d1} of {len(T2)}")
th = sum(r["base"]["tree_half"] != r["score05"]["tree_half"] for r in T1)
nd = sum(r["base"]["N"] != r["score05"]["N"] for r in T1)
p(f"detector threshold edit (drop trees scored below 0.5): N changed in {nd} of {len(T1)}; tree-half verdict flipped in {th}")
p("")
p("controls on real paintings with N>=2:")
cs = [r for r in T2 if "ctrl_pixshuffle" in r]
ncr = np.array([r["base"]["ncomp"] for r in cs]); ncs = np.array([r["ctrl_pixshuffle"]["ncomp"] for r in cs])
lpr = np.array([r["base"]["LP"] for r in cs]); lps = np.array([r["ctrl_pixshuffle"]["LP"] for r in cs])
csame = all(abs(r["ctrl_pixshuffle"]["C"] - r["base"]["C"]) < 1e-12 for r in cs)
p(f"  pixel shuffle (same C kept: {csame}): region count median real {np.median(ncr):.0f} vs shuffled {np.median(ncs):.0f}; LP median real {np.median(lpr):.4f} vs shuffled {np.median(lps):.4f}; shuffled LP below real in {(lps<lpr).sum()} of {len(cs)}")
dr = [(r["base"]["D"], r["ctrl_roll"]["D"]) for r in cs if r["base"]["D"] is not None and r["ctrl_roll"]["D"] is not None]
a = np.array(dr)
p(f"  random toroidal shift of each tree: D median real {np.median(a[:,0]):.3f} vs shifted {np.median(a[:,1]):.3f}; D>=0.50 real {(a[:,0]>=0.5).sum()} vs shifted {(a[:,1]>=0.5).sum()} of {len(a)}")
p("")
p("extra counts for statements in the paper:")
col = {}
for r in T1:
    col[r["collection"]] = col.get(r["collection"], 0) + 1
top = sorted(col.items(), key=lambda kv: -kv[1])[:3]
p(f"  collections of the {len(T1)} paintings with N>=1, three largest: " + "; ".join(f"{k} {v}" for k, v in top))
dv = lambda r, k: (r["base"]["D"] >= 0.5) != (r[k]["D"] >= 0.5)
e1 = {i for i, r in enumerate(T2) if dv(r, "erode1")}; d1 = {i for i, r in enumerate(T2) if dv(r, "dilate1")}
p(f"  one-pixel flips of D>=0.50: inward only {len(e1 - d1)}, outward only {len(d1 - e1)}, both {len(e1 & d1)}, either {len(e1 | d1)}")
big = F > 1e6
p(f"  one-pixel rise of at least 0.01 of the picture: {((g >= 0.01) & ~big).sum()} of {(~big).sum()} pictures of at most 1,000,000 pixels, "
  f"{((g >= 0.01) & big).sum()} of {big.sum()} larger pictures")
open(f"{out}/t1_summary.txt", "w").write("\n".join(L) + "\n")
print("\n".join(L))
