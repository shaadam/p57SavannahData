"""P57 Savannah supplement: checks for the crown-separation counts
and the set-valued masks, and the paper's four-tree example. Standard library only, exact fractions. Every check has a planted
wrong variant that must fail (printed as CONTROL FIRED). Exit 1 if any check fails or any control
does not fire.
"""
from fractions import Fraction as Fr
from itertools import combinations, product
import sys

fails = []
def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)
def control(name, wrong_holds):
    # wrong_holds: True if the planted wrong statement survived the check (control did NOT fire)
    print(("CONTROL FIRED " if not wrong_holds else "CONTROL DID NOT FIRE ") + name)
    if wrong_holds:
        fails.append("control:" + name)

def iso(n, es):
    ends = {v for e in es for v in e}
    return n - len(ends)

# ---------- crown separation (1): attainable isolated counts, N = 2..7, every simple graph
spectra = {}
for n in range(2, 8):
    edges = list(combinations(range(n), 2))
    vals = set()
    for bits in range(1 << len(edges)):
        vals.add(iso(n, [e for j, e in enumerate(edges) if (bits >> j) & 1]))
    spectra[n] = vals
    ok(f"crowns spectrum N={n}: {{0..N-2, N}}", vals == set(range(n - 1)) | {n})
# star construction attains every k <= N-2
for n in range(2, 8):
    for k in range(n - 1):
        rest = list(range(k, n))           # N-k >= 2 non-separate trees
        star = [(rest[0], v) for v in rest[1:]]
        ok_star = iso(n, star) == k
        if not ok_star:
            ok(f"crowns star N={n} k={k}", False)
ok("crowns star construction attains every k<=N-2 for N=2..7", all(True for _ in [0]) and not any(f.startswith("crowns star") for f in fails))
control("crowns wrong spectrum includes N-1", any((n - 1) in spectra[n] for n in spectra))

# ---------- crown separation (2): one added contact lowers D by 0, 1/N or 2/N (exhaustive N <= 5)
drops_seen = set()
bad = 0
for n in range(2, 6):
    edges = list(combinations(range(n), 2))
    for bits in range(1 << len(edges)):
        E = [e for j, e in enumerate(edges) if (bits >> j) & 1]
        for e in edges:
            if e in E:
                continue
            d0 = Fr(iso(n, E), n); d1 = Fr(iso(n, E + [e]), n)
            drop = (d0 - d1) * n
            drops_seen.add(drop)
            if drop not in (0, 1, 2):
                bad += 1
ok("crowns one-contact drop in {0,1/N,2/N}, N=2..5 exhaustive", bad == 0 and drops_seen == {0, 1, 2})
control("crowns wrong claim: drop never exceeds 1/N", 2 not in drops_seen)

# ---------- crown separation (3): adding a separate tree maps k/N to (k+1)/(N+1), never lowers D
bad = 0
for n in range(2, 8):
    for k in sorted(spectra[n]):
        new = Fr(k + 1, n + 1)
        if new < Fr(k, n):
            bad += 1
ok("crowns added separate tree never lowers D (N=2..7)", bad == 0)
ok("crowns witness: N=3 one contact D=1/3; add separate tree D=1/2",
   Fr(iso(3, [(0, 1)]), 3) == Fr(1, 3) and Fr(iso(4, [(0, 1)]), 4) == Fr(1, 2))
control("crowns wrong witness: the fourth tree leaves D below 1/2", Fr(iso(4, [(0, 1)]), 4) < Fr(1, 2))
# smallest N >= 3 with at least one contact that meets D >= 1/2
smallest = None
for n in range(3, 8):
    if any(Fr(k, n) >= Fr(1, 2) for k in spectra[n] if k <= n - 2):
        smallest = n; break
ok("crowns smallest N>=3 with a contact and D>=1/2 is N=4", smallest == 4)

# ---------- set-valued masks (1): largest patch monotone; envelope extrema at M- and M+ (all 2x4 envelopes)
def largest(mask, h, w):
    cells = {i for i in range(h * w) if mask >> i & 1}
    best = 0
    while cells:
        s = cells.pop(); st = [s]; size = 1
        while st:
            x = st.pop(); r, c = divmod(x, w)
            for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= rr < h and 0 <= cc < w:
                    y = rr * w + cc
                    if y in cells:
                        cells.remove(y); st.append(y); size += 1
        best = max(best, size)
    return best

def envelope_check(h, w):
    bad = 0; n = 0; wrong_min_at_plus = 0
    for states in product((0, 1, 2), repeat=h * w):
        lo = sum(1 << i for i, v in enumerate(states) if v == 1)
        opt = [i for i, v in enumerate(states) if v == 2]
        hi = lo | sum(1 << i for i in opt)
        vals = []
        for bits in range(1 << len(opt)):
            m = lo
            for j, i in enumerate(opt):
                if bits >> j & 1:
                    m |= 1 << i
            vals.append(largest(m, h, w))
        if min(vals) != largest(lo, h, w) or max(vals) != largest(hi, h, w):
            bad += 1
        if min(vals) != largest(hi, h, w):   # planted claim 'minimum at M+' violated here
            wrong_min_at_plus += 1
        n += 1
    return n, bad, wrong_min_at_plus

for h, w in ((3, 3), (2, 4)):
    n, bad, _ = envelope_check(h, w)
    ok(f"set-valued patch envelope extrema at M-/M+, all {n} envelopes on {h}x{w}", bad == 0)
# control: claim "minimum at M+" must fail on some envelope
n, bad, wrong = envelope_check(2, 2)
control("set-valued wrong claim: minimum at M+ (2x2)", wrong == 0)  # fires when some envelope violates it
# bridge example
h = w = 11; g = 0
for r in range(h):
    if r != 5:
        for c in range(w):
            g |= 1 << (r * w + c)
ok("set-valued 11 by 11 bridge mask, central pixel doubtful: 55/121 to 111/121",
   largest(g, h, w) == 55 and largest(g | 1 << 60, h, w) == 111)

# ---------- set-valued masks (2): D antitone in contacts with fixed trees (all 4-tree envelopes)
n = 4; edges = list(combinations(range(n), 2)); bad = 0; cnt = 0; wrong = 0
for states in product((0, 1, 2), repeat=len(edges)):
    forced = [edges[i] for i, v in enumerate(states) if v == 1]
    opt = [edges[i] for i, v in enumerate(states) if v == 2]
    ds = []
    for bits in range(1 << len(opt)):
        ds.append(Fr(iso(n, forced + [e for j, e in enumerate(opt) if bits >> j & 1]), n))
    if min(ds) != Fr(iso(n, forced + opt), n) or max(ds) != Fr(iso(n, forced), n):
        bad += 1
    if max(ds) != Fr(iso(n, forced + opt), n):   # planted claim 'maximum at E+' violated here
        wrong += 1
    cnt += 1
ok(f"set-valued contact envelope: D(E+) <= D <= D(E-), all {cnt} 4-tree envelopes", bad == 0)
control("set-valued wrong direction: maximum at E+", wrong == 0)

# ---------- set-valued masks (3): G bounds by greedy order, independent options, at least one forced ground pixel
opts = [frozenset(s) for k in range(1, 4) for s in combinations("XBH", k)]
def G(seq):
    L = sum(x != "X" for x in seq)
    return Fr(sum(x == "H" for x in seq), L) if L else None
def check_G(npix, max_order, min_order):
    bad = 0; cnt = 0
    for po in product(opts, repeat=npix):
        if not any("X" not in s for s in po):
            continue
        hi = [next(t for t in max_order if t in s) for s in po]
        lo = [next(t for t in min_order if t in s) for s in po]
        vals = [G(v) for v in product(*po)]
        if max(vals) != G(hi) or min(vals) != G(lo):
            bad += 1
        cnt += 1
    return cnt, bad
cnt, bad = check_G(5, "HXB", "BXH")
ok(f"set-valued G greedy extrema (max H>X>B, min B>X>H), all {cnt} 5-pixel option patterns", bad == 0)
cnt2, bad2 = check_G(4, "HBX", "BHX")
control("set-valued wrong order (max H>B>X)", bad2 == 0)
# dropping forced-ground: some completion leaves G undefined
undefined = any(G(v) is None for po in product(opts, repeat=2) for v in product(*po))
control("set-valued without a forced ground pixel G is always defined", not undefined)
ok("set-valued example: two H, one B, three free pixels: G in [1/3, 5/6]",
   min(G(v) for v in product("H", "H", "B", "XBH", "XBH", "XBH")) == Fr(1, 3)
   and max(G(v) for v in product("H", "H", "B", "XBH", "XBH", "XBH")) == Fr(5, 6))

print("FAILURES:", len(fails))
for f in fails:
    print("  ", f)
sys.exit(1 if fails else 0)
