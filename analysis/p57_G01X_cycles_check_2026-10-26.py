# Independent recompute of the math claims C12-C19 in
# meta-inbox/P57_preprint-G01-X-CYCLES_RETURN-RAW_2026-10-26.md.
# Route differs from the return's checker: components by scipy.ndimage.label (4-connectivity structure),
# exhaustive enumeration over all masks on small grids, exact Fractions.
# Every check carries a negative control: a wrong claim run through the same code path must FAIL.
# Interpreter: /usr/local/bin/python3
import itertools, random
from fractions import Fraction as Q
import numpy as np
from scipy.ndimage import label

S4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
results = []

def rec(name, claim_ok, control_fired):
    results.append((name, claim_ok, control_fired))
    print(f"{name}: claim {'HOLDS' if claim_ok else 'FAILS'}; control {'FIRED' if control_fired else 'DID NOT FIRE'}")

def comps(mask):
    lab, n = label(mask, structure=S4)
    return sorted(np.bincount(lab.ravel())[1:].tolist()) if n else []

def lmax(mask):
    c = comps(mask); return c[-1] if c else 0

# ---- C12a diagonal family: k^2 x4 before, 4k^2+1 after
ok = True; ctrl = True
for k in (1, 2, 3, 5, 10, 25):
    n = 2 * k + 1
    r, c = np.indices((n, n))
    m = np.abs(r - k) != np.abs(c - k)
    before = comps(m); m2 = m.copy(); m2[k, k] = True; after = lmax(m2)
    ok &= before == [k * k] * 4 and after == 4 * k * k + 1 and int((m != m2).sum()) == 1
    ok &= Q(after - k * k, n * n) == Q(3 * k * k + 1, (2 * k + 1) ** 2)
    # control: 8-connectivity would join the diagonal sectors? (wrong adjacency must break the claim)
    lab8, n8 = label(m, structure=np.ones((3, 3)))
    ctrl &= not (sorted(np.bincount(lab8.ravel())[1:].tolist()) == [k * k] * 4) or k == 0
rec("C12a diagonal family k=1,2,3,5,10,25 (4-adjacency)", ok, ctrl)

# ---- C12b universal bound: max one-pixel increase <= 1 + (1-1/d) sum a_i <= 3/4 (F-1) + 1, exhaustive
def exhaustive_max_jump(R, C):
    F = R * C; best = 0; viol_bound = 0; viol_wrong = 0
    for bits in range(1 << F):
        m = np.array([(bits >> i) & 1 for i in range(F)], bool).reshape(R, C)
        lab, n = label(m, structure=S4)
        sizes = np.bincount(lab.ravel()); B = int(sizes[1:].max()) if n else 0
        for i in range(F):
            if (bits >> i) & 1: continue
            rr, cc = divmod(i, C)
            nb = set()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = rr + dr, cc + dc
                if 0 <= a < R and 0 <= b < C and lab[a, b]: nb.add(lab[a, b])
            new = max(B, 1 + sum(int(sizes[j]) for j in nb))
            jump = new - B; best = max(best, jump)
            d = len(nb)
            fine = 1 + (Q(d - 1, d) * sum(int(sizes[j]) for j in nb) if d else 0)
            if jump > fine or Q(jump) > 1 + Q(3, 4) * (F - 1): viol_bound += 1
            if d and jump > Q(d - 1, d) * sum(int(sizes[j]) for j in nb): viol_wrong += 1   # control: bound without the +1
    return best, viol_bound, viol_wrong
tot_v = 0; tot_w = 0
for R, C in ((3, 3), (3, 4), (4, 4)):
    best, v, w = exhaustive_max_jump(R, C)
    print(f"  {R}x{C}: max one-pixel increase {best}, bound violations {v}, drop-the-1 control violations {w}")
    tot_v += v; tot_w += w
k3 = 3; n3 = 2 * k3 + 1; jump3 = 3 * k3 * k3 + 1
coef_half_fires = jump3 > 1 + Q(1, 2) * (n3 * n3 - 1)   # control 2: coefficient 1/2 fails on the k=3 diagonal mask
print(f"  k=3 diagonal: jump {jump3} vs coefficient-1/2 bound {1 + Q(1, 2) * (n3 * n3 - 1)}")
rec("C12b universal bound 1+(1-1/d)sum a_i <= 1+3/4(F-1), all masks 3x3,3x4,4x4", tot_v == 0, tot_w > 0 and coef_half_fires)
# asymptotic optimality: diagonal jump / F -> 3/4 from below, bound 3/4+1/(4F) never exceeded
k = 200; n = 2 * k + 1
rec("C12c diagonal jump at k=200 within 1e-2 of 3/4 and below 3/4+1/(4F)",
    abs(Q(3 * k * k + 1, n * n) - Q(3, 4)) < Q(1, 100) and Q(3 * k * k + 1, n * n) <= Q(3, 4) + Q(1, 4 * n * n),
    not (Q(3 * k * k + 1, n * n) <= Q(1, 2) + Q(1, 4 * n * n)))
# C12d the draft's current central-row family jump tends to 1/2, so C12 strictly raises the constant
k = 200; n = 2 * k + 1
rec("C12d draft row family jump (kn+1)/n^2 < 1/2 + 1/n^2, diagonal larger",
    Q(k * n + 1, n * n) < Q(1, 2) + Q(1, n * n) and Q(3 * k * k + 1, n * n) > Q(k * n + 1, n * n),
    not (Q(k * n + 1, n * n) > Q(3, 4) - Q(1, 10)))

# ---- C19 local certificates, exhaustive 4x4
v19 = 0; c19 = 0
R = C = 4; F = 16
for bits in range(1 << F):
    m = np.array([(bits >> i) & 1 for i in range(F)], bool).reshape(R, C)
    lab, n = label(m, structure=S4); B = lmax(m)
    for i in range(F):
        rr, cc = divmod(i, C); m2 = m.copy(); m2[rr, cc] = not m[rr, cc]
        B2 = lmax(m2)
        if m[rr, cc]:   # deletion
            own = lab[rr, cc]
            sub = (lab == own); sub[rr, cc] = False
            nonsplit = label(sub, structure=S4)[1] <= 1
            if nonsplit and abs(B2 - B) > 1: v19 += 1
            if not nonsplit and abs(B2 - B) > 1: c19 += 1   # control: splitting deletions do exceed 1
        else:
            nb = {lab[a, b] for a, b in ((rr+1, cc), (rr-1, cc), (rr, cc+1), (rr, cc-1)) if 0 <= a < R and 0 <= b < C and lab[a, b]}
            if len(nb) <= 1 and abs(B2 - B) > 1: v19 += 1
rec("C19 non-disconnecting deletion / single-component addition changes Lmax by <=1 (all 4x4)", v19 == 0, c19 > 0)

# ---- C14 exact prevalence set: endpoint attainable iff all-0 / all-1 state feasible
random.seed(1); v14 = 0; ctrl14 = 0
for trial in range(4000):
    u = random.randint(1, 4); y = random.randint(0, 3); N = y + u + random.randint(0, 3)
    allv = list(itertools.product((0, 1), repeat=u))
    Om = [s for s in allv if random.random() < 0.4] or [random.choice(allv)]
    unres = all(len({s[i] for s in Om}) == 2 for i in range(u))
    P = {Q(y + sum(s), N) for s in Om}
    lo_att = Q(y, N) in P; hi_att = Q(y + u, N) in P
    if lo_att != ((0,) * u in Om) or hi_att != ((1,) * u in Om): v14 += 1
    if not P <= {Q(y + j, N) for j in range(u + 1)}: v14 += 1
    # control: the wrong claim "each label individually unresolved => both endpoints attained"
    if unres and not (lo_att and hi_att): ctrl14 += 1
Om = [(0, 0), (1, 1)]; ex1 = {sum(s) for s in Om} == {0, 2}
Om = [(0, 1), (1, 0)]; ex2 = {sum(s) for s in Om} == {1}
rec("C14 endpoint iff; P within grid; examples (t,t)->{0,1}, (t,1-t)->{1/2}", v14 == 0 and ex1 and ex2, ctrl14 > 0)

# ---- C15 overlap bounds and limiting example
def c15(k):
    n = 2 * k; F = n * n
    left = {(r, c) for r in range(n) for c in range(k)}
    right = {(r, c) for r in range(n) for c in range(k + 1, n)}
    land = left | right
    herbs = right | set(sorted(left)[:k])
    m = np.zeros((n, n), bool)
    for p in land: m[p] = True
    sizes = comps(m)
    P = left
    G = Q(len(herbs), len(land)); q = Q(len(land), F); o = Q(len(P), F); A = Q(len(herbs), F); J = Q(len(herbs & P), F)
    return sizes, G, q, o, A, J, F
ok = True; ctrl = True
for k in (3, 10, 40):
    sizes, G, q, o, A, J, F = c15(k)
    ok &= sizes[-1] == 2 * k * k and G == Q(1, 2) and o == Q(1, 2) and J == Q(1, 4 * k) and J == max(0, A + o - q) and J <= min(A, o)
    ok &= A >= Q(1, 4)    # Prop 3 still holds
    ctrl &= not (J >= Q(1, 4))   # control: "J >= 1/4" (co-location from marginals) must fail
# sharpness of the interval for arbitrary set placements, exhaustive on a small LAND with fixed P
viol = 0; lo_hit = hi_hit = 0
Lset = list(range(8)); P = set(range(3)); Fv = 10
for h in range(0, 9):
    Js = set()
    for H in itertools.combinations(Lset, h):
        Js.add(len(set(H) & P))
    lo, hi = max(0, h + len(P) - len(Lset)), min(h, len(P))
    viol += (min(Js) != lo) + (max(Js) != hi)
rec("C15 J in [max(0,A+o-q), min(A,o)], sharp; diagonal-free example J=1/(4k)", ok and viol == 0, ctrl)

# ---- C16 inf A>0 iff inf q>0; bound A>=g0*o0 sharp
viol = 0; ctrl = 0
for g0 in (Q(1, 4), Q(1, 2), Q(9, 10)):
    for o0 in (Q(1, 10), Q(1, 2), Q(1)):
        # witness: LAND = P occupies o0*F, G = g0 exactly
        F = 1000 * (g0.denominator * o0.denominator)
        L = int(o0 * F); H = int(g0 * L)
        G = Q(H, L); q = Q(L, F); A = Q(H, F)
        if not (G == g0 and q == o0 and A == g0 * o0): viol += 1
        if A >= g0 * o0 + Q(1, F): pass
        else: ctrl += 1   # control: the stronger constant g0*o0 + 1/F is violated by the witness
# equivalence on random families
random.seed(2)
for _ in range(2000):
    g0 = Q(random.randint(1, 10), 10)
    qs = [Q(random.randint(1, 100), 100) for _ in range(20)]
    Gs = [g0 + (1 - g0) * Q(random.randint(0, 10), 10) for _ in range(20)]
    As = [G * q for G, q in zip(Gs, qs)]
    if not (min(As) >= g0 * min(qs) and min(As) <= min(qs)): viol += 1
rec("C16 g0*inf q <= inf A <= inf q; A>=g0*o0 attained", viol == 0, ctrl == 9)

# ---- C17 projection of A=Gq onto G and A, compare with dense grid
def proj(gl, gu, ql, qu, al, au):
    return (max(gl, al / qu), min(gu, au / ql)), (max(al, gl * ql), min(au, gu * qu))
Gp, Ap = proj(Q(0), Q(1), Q(1, 4), Q(1, 2), Q(3, 20), Q(1, 5))
ok = Gp == (Q(3, 10), Q(4, 5)) and Q(3, 10) * Q(1, 2) == Q(3, 20) and Q(4, 5) * Q(1, 4) == Q(1, 5)
Gw, _ = proj(Q(2, 5), Q(3, 5), Q(1, 2), Q(1, 2), Q(3, 10), Q(3, 10))
ok &= Gw == (Q(3, 5), Q(3, 5))
random.seed(3); viol = 0; ctrl = 0
for _ in range(300):
    gl, gu = sorted(Q(random.randint(0, 20), 20) for _ in range(2))
    ql, qu = sorted(Q(random.randint(1, 20), 20) for _ in range(2))
    al, au = sorted(Q(random.randint(0, 20), 20) for _ in range(2))
    (Gl, Gu), (Al, Au) = proj(gl, gu, ql, qu, al, au)
    # brute force over a rational grid of G and q (step 1/40): feasible G values
    feasG = []; feasA = []
    for i in range(41):
        G = Q(i, 40)
        if not gl <= G <= gu: continue
        for j in range(1, 41):
            q = Q(j, 40)
            if ql <= q <= qu and al <= G * q <= au:
                feasG.append(G); feasA.append(G * q)
    if feasG:
        if not (Gl <= min(feasG) and max(feasG) <= Gu and Al <= min(feasA) and max(feasA) <= Au): viol += 1
        # control: the coordinate-box claim "feasible G = [gl,gu]" is wrong whenever projection is strictly narrower
        if (Gl, Gu) != (gl, gu) and not (Gl <= gl): ctrl += 1
    elif Gl <= Gu:
        # projection nonempty but grid found nothing: must be a grid-resolution artefact; check endpoint witness
        q = qu if Gl * qu >= al else ql
        if not (al <= Gl * q <= au or al <= Gl * ql <= au or al <= Gl * qu <= au): viol += 1
rec("C17 projection contains every grid-feasible point (300 random boxes); worked examples", ok and viol == 0, ctrl > 0)

# ---- C18 U/(U+T) range over T in [tl,tu]
U = Q(10); tl, tu = Q(0), Q(5)
vals = [U / (U + tl + (tu - tl) * Q(i, 100)) for i in range(101)]
ok = min(vals) == U / (U + tu) and max(vals) == U / (U + tl) and all(a > b for a, b in zip(vals, vals[1:]))
rec("C18 range [U/(U+tu), U/(U+tl)], strictly decreasing", ok, not (min(vals) == U / (U + tl)))

# ---- C13 RD algebra: jump of mu at c equals beta iff m continuous; with baseline jump delta, beta+delta
import sympy as sp
x, c, beta, delta, a1, a2 = sp.symbols('x c beta delta a1 a2', real=True)
m = a1 * x + a2 * x**2
mu = lambda d: m + (beta + d) * sp.Heaviside(x - c, 1)
jump = lambda d: sp.limit(mu(d), x, c, '+') - sp.limit(mu(d), x, c, '-')
rec("C13 discontinuity contrast = beta under continuous baseline; = beta+delta otherwise",
    sp.simplify(jump(0) - beta) == 0 and sp.simplify(jump(delta) - beta - delta) == 0,
    sp.simplify(jump(delta) - beta) != 0)

print()
allok = all(a and b for _, a, b in results)
print("ALL CLAIMS HOLD AND ALL CONTROLS FIRED" if allok else "SOME CHECK FAILED")
