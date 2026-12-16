"""P57 Savannah: verdict flips on CHCAA tree masks by edit size, for the flips-by-edit-size figure.

Reads public-data-tests/t1_chcaa/out/t1_per_painting.jsonl (500 paintings of CHCAA shard 4, seed 57; rerun
identical in run 2026-12-12x) and counts, for k = 1, 2, 3 pixels, the paintings in which eroding OR dilating
every tree mask by k pixels flips each verdict of the tree half of the legacy rule:
  crowns apart  D >= 0.50          (paintings with N >= 2)
  crown cover   0.05 <= C <= 0.40  (paintings with N >= 1)
  tree count    N >= 3             (paintings with N >= 1)
  tree half     all three together (paintings with N >= 1)
Cross-check (must agree): the per-kind counts equal those printed by t1_summarise.py in t1_summary.txt.
Wrong-variant control (must disagree): counting D flips over all 500 paintings, with undefined D read as 0,
gives a different denominator.
Usage: python3 -I p57_chcaa-flips_1212x.py <repo> <outjson>
"""
import json
import re
import sys

repo, outjson = sys.argv[1], sys.argv[2]
base = f"{repo}/public-data-tests/t1_chcaa/out"
recs = [json.loads(l) for l in open(f"{base}/t1_per_painting.jsonl")]
t1 = [r for r in recs if r["base"]["N"] >= 1]
t2 = [r for r in recs if r["base"]["N"] >= 2]


def dv(s):
    return None if s.get("D") is None else s["D"] >= 0.50


def cv(s):
    return 0.05 <= s["C"] <= 0.40


def nv(s):
    return s["N"] >= 3


def hv(s):
    return bool(s["tree_half"])


res = {"n_D": len(t2), "n_tree": len(t1)}
per_kind = {}
for name, f, pool in (("D", dv, t2), ("C", cv, t1), ("N", nv, t1), ("half", hv, t1)):
    for k in (1, 2, 3):
        e = [r for r in pool if f(r[f"erode{k}"]) != f(r["base"])]
        d = [r for r in pool if f(r[f"dilate{k}"]) != f(r["base"])]
        u = {r["filename"] for r in e} | {r["filename"] for r in d}
        res[f"{name}{k}"] = len(u)
        per_kind[f"{name}_erode{k}"] = len(e); per_kind[f"{name}_dilate{k}"] = len(d)
    anyk = {r["filename"] for r in pool for k in (1, 2, 3) for kind in ("erode", "dilate")
            if f(r[f"{kind}{k}"]) != f(r["base"])}
    res[f"{name}_any"] = len(anyk)
res["half_base_positive"] = sum(hv(r["base"]) for r in t1)
for key in ("D1", "D2", "D3", "D_any", "C1", "C2", "C3", "N1", "N2", "N3", "half1", "half2", "half3", "half_any"):
    den = res["n_D"] if key.startswith("D") else res["n_tree"]
    print(f"{key}: {res[key]} of {den} ({100 * res[key] / den:.0f} percent)")
print("tree half positive at baseline:", res["half_base_positive"], "of", res["n_tree"])

summ = open(f"{base}/t1_summary.txt").read()
agree = True
for kind in ("erode1", "erode2", "erode3", "dilate1", "dilate2", "dilate3"):
    line = [l for l in summ.splitlines() if l.strip().startswith(kind + ":")][0]
    dflip = int(re.search(r"D>=0.50 verdict flipped in (\d+) of", line).group(1))
    cflip = int(re.search(r"C-band verdict flipped in (\d+)", line).group(1))
    hflip = int(re.search(r"tree-half verdict flipped in (\d+) of", line).group(1))
    ok = (dflip, cflip, hflip) == (per_kind[f"D_{kind}"], per_kind[f"C_{kind}"], per_kind[f"half_{kind}"])
    agree &= ok
    print(f"  cross-check {kind}: summary D {dflip} C {cflip} half {hflip}; recount "
          f"{per_kind[f'D_{kind}']} {per_kind[f'C_{kind}']} {per_kind[f'half_{kind}']}: {ok}")
print("CROSS-CHECK all six edit kinds agree with t1_summary.txt:", agree)
def d0(s):
    return (s.get("D") or 0) >= 0.5


# first version (2026-12-12 20:5x) chained comparisons without parentheses and counted 206; fixed here
wrong = sum((d0(r["erode1"]) != d0(r["base"])) or (d0(r["dilate1"]) != d0(r["base"])) for r in recs)
print(f"CONTROL wrong denominator (all {len(recs)} paintings, undefined D as 0): {wrong} flips over {len(recs)}; "
      f"differs from 90 of 279 as a share: {abs(wrong / len(recs) - res['D1'] / res['n_D']) > 0.01}")
res["per_kind"] = per_kind
json.dump(res, open(outjson, "w"), indent=1)
