"""P57 Savannah public-data test 1 (run 2026-12-10zi job t57).

How do the paper's mask statistics behave on real tree masks?  Data: CHCAA chcaa/CHR_detection_trees
(Hugging Face, CC-BY-4.0 masks), one shard (data/train-00004-of-00006.parquet, 788 paintings), a seeded
random sample of 500 of those rows.  The masks are SAM3 machine detections of whole trees, not coder crown
masks, and there is no ground or sky class, so only the tree half of the legacy rule and the largest-patch
statistic (the one-pixel bound applies to any binary mask under four-neighbour adjacency) can be read here.

Per painting:
  F                picture area in pixels (whole image; no frame-cropping rule is applied: stated limit)
  C                tree-mask union area / F (the paper's crown fraction C, read on whole-tree masks)
  N                detected instances (the paper's N needs crown and stem evidence; here a detector count)
  ncomp            four-connected components of the union mask ("separate tree regions")
  D                share of instances whose mask neither overlaps nor four-touches any other instance (N>=2)
  LP               largest four-connected component of the union / F (same statistic as O_visible, on trees)
  gain1            largest exact rise in LP from turning ONE background pixel to tree:
                   max over pixels of max(0, 1+M-b)/F (the exact one-pixel formula), bound 3/4+1/(4F)
  edits            each instance eroded or dilated by k=1,2,3 pixels (cross structuring element); verdicts recomputed
  tree half        N>=3, 0.05<=C<=0.40, D>=0.50 (legacy thresholds; investigator-chosen, not validated)

Controls (each must fire, see main()):
  synthetic masks with known answers (the 11 by 11 bridge 56/121, the diagonal family (3k^2+1)/(2k+1)^2,
  three-disc D values 1, 1/3, 0); a pixel-shuffled union (same C, no spatial structure) and a
  roll-shuffled arrangement (each instance moved by a random toroidal shift) that must change the statistics.

Usage: python -I t1_mask_fragility.py <parquet> <outdir> [n_sample] [seed]
"""
import io
import zlib
import json
import sys
from multiprocessing import Pool

import numpy as np
import pyarrow.parquet as pq
from scipy import ndimage as ndi

CROSS = ndi.generate_binary_structure(2, 1)  # four-neighbour adjacency


def label4(m):
    lab, n = ndi.label(m, structure=CROSS)
    sizes = np.bincount(lab.ravel(), minlength=n + 1).astype(np.int64)
    sizes[0] = 0
    return lab, n, sizes


def max_one_pixel_gain(m):
    """Exact largest rise in the largest-patch pixel count from adding one pixel (the exact one-pixel formula max(0,1+M-b))."""
    lab, n, sizes = label4(m)
    b = int(sizes.max()) if n else 0
    p = np.pad(lab, 1)
    nb = [p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]
    s = [sizes[x] for x in nb]
    M = s[0].copy()
    M += s[1] * (nb[1] != nb[0])
    M += s[2] * (nb[2] != nb[0]) * (nb[2] != nb[1])
    M += s[3] * (nb[3] != nb[0]) * (nb[3] != nb[1]) * (nb[3] != nb[2])
    bg = ~m
    if not bg.any():
        return 0, 0
    gain = np.maximum(0, 1 + M - b)[bg]
    # bridging pixels: background pixels touching at least two distinct components
    nd = (nb[0] > 0).astype(int)
    nd += ((nb[1] > 0) & (nb[1] != nb[0]))
    nd += ((nb[2] > 0) & (nb[2] != nb[0]) & (nb[2] != nb[1]))
    nd += ((nb[3] > 0) & (nb[3] != nb[0]) & (nb[3] != nb[1]) & (nb[3] != nb[2]))
    return int(gain.max()), int((nd[bg] >= 2).sum())


def touching_D(masks):
    """D = share of instances separated from every other by a visible gap (no overlap, no 4-contact)."""
    n = len(masks)
    if n < 2:
        return None
    boxes = []
    for m in masks:
        r = np.flatnonzero(m.any(1)); c = np.flatnonzero(m.any(0))
        boxes.append(None if r.size == 0 else (r[0], r[-1], c[0], c[-1]))
    touch = np.zeros(n, bool)
    H, W = masks[0].shape
    for i in range(n):
        if boxes[i] is None:
            continue
        r0, r1, c0, c1 = boxes[i]
        R0, R1, C0, C1 = max(r0 - 1, 0), min(r1 + 2, H), max(c0 - 1, 0), min(c1 + 2, W)
        di = ndi.binary_dilation(masks[i][R0:R1, C0:C1], structure=CROSS)
        for j in range(i + 1, n):
            if boxes[j] is None:
                continue
            a0, a1, b0, b1 = boxes[j]
            if a0 > r1 + 1 or a1 < r0 - 1 or b0 > c1 + 1 or b1 < c0 - 1:
                continue
            if (di & masks[j][R0:R1, C0:C1]).any():
                touch[i] = touch[j] = True
    valid = [b is not None for b in boxes]
    nv = sum(valid)
    if nv < 2:
        return None
    return float(((~touch) & np.array(valid)).sum() / nv)


def edit(masks, k, kind):
    if k == 0:
        return masks
    f = ndi.binary_erosion if kind == "erode" else ndi.binary_dilation
    return [f(m, structure=CROSS, iterations=k) for m in masks]


def stats(masks, F, with_gain=True):
    if len(masks) == 0:
        return dict(C=0.0, N=0, ncomp=0, D=None, LP=0.0, gain1=None, bridges=None, mergedLP=False)
    u = np.logical_or.reduce(masks)
    lab, n, sizes = label4(u)
    nonempty = sum(bool(m.any()) for m in masks)
    out = dict(C=float(u.sum() / F), N=int(nonempty), ncomp=int(n), D=touching_D(masks),
               LP=float(sizes.max() / F) if n else 0.0)
    if with_gain:
        g, nbr = max_one_pixel_gain(u)
        out.update(gain1=g / F, bridges=nbr)
    return out


def tree_half(s):
    """Legacy tree components: N>=3, 0.05<=C<=0.40, D>=0.50.  Returns 1/0."""
    ok = s["N"] >= 3 and 0.05 <= s["C"] <= 0.40 and s["D"] is not None and s["D"] >= 0.5
    return int(ok)


def analyse(row):
    m = np.load(io.BytesIO(row["mask"]))["masks"][:, 0].astype(bool)
    H, W = m.shape[1:] if m.ndim == 3 and m.shape[0] else (row["original_height"], row["original_width"])
    F = H * W
    masks = [x for x in m]
    scores = json.loads(row["scores"]) if row["scores"] else []
    rec = dict(filename=row["filename"], collection=row["collection"], H=int(H), W=int(W), F=int(F),
               shape_matches=bool((H, W) == (row["original_height"], row["original_width"])),
               count=int(row["count"]))
    base = stats(masks, F)
    rec["base"] = base
    rec["base"]["tree_half"] = tree_half(base)
    u0 = np.logical_or.reduce(masks) if masks else np.zeros((H, W), bool)
    for kind in ("erode", "dilate"):
        for k in (1, 2, 3):
            em = edit(masks, k, kind)
            s = stats(em, F, with_gain=False)
            ue = np.logical_or.reduce(em) if em else u0
            s["changed_frac"] = float((ue ^ u0).sum() / F)
            s["tree_half"] = tree_half(s)
            rec[f"{kind}{k}"] = s
    # detector-threshold edit: drop instances scored below 0.5 (a stand-in for coder disagreement on weak trees)
    keep = [mm for mm, sc in zip(masks, scores) if sc >= 0.5] if len(scores) == len(masks) else masks
    s = stats(keep, F, with_gain=False); s["tree_half"] = tree_half(s); rec["score05"] = s
    # controls on real paintings with at least two trees
    if len(masks) >= 2:
        rng = np.random.default_rng(zlib.crc32(row["filename"].encode()))
        flat = u0.ravel().copy(); rng.shuffle(flat)
        lab, n, sizes = label4(flat.reshape(H, W))
        rec["ctrl_pixshuffle"] = dict(C=float(flat.sum() / F), ncomp=int(n), LP=float(sizes.max() / F) if n else 0.0)
        rolled = [np.roll(np.roll(mm, rng.integers(H), 0), rng.integers(W), 1) for mm in masks]
        rec["ctrl_roll"] = dict(D=touching_D(rolled))
    return rec


def synthetic_controls():
    res = {}
    # the 11 by 11 bridge, w=11: central-row barrier; one pixel raises LP by 56/121
    w = 11; g = np.ones((w, w), bool); g[5, :] = False
    gain, _ = max_one_pixel_gain(g)
    res["fig2_gain"] = (gain, 56, gain == 56)
    # the diagonal family k=5, width 11: four triangles of k^2 pixels; gain 3k^2+1 = 76
    k = 5; w = 2 * k + 1; g = np.ones((w, w), bool)
    for i in range(w):
        g[i, i] = False; g[i, w - 1 - i] = False
    lab, n, sizes = label4(g)
    gain, _ = max_one_pixel_gain(g)
    res["diag_components"] = (n, 4, n == 4)
    res["diag_gain"] = (gain, 3 * k * k + 1, gain == 3 * k * k + 1)
    # wrong-variant control: eight-neighbour labelling must NOT give four components on the diagonal family
    lab8, n8 = ndi.label(g, structure=np.ones((3, 3), bool))
    res["diag_8nbr_differs"] = (n8, "not 4", n8 != 4)
    # three discs: apart -> D=1; one touching pair -> D=1/3; all touching chain -> D=0
    def disc(cx, cy, r, H=60, W=120):
        y, x = np.ogrid[:H, :W]
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    apart = [disc(20, 30, 8), disc(60, 30, 8), disc(100, 30, 8)]
    pair = [disc(20, 30, 8), disc(37, 30, 8), disc(100, 30, 8)]     # centres 17 apart, r=8: 4-touch
    chain = [disc(20, 30, 8), disc(37, 30, 8), disc(54, 30, 8)]
    res["D_apart"] = (touching_D(apart), 1.0, touching_D(apart) == 1.0)
    res["D_pair"] = (touching_D(pair), 1 / 3, abs(touching_D(pair) - 1 / 3) < 1e-12)
    res["D_chain"] = (touching_D(chain), 0.0, touching_D(chain) == 0.0)
    # gap of exactly one pixel must count as apart (centres 18 apart -> one blank column between)
    gap = [disc(20, 30, 8), disc(38, 30, 8), disc(100, 30, 8)]
    res["D_onepixel_gap"] = (touching_D(gap), 1.0, touching_D(gap) == 1.0)
    # solid disc: one-pixel addition can add at most one pixel (d<=1)
    gain, _ = max_one_pixel_gain(disc(60, 30, 20))
    res["solid_disc_gain"] = (gain, 1, gain == 1)
    return res


def main():
    path, outdir = sys.argv[1], sys.argv[2]
    n_sample = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 57
    syn = synthetic_controls()
    json.dump({k: [str(x) for x in v] for k, v in syn.items()}, open(f"{outdir}/t1_synthetic_controls.json", "w"), indent=1)
    if not all(v[2] for v in syn.values()):
        print("SYNTHETIC CONTROL FAILED", syn); sys.exit(2)
    print("synthetic controls: all", len(syn), "pass")
    pf = pq.ParquetFile(path)
    N = pf.metadata.num_rows
    idx = np.sort(np.random.default_rng(seed).choice(N, size=min(n_sample, N), replace=False))
    cols = ["filename", "collection", "scores", "count", "mask", "original_height", "original_width"]
    rows = pf.read(columns=cols).take(idx).to_pylist()
    with Pool(3) as pool:
        recs = pool.map(analyse, rows, chunksize=4)
    with open(f"{outdir}/t1_per_painting.jsonl", "w") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")
    print("rows analysed", len(recs), "of", N, "in shard; withheld in shard", N - len(recs))


if __name__ == "__main__":
    main()
