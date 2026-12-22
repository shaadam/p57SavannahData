"""P57 Savannah public-data test 2: descriptive read of the Lin et al. (2022) OSF deposit.

Source: Lin et al. (2022), "Research on cognitive evaluation of forest color based on visual behavior experiments
and landscape preference", PLoS ONE, doi 10.1371/journal.pone.0276677 (CC BY article).  Deposit: OSF node 2jth3,
private node opened through the view-only link printed in the article's Data Availability statement
(https://osf.io/2jth3/?view_only=0a43d3eefa2741adb5066fa5a5bbc7b1); no licence set on the node.  Files
SBE.xlsx (sha256 28bbf488...) and data.xlsx (sha256 d1039761...) are read from a scratch folder, not committed.

What is in it: 116 rows = 29 sample points x 4 seasons (row id like '1c': point 1, season letter c/x/q/d =
spring/summer/autumn/winter by pinyin initial; column 样地 is the season index 1-4).  SBE.xlsx: scenic beauty
estimate per photo (Daniel's standardisation of -3..+3 ratings).  data.xlsx: eye-tracking per photo, 16 hue
shares H1-H16, and Fragstats patch indices on a hand-sketched patch map of the forest slope: AP coniferous,
BP broad-leaved, SP shrub, GP grass proportion (percent), PD, LSI, COHESION, SHDI, NC.

Checks:
  known-answer control: the article reports the SBE range -41.28 to 242.91 and mean 107.39 over all photos;
    the deposit must reproduce both (two decimals), else the join or file is wrong.
  denominator: AP+BP+SP+GP per photo; a sum near 100 means each share is of the mapped vegetation area, not of the
    whole picture (the distinction of P57 Proposition 3).
  descriptive association: Spearman rho of SBE with GP, with tree share AP+BP, and with COHESION over all 116
    photos (season differences included) and the season-stratified mean of within-season rhos, with a permutation
    p (5,000 shuffles of SBE within season).  The first version shuffled within season but tested the pooled rho;
    for COHESION its control did not centre on zero (season confound), so the stratified statistic replaced it.
  negative control: the stratified statistic on SBE shuffled within season must centre on zero (|mean rho| < 0.02).
  whole-site shuffle: the same 29 sites are photographed in every season, so the shuffle within seasons treats the
    four photographs of a site as unrelated.  The second p moves the four scores of a site together (5,000 shuffles
    of the 29 sites, own random stream).  Positive control: a score built from the grass share must give p < 0.01.
These correlations were not planned as a test of a preference; the paper reports them and draws no preference claim.
Usage: python -I t2_lin2022_descriptive.py <folder with SBE.xlsx and data.xlsx> <outdir>
"""
import sys

import numpy as np
import openpyxl
from scipy.stats import spearmanr

src, out = sys.argv[1], sys.argv[2]


def sheet(name):
    ws = openpyxl.load_workbook(f"{src}/{name}", data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    return rows[0], rows[1:]


h1, sb = sheet("SBE.xlsx")
h2, dt = sheet("data.xlsx")
sbe = {r[0]: float(r[2]) for r in sb if r[0] is not None}
col = {h: i for i, h in enumerate(h2)}
rows = [r for r in dt if r[0] is not None]
ids = [r[0] for r in rows]
L = []
p = L.append
p(f"rows: SBE.xlsx {len(sbe)}, data.xlsx {len(rows)}; ids joined {sum(i in sbe for i in ids)}; ids in data.xlsx unmatched {[i for i in ids if i not in sbe]}")
ids = [i for i in ids if i in sbe]
rows = [r for r in rows if r[0] in sbe]
y = np.array([sbe[i] for i in ids])
season = np.array([str(i)[-1] for i in ids])
p(f"seasons (letter: count): {dict(zip(*np.unique(season, return_counts=True)))}")
ok_range = (round(y.min(), 2), round(y.max(), 2)) == (-41.28, 242.91)
ok_mean = round(y.mean(), 2) == 107.39
p(f"KNOWN-ANSWER CONTROL: SBE min {y.min():.2f}, max {y.max():.2f}, mean {y.mean():.2f}; article -41.28, 242.91, 107.39 -> range match {ok_range}, mean match {ok_mean}")
for s in "cxqd":
    p(f"  season {s}: SBE mean {y[season == s].mean():.2f}")
g = lambda k: np.array([float(r[col[k]]) for r in rows])
AP, BP, SP, GP, COH = g("AP"), g("BP"), g("SP"), g("GP"), g("COHESION")
tot = AP + BP + SP + GP
p(f"AP+BP+SP+GP per photo: min {tot.min():.2f}, median {np.median(tot):.2f}, max {tot.max():.2f} (percent); within 0.5 of 100 in {(np.abs(tot-100)<=0.5).sum()} of {len(tot)}; below 95 in {(tot<95).sum()} {[i for i,t in zip(ids,tot) if t<95]}")
p(f"GP (grass share): zero in {(GP == 0).sum()} of {len(GP)}; median {np.median(GP):.2f}; max {GP.max():.2f}; GP>=50 in {(GP >= 50).sum()}")
p(f"tree share AP+BP: median {np.median(AP + BP):.2f}, min {(AP + BP).min():.2f}")
rng = np.random.default_rng(57)


def strat_rho(x, yv):
    """Season-stratified statistic: mean of the four within-season Spearman rhos (seasons with constant x skipped)."""
    rs = [spearmanr(x[season == s], yv[season == s]).statistic for s in "cxqd" if np.ptp(x[season == s]) > 0]
    return float(np.mean(rs)), len(rs)


def perm(x, yv, n=5000):
    r0, k = strat_rho(x, yv)
    null = np.empty(n)
    for b in range(n):
        ys = yv.copy()
        for s in "cxqd":
            m = season == s
            ys[m] = rng.permutation(ys[m])
        null[b] = strat_rho(x, ys)[0]
    return r0, k, float((np.abs(null) >= abs(r0)).mean()), float(null.mean())


for name, x in (("GP", GP), ("AP+BP", AP + BP), ("COHESION", COH)):
    if np.ptp(x) == 0:
        p(f"{name}: constant, no association computable"); continue
    ra = spearmanr(x, y).statistic
    r0, k, pv, nm = perm(x, y)
    p(f"{name}: Spearman rho with SBE over all 116 photos {ra:+.3f} (season differences included); season-stratified mean rho {r0:+.3f} over {k} seasons, "
      f"permutation p {pv:.3f} (5,000 within-season shuffles); NEGATIVE CONTROL: mean stratified rho of shuffled SBE {nm:+.4f} (fires if |mean| < 0.02: {abs(nm) < 0.02})")
    for s in "cxqd":
        m = season == s
        if np.ptp(x[m]) > 0:
            p(f"    season {s}: rho {spearmanr(x[m], y[m]).statistic:+.3f} (n={m.sum()})")
p("")
p("whole-site shuffle (the four scores of a site move together; 5,000 shuffles of 29 sites):")
rng2 = np.random.default_rng(5757)
sites = sorted({int(str(i)[:-1]) for i in ids})
at = {str(i): k for k, i in enumerate(ids)}
idx = np.array([[at[f"{s}{q}"] for q in "cxqd"] for s in sites])


def site_perm(x, yv, n=5000):
    r0 = strat_rho(x, yv)[0]
    null = np.empty(n)
    for b in range(n):
        ys = yv.copy()
        ys[idx] = yv[idx[rng2.permutation(len(sites))]]
        null[b] = strat_rho(x, ys)[0]
    return r0, float((np.abs(null) >= abs(r0) - 1e-12).mean())


for name, x in (("GP", GP), ("AP+BP", AP + BP), ("COHESION", COH)):
    r0, pv = site_perm(x, y)
    p(f"  {name}: season-stratified mean rho {r0:+.3f}, permutation p {pv:.3f}")
r0, pv = site_perm(GP, GP + np.random.default_rng(1).normal(0, 5, len(GP)))
p(f"  POSITIVE CONTROL, score built from GP plus noise: mean rho {r0:+.3f}, permutation p {pv:.3f} (must be < 0.01: {pv < 0.01})")
open(f"{out}/t2_summary.txt", "w").write("\n".join(L) + "\n")
print("\n".join(L))
