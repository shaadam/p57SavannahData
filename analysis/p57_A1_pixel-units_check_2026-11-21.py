#!/usr/bin/env python3
"""P57 Appendix A.1: the one-pixel bound 3/4 + 1/(4F) holds when F counts pixels.

Exhaustive over every ground mask on every grid with at most 16 pixels (all shapes r x c, r*c <= 16),
four-neighbour adjacency, every single-pixel flip. The largest-patch fraction is unit-free
(patch pixels / picture pixels), so the only question is which F goes into the bound.

Claim (pixels): max over flips of |delta fraction| <= 3/4 + 1/(4F) with F = r*c.
Negative control (calibrated units): the same jumps against 3/4 + 1/(4F) with F = 100*r*c
(each pixel of area 100) must FAIL somewhere; the 1 x 1 picture jumps by 1 > 0.7525.
Second control: eight-neighbour labelling must give a different maximum on some grid
(the enumerator distinguishes adjacencies).
"""
from fractions import Fraction
from itertools import product

def largest(mask, r, c, eight=False):
    seen = [False] * (r * c)
    best = 0
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if eight:
        nb += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    for s in range(r * c):
        if not (mask >> s) & 1 or seen[s]:
            continue
        stack = [s]; seen[s] = True; n = 0
        while stack:
            p = stack.pop(); n += 1
            i, j = divmod(p, c)
            for di, dj in nb:
                a, b = i + di, j + dj
                if 0 <= a < r and 0 <= b < c:
                    q = a * c + b
                    if (mask >> q) & 1 and not seen[q]:
                        seen[q] = True; stack.append(q)
        best = max(best, n)
    return best

def max_jump(r, c, eight=False):
    F = r * c
    L = [largest(m, r, c, eight) for m in range(1 << F)]
    best = 0
    for m in range(1 << F):
        for s in range(F):
            best = max(best, abs(L[m ^ (1 << s)] - L[m]))
    return best  # in pixels

shapes = [(r, c) for r in range(1, 17) for c in range(r, 17) if r * c <= 16]
viol_pix, viol_cal, diff8 = [], [], []
rows = []
for r, c in shapes:
    F = r * c
    J = max_jump(r, c)
    frac = Fraction(J, F)
    bound_pix = Fraction(3, 4) + Fraction(1, 4 * F)
    bound_cal = Fraction(3, 4) + Fraction(1, 4 * 100 * F)
    if frac > bound_pix:
        viol_pix.append((r, c, J))
    if frac > bound_cal:
        viol_cal.append((r, c, J))
    if F <= 12:
        J8 = max_jump(r, c, eight=True)
        if J8 != J:
            diff8.append((r, c, J, J8))
    rows.append((r, c, F, J, float(frac), float(bound_pix)))

for row in rows:
    print("%2dx%-2d F=%2d max jump %2d px  fraction %.4f  bound(px) %.4f" % row)
print("violations, F in pixels:", viol_pix)
print("violations, F = 100 x pixels (negative control, must be nonempty):", viol_cal)
print("grids where eight-neighbour max differs (control, must be nonempty):", diff8[:5])
ok = (not viol_pix) and bool(viol_cal) and bool(diff8)
print("RESULT:", "PASS" if ok else "FAIL")
