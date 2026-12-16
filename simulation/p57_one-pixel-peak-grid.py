"""P57 Savannah: where does the mean one-pixel rise of random masks peak, on a grid finer than the
simulation's 0.02 steps?

The simulation script (p57_one-pixel-scale_1212x.py) reports the mean rise on ground shares 0.30, 0.32, ...,
0.90, and its maximum sits at 0.60 for every width. The curve is sharp near there, so the true peak can lie
between grid points. This script re-draws the SAME masks (same seeds, same order of random draws, 1,000 masks
per width) and reads the four-neighbour mean rise on ground shares 0.570, 0.575, ..., 0.610.

Controls (each must fire):
  1  at ground share 0.60 the mean equals the simulation script's captured JSON value exactly, for every width
     (same masks, same counting function);
  2  with a planted wrong seed (57001 + width) the 0.60 mean differs from the captured value for every width.
The counting function gain1_count is read from the simulation script itself, as in the brute-force recount.
Interpreter: /usr/local/bin/python3 (Python 3.11.3, numpy 2.4.6, scipy 1.17.1).
Usage: python3 -I p57_one-pixel-peak-grid.py <simulation script> <its captured json> <outjson>
"""
import json
import sys

import numpy as np

gen, capjson, outjson = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(gen).read()
pre = src.split("repo, outjson = sys.argv[1], sys.argv[2]")[0]
funcs = src.split("repo, outjson = sys.argv[1], sys.argv[2]")[1].split("def round2_J")[0]
ns = {}
exec(pre + funcs, ns)
gain1_count = ns["gain1_count"]
cap = json.load(open(capjson))["C_random"]

fine = np.round(np.arange(0.570, 0.61001, 0.005), 4)
R = 1000
out = {}


def run(seed, n, ps):
    rng = np.random.default_rng(seed)
    g = np.zeros((R, len(ps)))
    for r in range(R):
        U = rng.random((n, n))
        for j, p in enumerate(ps):
            g[r, j] = gain1_count(U < p) / (n * n)
    return g


ok1, ok2 = True, True
for n in (64, 128, 256):
    g = run(57000 + n, n, fine)
    m, se = g.mean(0), g.std(0, ddof=1) / np.sqrt(R)
    j60 = int(np.argmin(abs(fine - 0.60)))
    c = cap[str(n)]
    cap60 = c["mean4"][int(np.argmin(abs(np.array(c["ps"]) - 0.60)))]
    same = bool(m[j60] == cap60)
    ok1 &= same
    wrong = run(57001 + n, n, np.array([0.60]))[:, 0].mean()
    differs = bool(wrong != cap60)
    ok2 &= differs
    k = int(np.argmax(m))
    out[n] = dict(reps=R, ps=fine.tolist(), mean4=m.tolist(), se4=se.tolist(), peak4=float(fine[k]),
                  max_mean4=float(m[k]), se_at_peak=float(se[k]), at060=float(m[j60]),
                  control_equals_captured_060=same, control_wrong_seed_060=float(wrong))
    print(f"n={n} reps={R}: on the fine grid the mean rise peaks at p={fine[k]:.3f} with {m[k]:.4f} of the picture "
          f"(standard error {se[k]:.4f}); at p=0.600 {m[j60]:.4f}; peak minus 0.60 value {m[k] - m[j60]:.4f}")
    print("  means: " + ", ".join(f"{p:.3f}:{v:.4f}" for p, v in zip(fine, m)))
    print(f"  CONTROL 0.60 mean equals the simulation's captured value {cap60:.6f}: {same} (must be True); "
          f"CONTROL wrong seed gives {wrong:.6f}, differs: {differs} (must be True)")
print(f"VERDICT: same masks reproduce the captured 0.60 means: {ok1}; planted wrong seed differs: {ok2}")
json.dump(out, open(outjson, "w"))
