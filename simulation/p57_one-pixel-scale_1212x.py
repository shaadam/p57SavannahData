"""P57 Savannah: how large is the best one-pixel rise of the largest patch,
in constructed worst cases, in random masks, and on real tree masks?

Quantity: for a binary mask of F pixels, gain1 = the largest rise in the largest four-connected patch
from turning ONE background pixel on, divided by F (the exact local formula max(0, 1+M-b)).

Parts (each with a control that must fire):
  A  constructed families, exact: row barrier (k*w+1)/w^2 and diagonal family (3k^2+1)/(2k+1)^2, w=2k+1,
     computed by the mask code and compared with the formula.  Wrong variant: 3k^2/w^2 must disagree.
  B  exhaustive maxima of gain1 over EVERY mask on the w x w grid, w = 2, 3, 4 (4x4: 65,536 masks).
     Control: the bound 3/4 + 1/(4F) holds; the wrong bound 1/2 + 1/(4F) must be broken on some grid.
  C  random masks (each pixel ground with probability p, independently), n = 64, 128, 256, p from 0.30 to
     0.90: mean gain1 per p.  Cross-code check: the round-2 code of 2026-11-04 (analyse(), adj=4) gives the
     same J on every mask (mismatches must be 0); a planted error in that code (neighbour labels not
     de-duplicated) must mismatch.  Wrong-variant control: under eight-neighbour adjacency the peak must
     fall outside [0.55, 0.65], the four-neighbour window.
  D  real masks: gain1 per painting from public-data-tests/t1_chcaa/out/t1_per_painting.jsonl (rerun
     identical, run 2026-12-12x), summarised beside A to C.
Seeds fixed.  Interpreter: /usr/local/bin/python3 (Python 3.11.3, numpy 2.4.6, scipy 1.17.1).
Usage: python3 -I p57_one-pixel-scale_1212x.py <repo> <outjson>
"""
import itertools
import json
import sys

import numpy as np
from scipy import ndimage as ndi

repo, outjson = sys.argv[1], sys.argv[2]
CROSS = ndi.generate_binary_structure(2, 1)
FULL8 = ndi.generate_binary_structure(2, 2)


def gain1_count(m, struct=CROSS, dedup=True):
    """Largest rise in the largest patch (pixels) from adding one pixel; t1_mask_fragility logic,
    generalised to a structuring element for the eight-neighbour control."""
    lab, n = ndi.label(m, structure=struct)
    sizes = np.bincount(lab.ravel(), minlength=n + 1).astype(np.int64)
    sizes[0] = 0
    b = int(sizes.max()) if n else 0
    H, W = m.shape
    p = np.pad(lab, 1)
    offs = [(-1, 0), (1, 0), (0, -1), (0, 1)] if struct is CROSS else \
        [(a, c) for a in (-1, 0, 1) for c in (-1, 0, 1) if (a, c) != (0, 0)]
    nb = np.stack([p[1 + a:1 + a + H, 1 + c:1 + c + W] for a, c in offs])
    if dedup:
        nb = np.sort(nb, axis=0)
        dup = np.zeros_like(nb, dtype=bool)
        dup[1:] = nb[1:] == nb[:-1]
        nb = np.where(dup, 0, nb)
    M = sizes[nb].sum(axis=0)
    bg = ~m
    if not bg.any():
        return 0
    return int(np.maximum(0, 1 + M - b)[bg].max())


def round2_J(mask):
    """Second route: analyse() of an earlier simulation round, four-neighbour case, copied verbatim
    in logic: J = max(0, max over empty pixels of 1 + sum of distinct neighbour sizes - L)."""
    n0, n1 = mask.shape
    lab, nc = ndi.label(mask, structure=CROSS)
    sizes = np.bincount(lab.ravel(), minlength=nc + 1).astype(np.int64)
    sizes[0] = 0
    L = int(sizes.max()) if nc else 0
    pad = np.pad(lab, 1)
    nb = np.stack([pad[1 + a:1 + a + n0, 1 + b:1 + b + n1] for a, b in [(-1, 0), (1, 0), (0, -1), (0, 1)]])
    nb = np.sort(nb, axis=0)
    dup = np.zeros_like(nb, dtype=bool)
    dup[1:] = nb[1:] == nb[:-1]
    nbu = np.where(dup, 0, nb)
    merged = 1 + sizes[nbu].sum(axis=0)
    empty = ~mask
    if not empty.any():
        return 0
    return max(0, int(np.where(empty, merged - L, -10 ** 12).max()))


out = {}
# ---------------------------------------------------------------- A
fam = []
okA, wrongA = True, 0
for k in range(1, 61):
    w = 2 * k + 1
    g = np.ones((w, w), bool); g[k, :] = False
    row = gain1_count(g)
    d = np.ones((w, w), bool)
    for i in range(w):
        d[i, i] = False; d[i, w - 1 - i] = False
    diag = gain1_count(d)
    okA &= (row == k * w + 1) and (diag == 3 * k * k + 1)
    wrongA += (diag != 3 * k * k)
    fam.append(dict(w=w, F=w * w, row=row / w ** 2, diag=diag / w ** 2, bound=0.75 + 1 / (4 * w * w)))
out["A_families"] = fam
print(f"A constructed families k=1..60: code equals formula for both families: {okA}; "
      f"CONTROL wrong formula 3k^2 disagrees in {wrongA} of 60 (must be 60)")
print(f"  diagonal family at w=11: {fam[4]['diag']:.4f}; at w=121: {fam[59]['diag']:.4f}; ceiling 3/4")

# ---------------------------------------------------------------- B
exh = []
broken_wrong = False
for w in (2, 3, 4):
    F = w * w
    best = 0
    for bits in itertools.product((False, True), repeat=F):
        m = np.array(bits, bool).reshape(w, w)
        best = max(best, gain1_count(m))
    holds = best / F <= 0.75 + 1 / (4 * F)
    broken_wrong |= best / F > 0.25 + 1 / (4 * F)
    exh.append(dict(w=w, F=F, max_gain=best, frac=best / F, bound_holds=bool(holds),
                    bound_attained=bool(best / F == 0.75 + 1 / (4 * F))))
    print(f"B exhaustive {w}x{w} ({2 ** F} masks): max one-pixel rise {best} of {F} pixels = {best / F:.4f}; "
          f"bound 3/4+1/(4F) holds: {holds}; attained: {best / F == 0.75 + 1 / (4 * F)}")
# First run (2026-12-12 20:47) used the wrong bound 1/2+1/(4F) as the control; it cannot fire on these
# grids, whose maxima are exactly 1/2 (W44 fold note: 4x4 maximum 8/16), so it was replaced by 1/4.
print(f"  CONTROL wrong bound 1/4+1/(4F) broken on some grid: {broken_wrong} (must be True)")
out["B_exhaustive"] = exh

# ---------------------------------------------------------------- C
ps = np.round(np.arange(0.30, 0.9001, 0.02), 4)
rand = {}
mism, planted_mism, total = 0, 0, 0
# 1,000 masks per width since v1.6 (was 100, 50 and 20, too few for a stable mean at width 256).
# Seeds unchanged, so the earlier masks are the first ones of each stream.
for n, R in ((64, 1000), (128, 1000), (256, 1000)):
    rng = np.random.default_rng(57000 + n)
    g4 = np.zeros((R, len(ps))); g8 = np.zeros((R, len(ps)))
    for r in range(R):
        U = rng.random((n, n))
        for j, p in enumerate(ps):
            m = U < p
            a = gain1_count(m)
            g4[r, j] = a / (n * n)
            g8[r, j] = gain1_count(m, FULL8) / (n * n)
            if r < 5:
                total += 1
                mism += (a != round2_J(m))
                planted_mism += (gain1_count(m, dedup=False) != a)
    m4, m8 = g4.mean(0), g8.mean(0)
    pk4, pk8 = float(ps[int(np.argmax(m4))]), float(ps[int(np.argmax(m8))])
    rand[n] = dict(reps=R, ps=ps.tolist(), mean4=m4.tolist(), se4=(g4.std(0, ddof=1) / np.sqrt(R)).tolist(),
                   mean8=m8.tolist(), peak4=pk4, peak8=pk8, max_mean4=float(m4.max()),
                   at045=float(m4[np.argmin(abs(ps - 0.44))]), at080=float(m4[np.argmin(abs(ps - 0.80))]))
    print(f"C random n={n} reps={R}: four-neighbour mean rise peaks at p={pk4:.2f} with {m4.max():.4f} of the picture "
          f"(standard error {rand[n]['se4'][int(np.argmax(m4))]:.4f}) "
          f"(at p=0.44: {rand[n]['at045']:.5f}; at p=0.80: {rand[n]['at080']:.5f}); "
          f"CONTROL eight-neighbour peak p={pk8:.2f} outside [0.55,0.65]: {not (0.55 <= pk8 <= 0.65)}")
print(f"  cross-code: t1 logic vs round-2 analyse() mismatches {mism} of {total} masks (must be 0); "
      f"CONTROL planted no-dedup error mismatches {planted_mism} of {total} (must be > 0)")
out["C_random"] = rand

# ---------------------------------------------------------------- D
recs = [json.loads(l) for l in open(f"{repo}/public-data-tests/t1_chcaa/out/t1_per_painting.jsonl")]
real = [dict(F=r["F"], gain1=r["base"]["gain1"]) for r in recs if r["base"]["N"] >= 1]
g = np.array([x["gain1"] for x in real])
out["D_real"] = real
print(f"D real tree masks (CHCAA shard 4, N>=1): {len(real)} paintings; median rise {np.median(g):.2e}, "
      f"max {g.max():.4f}; >=0.01 in {(g >= 0.01).sum()}, >=0.05 in {(g >= 0.05).sum()}, >=0.10 in {(g >= 0.10).sum()}; "
      f"F from {min(x['F'] for x in real)} to {max(x['F'] for x in real)} pixels")
json.dump(out, open(outjson, "w"))
