"""P57 Savannah: brute-force recount of the one-pixel rise.

Tests the closed-form count gain1_count() of p57_one-pixel-scale_1212x.py (the exact local
formula max(0, 1+M-b)) by a route that does not use the formula: turn each background pixel on, one at a
time, relabel the WHOLE mask, and take the rise in the largest patch.  The brute force never looks at
neighbour labels or patch sums.

gain1_count is read from the stored script itself (ast), so the code under test is the code that produced
the simulation numbers in the paper, not a copy.

Masks recounted (all regenerated from stored seeds; no mask file is held in the repository, and the CHCAA
tree masks of Part D are not held, so they are not recounted here):
  E  every mask on the 3 x 3 and 4 x 4 grids (512 and 65,536 masks), four- and eight-neighbour.
     Labelling for E and R is a pure-Python flood fill that shares no code with scipy.
  R  132 random masks, widths 12, 20 and 32, ground share p from 0.30 to 0.90 in steps of 0.02
     (44 masks per width, seed 5555), four- and eight-neighbour.  (First run: eight-neighbour on every
     second mask only, 66 of 132, 0 mismatches; widened to all 132 so the paper can say both adjacencies.)
  S  the simulation's own random masks, regenerated with its seeds 57064 and 57128 exactly as it draws
     them: the first five masks at each of the 31 ground shares at width 64 (155 masks), and the first
     mask at each share at width 128 (31 masks); four- and eight-neighbour, scipy relabelling.
Controls (each must fire):
  C1 planted wrong count: gain1_count with neighbour labels not de-duplicated (the planted error of the
     simulation's own control) must mismatch the brute force on some masks.
  C2 planted off-by-one: the closed form plus one on every mask must mismatch on every mask.
  C3 wrong adjacency: the eight-neighbour brute force must differ from the four-neighbour closed form on
     some masks.
Usage: python3 -I p57_one-pixel-bruteforce_w55.py <path to p57_one-pixel-scale_1212x.py>
"""
import ast
import itertools
import sys
from collections import deque

import numpy as np
from scipy import ndimage as ndi

src_path = sys.argv[1]
tree = ast.parse(open(src_path, encoding="utf-8").read())
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "gain1_count")
CROSS = ndi.generate_binary_structure(2, 1)
FULL8 = ndi.generate_binary_structure(2, 2)
ns = {"np": np, "ndi": ndi, "CROSS": CROSS, "FULL8": FULL8}
exec(compile(ast.Module(body=[fn], type_ignores=[]), src_path, "exec"), ns)
gain1_count = ns["gain1_count"]

N4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
N8 = tuple((a, c) for a in (-1, 0, 1) for c in (-1, 0, 1) if (a, c) != (0, 0))


def largest_py(m, offs):
    """Largest connected patch by breadth-first flood fill (pure Python, no scipy)."""
    H, W = len(m), len(m[0])
    seen = [[False] * W for _ in range(H)]
    best = 0
    for i in range(H):
        for j in range(W):
            if m[i][j] and not seen[i][j]:
                seen[i][j] = True
                q, size = deque([(i, j)]), 0
                while q:
                    a, b = q.popleft()
                    size += 1
                    for da, db in offs:
                        x, y = a + da, b + db
                        if 0 <= x < H and 0 <= y < W and m[x][y] and not seen[x][y]:
                            seen[x][y] = True
                            q.append((x, y))
                best = max(best, size)
    return best


def brute_py(mask, offs):
    m = mask.tolist()
    b = largest_py(m, offs)
    best = 0
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if not v:
                m[i][j] = True
                best = max(best, largest_py(m, offs) - b)
                m[i][j] = False
    return best


def largest_sp(m, struct):
    lab, n = ndi.label(m, structure=struct)
    return int(np.bincount(lab.ravel())[1:].max()) if n else 0


def brute_sp(mask, struct):
    m = mask.copy()
    b = largest_sp(m, struct)
    best = 0
    for i, j in zip(*np.nonzero(~mask)):
        m[i, j] = True
        best = max(best, largest_sp(m, struct) - b)
        m[i, j] = False
    return best


tally = {}


def record(part, adj, brute, closed, planted_nodedup):
    t = tally.setdefault((part, adj), [0, 0, 0, 0])
    t[0] += 1
    t[1] += brute != closed
    t[2] += brute != planted_nodedup
    t[3] += brute != closed + 1


adj_ctrl = [0, 0]  # masks compared, masks where 8-brute differs from 4-closed

# ---------------------------------------------------------------- E
for w in (3, 4):
    for bits in itertools.product((False, True), repeat=w * w):
        m = np.array(bits, bool).reshape(w, w)
        c4 = gain1_count(m)
        b4 = brute_py(m, N4)
        record(f"E {w}x{w}", 4, b4, c4, gain1_count(m, dedup=False))
        b8 = brute_py(m, N8)
        record(f"E {w}x{w}", 8, b8, gain1_count(m, FULL8), gain1_count(m, FULL8, dedup=False))
        adj_ctrl[0] += 1
        adj_ctrl[1] += b8 != c4

# ---------------------------------------------------------------- R
ps = np.round(np.arange(0.30, 0.9001, 0.02), 4)
rng = np.random.default_rng(5555)
for w in (12, 20, 32):
    for r in range(44):
        p = ps[r % len(ps)]
        m = rng.random((w, w)) < p
        c4 = gain1_count(m)
        b4 = brute_py(m, N4)
        record("R widths 12-32", 4, b4, c4, gain1_count(m, dedup=False))
        b8 = brute_py(m, N8)
        record("R widths 12-32", 8, b8, gain1_count(m, FULL8), gain1_count(m, FULL8, dedup=False))
        adj_ctrl[0] += 1
        adj_ctrl[1] += b8 != c4

# ---------------------------------------------------------------- S
for n, R, keep in ((64, 100, 5), (128, 50, 1)):
    rng = np.random.default_rng(57000 + n)  # the simulation's seed and draw order
    for r in range(R):
        U = rng.random((n, n))
        if r >= keep:
            break
        for p in ps:
            m = U < p
            c4 = gain1_count(m)
            b4 = brute_sp(m, CROSS)
            record(f"S sim width {n}", 4, b4, c4, gain1_count(m, dedup=False))
            b8 = brute_sp(m, FULL8)
            record(f"S sim width {n}", 8, b8, gain1_count(m, FULL8), gain1_count(m, FULL8, dedup=False))
            adj_ctrl[0] += 1
            adj_ctrl[1] += b8 != c4

# ---------------------------------------------------------------- report
tot = [0, 0, 0, 0]
for (part, adj), t in tally.items():
    print(f"{part}, {adj}-neighbour: {t[0]} masks; brute force vs closed form mismatches {t[1]} (must be 0); "
          f"C1 planted no-dedup count mismatches {t[2]} (must be > 0 where patches meet twice); "
          f"C2 planted off-by-one mismatches {t[3]} (must be {t[0]})")
    for i in range(4):
        tot[i] += t[i]
print(f"ALL: {tot[0]} mask recounts; mismatches {tot[1]} (must be 0); C1 {tot[2]} (must be > 0); "
      f"C2 {tot[3]} (must be {tot[0]})")
print(f"C3 wrong adjacency: eight-neighbour brute force differs from four-neighbour closed form on "
      f"{adj_ctrl[1]} of {adj_ctrl[0]} masks (must be > 0)")
ok = tot[1] == 0 and tot[2] > 0 and tot[3] == tot[0] and adj_ctrl[1] > 0
print(f"VERDICT: closed form equals brute force on every mask, all controls fired: {ok}")
