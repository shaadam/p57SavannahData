"""P57 test 1b: does the adjacency convention or the resolution move the largest-patch statistic on real tree masks?
Same 500-painting sample as t1 (seed 57).  Per painting with N>=1: LP under four-neighbour (LP4) and
eight-neighbour (LP8) adjacency, region counts under each, and LP4 at half resolution (every second pixel).
Control: on the A.1 diagonal family (k=5) LP8/LP4 must be 100/25 (eight-neighbour joins the four triangles of
k^2=25 through their corner contacts, without the barrier centre; the first run expected 101 and the control stopped it);
on a solid disc LP8 must equal LP4.
Usage: python -I t1b_convention.py <parquet> <outdir> [n_sample] [seed]
"""
import io
import json
import sys
from multiprocessing import Pool

import numpy as np
import pyarrow.parquet as pq
from scipy import ndimage as ndi

S4 = ndi.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)


def lp(m, s):
    lab, n = ndi.label(m, structure=s)
    if n == 0:
        return 0, 0
    sz = np.bincount(lab.ravel())[1:]
    return int(sz.max()), int(n)


def one(row):
    m = np.load(io.BytesIO(row["mask"]))["masks"]
    if m.shape[0] == 0:
        return None
    u = m[:, 0].any(0)
    F = u.size
    a4, n4 = lp(u, S4)
    a8, n8 = lp(u, S8)
    h = u[::2, ::2]
    ah, nh = lp(h, S4)
    return dict(filename=row["filename"], LP4=a4 / F, LP8=a8 / F, n4=n4, n8=n8, LP4_half=ah / h.size, n4_half=nh)


def main():
    path, out = sys.argv[1], sys.argv[2]
    n_sample = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 57
    k = 5; w = 11; g = np.ones((w, w), bool)
    for i in range(w):
        g[i, i] = False; g[i, w - 1 - i] = False
    c1 = (lp(g, S8)[0], lp(g, S4)[0]) == (4 * k * k, k * k)
    y, x = np.ogrid[:60, :60]; d = (x - 30) ** 2 + (y - 30) ** 2 <= 400
    c2 = lp(d, S8)[0] == lp(d, S4)[0]
    print("controls: diagonal family 8 vs 4 =", lp(g, S8)[0], lp(g, S4)[0], c1, "; disc equal", c2)
    if not (c1 and c2):
        sys.exit(2)
    pf = pq.ParquetFile(path)
    N = pf.metadata.num_rows
    idx = np.sort(np.random.default_rng(seed).choice(N, size=min(n_sample, N), replace=False))
    rows = pf.read(columns=["filename", "mask"]).take(idx).to_pylist()
    with Pool(3) as pool:
        recs = [r for r in pool.map(one, rows, chunksize=4) if r]
    json.dump(recs, open(f"{out}/t1b_convention.json", "w"))
    a = lambda k: np.array([r[k] for r in recs])
    L4, L8, Lh = a("LP4"), a("LP8"), a("LP4_half")
    rel8 = (L8 - L4) / L4
    relh = np.abs(Lh - L4) / L4
    lines = [f"paintings with N>=1: {len(recs)}",
             f"region count, four- vs eight-neighbour: median {np.median(a('n4')):.0f} vs {np.median(a('n8')):.0f}; fewer regions under eight in {(a('n8') < a('n4')).sum()}",
             f"LP8 above LP4 in {(L8 > L4).sum()}; by >=10% of LP4 in {(rel8 >= 0.1).sum()}, >=50% in {(rel8 >= 0.5).sum()}; largest LP8-LP4 {np.max(L8 - L4):.4f} of the picture",
             f"half resolution: |LP4_half-LP4|/LP4 median {np.median(relh):.3f}; >=10% in {(relh >= 0.1).sum()}, >=50% in {(relh >= 0.5).sum()}; region count changes in {(a('n4_half') != a('n4')).sum()}"]
    open(f"{out}/t1b_summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
