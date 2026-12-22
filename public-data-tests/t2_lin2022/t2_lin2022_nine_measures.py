"""Rank correlation of every patch measure in the Lin et al. (2022) deposit with its beauty scores, corrected for nine.

Reads SBE.xlsx and data.xlsx (addresses and hashes in t2_provenance.tsv). The nine measures are the article's patch
measures: coniferous (AP), broad-leaved (BP), shrub (SP) and grass (GP) share, color patch density (PD), color landscape
shape index (LSI), cohesion (COHESION), Shannon diversity (SHDI) and number of colors (NC). TREE is AP plus BP.

Statistic: Spearman rank correlation within each season, averaged over the four seasons. Shuffle: the four scores of a
site move together (29 sites; 200,000 shuffles, seed 571222). "alone" is the two-sided p value of one measure;
"corrected" compares each correlation with the largest of the nine, in absolute value, in every shuffle.
Controls: grass, tree share and cohesion must give the values t2_lin2022_descriptive.py prints; noise in place of one
measure must not be significant; a score built from the grass share must be found.
These correlations were not planned as a test of a preference.
Usage: python3 t2_lin2022_nine_measures.py <folder with SBE.xlsx and data.xlsx>
"""
import sys

import numpy as np
import openpyxl
from scipy.stats import rankdata

src = sys.argv[1]
NINE = ["AP", "BP", "SP", "GP", "PD", "LSI", "COHESION", "SHDI", "NC"]
SEASONS = "cxqd"


def sheet(name):
    rows = list(openpyxl.load_workbook(f"{src}/{name}", data_only=True).worksheets[0].iter_rows(values_only=True))
    return rows[0], [r for r in rows[1:] if r[0] is not None]


_, sb = sheet("SBE.xlsx")
head, dt = sheet("data.xlsx")
score = {str(r[0]): float(r[2]) for r in sb}
data = {str(r[0]): dict(zip(head, r)) for r in dt}
for r in data.values():
    r["TREE"] = float(r["AP"]) + float(r["BP"])
sites = sorted({int(k[:-1]) for k in data})


def ranks(value):
    """Centered unit-length ranks, one column per season, one row per site."""
    m = np.array([[float(value(f"{s}{q}")) for q in SEASONS] for s in sites])
    r = np.apply_along_axis(rankdata, 0, m)
    r = r - r.mean(0)
    size = np.sqrt((r ** 2).sum(0))
    return r / np.where(size > 0, size, np.inf)


def shuffle_p(X, y, reps, seed):
    """X: measures x sites x seasons, the first nine form the family. Returns correlations, p alone, p corrected."""
    pair = np.einsum("mis,js->mij", X, y) / y.shape[1]
    rho = np.einsum("mii->m", pair)
    rng = np.random.default_rng(seed)
    n = y.shape[0]
    alone, corrected = np.zeros(len(X)), np.zeros(len(X))
    for start in range(0, reps, 10000):
        order = np.argsort(rng.random((min(10000, reps - start), n)), axis=1)
        r = np.abs(pair[:, np.arange(n), order].sum(2))
        alone += (r >= np.abs(rho)[:, None] - 1e-12).sum(1)
        corrected += (r[:9].max(0) >= np.abs(rho)[:, None] - 1e-12).sum(1)
    return rho, (alone + 1) / (reps + 1), (corrected + 1) / (reps + 1)


names = NINE + ["TREE"]
X = np.stack([ranks(lambda k, m=m: data[k][m]) for m in names])
y = ranks(lambda k: score[k])
rho, p1, p9 = shuffle_p(X, y, 200000, 571222)
print(f"sites {len(sites)}, photographs {len(data)}, whole-site shuffles 200,000")
print("measure    mean rho  alone   corrected for nine")
for i in sorted(range(9), key=lambda i: -abs(rho[i])):
    print(f"  {names[i]:9s} {rho[i]:+.3f}   {p1[i]:.3f}   {p9[i]:.3f}")
print(f"  {'TREE':9s} {rho[9]:+.3f}   {p1[9]:.3f}   (a sum of two of the nine, not in the family)")
c1 = [round(float(rho[names.index(m)]), 3) for m in ("GP", "TREE", "COHESION")] == [0.236, -0.046, -0.217]
rng = np.random.default_rng(9)
noise = {k: rng.normal() for k in data}
planted = {k: float(data[k]["GP"]) + rng.normal(0, 5) for k in data}
Xn = X.copy()
Xn[0] = ranks(lambda k: noise[k])
pn = shuffle_p(Xn, y, 20000, 1)[2][0]
pg = shuffle_p(X, ranks(lambda k: planted[k]), 20000, 2)[2][names.index("GP")]
print(f"CONTROL grass, tree share and cohesion equal the captured 0.236, -0.046, -0.217: {c1}")
print(f"CONTROL noise in place of one measure, corrected p {pn:.3f}, above 0.05: {pn > 0.05}")
print(f"CONTROL score built from the grass share, corrected p {pg:.4f}, below 0.01: {pg < 0.01}")
print("VERDICT: all controls held:", bool(c1 and pn > 0.05 and pg < 0.01))
sys.exit(0 if c1 and pn > 0.05 and pg < 0.01 else 1)
