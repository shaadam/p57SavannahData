#!/usr/bin/env python3
"""Two statements of the paper, checked exhaustively. Standard library only, exact fractions.

Claim 1 (three trees). With three trees, the share D of crowns separated from every other crown by a visible gap
         can only be 0, 1/3 or 1, and D >= 0.50 holds exactly when all three crowns stand apart.
         Every pattern of touching pairs among three crowns is enumerated (8 patterns).
Claim 2 (ineligible unresolved units, Proposition 4). In a frame of J = y+n+u units, if e of the u unresolved units
         prove ineligible, at least one unit remains eligible, and s <= u-e of the remaining unresolved units are
         positive, then y/J <= (y+s)/(J-e) <= (y+u)/J. Every integer case with J <= 12 is enumerated.
Negative controls (each must fail somewhere): with four trees, D = 1/2 occurs with one touching pair, so
'D >= 0.50 only when all stand apart' fails; in claim 2, removing a definite unit instead of an unresolved one
(denominator J-e with y reduced) or allowing s <= u breaks the bounds.
"""
from fractions import Fraction as Q
from itertools import combinations

def D_values(k):
    pairs = list(combinations(range(k), 2)); out = []
    for m in range(1 << len(pairs)):
        touch = [pairs[i] for i in range(len(pairs)) if m >> i & 1]
        apart = [t for t in range(k) if not any(t in p for p in touch)]
        out.append((len(touch), Q(len(apart), k)))
    return out

d3 = D_values(3)
vals3 = sorted({d for _, d in d3})
iff3 = all((d >= Q(1, 2)) == (t == 0) for t, d in d3)
print("three trees: touching patterns", len(d3), "| values of D", [str(v) for v in vals3], "| D>=1/2 exactly when none touch:", iff3)
d4 = D_values(4)
ctrl_trees = not all((d >= Q(1, 2)) == (t == 0) for t, d in d4)
print("control, four trees: 'D>=1/2 only when all stand apart' fails:", ctrl_trees,
      "| example D =", min((str(d) for t, d in d4 if t == 1)))

cases = viol = c_def = c_su = 0
for J in range(1, 13):
    for y in range(J + 1):
        for u in range(J - y + 1):
            for e in range(u + 1):
                if J - e < 1: continue
                for s in range(u - e + 1):
                    cases += 1; p = Q(y + s, J - e)
                    if not (Q(y, J) <= p <= Q(y + u, J)): viol += 1
                if e >= 1 and y >= e and J - e >= 1:   # control: e definite positives removed instead
                    if Q(y - e, J - e) < Q(y, J) and y < J: c_def += 1
                if J - e >= 1 and Q(y + u, J - e) > Q(y + u, J): c_su += 1   # control: s up to u
print("ineligible-unit step: integer cases", cases, "| bound violations", viol)
print("control, a definite positive removed instead: lower bound broken in", c_def, "cases (must be above 0)")
print("control, s allowed up to u: upper bound broken in", c_su, "cases (must be above 0)")
ok = vals3 == [Q(0), Q(1, 3), Q(1)] and iff3 and ctrl_trees and viol == 0 and c_def > 0 and c_su > 0
print("RESULT:", "PASS" if ok else "FAIL")
