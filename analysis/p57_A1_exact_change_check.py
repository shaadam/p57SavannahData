#!/usr/bin/env python3
"""Appendix A.1: the exact one-pixel change and the whole-pixel bound.

Claim 1. If the largest patch holds b pixels and the patches a new ground pixel joins hold M pixels in total,
         the largest patch grows by exactly max(0, 1 + M - b) pixels.
Claim 2. One changed pixel moves the largest-patch fraction by at most 1 - ceil((F-1)/4)/F, with F in pixels.
Exhaustive over every ground mask and every added pixel on every rectangular grid of at most 16 pixels
(one orientation of each shape), four-neighbour adjacency. Standard library only.
Negative controls (each must fail somewhere): the change formula without the new pixel, max(0, M - b);
the bound lowered by one pixel.
"""
from fractions import Fraction
from math import ceil

def neighbours(r, c):
    return [[(i + di) * c + (j + dj) for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)) if 0 <= i + di < r and 0 <= j + dj < c]
            for i in range(r) for j in range(c)]

def label(mask, F, tab):
    comp = [-1] * F; sizes = []
    for s in range(F):
        if not (mask >> s) & 1 or comp[s] >= 0:
            continue
        k = len(sizes); comp[s] = k; stack = [s]; n = 0
        while stack:
            p = stack.pop(); n += 1
            for q in tab[p]:
                if (mask >> q) & 1 and comp[q] < 0:
                    comp[q] = k; stack.append(q)
        sizes.append(n)
    return comp, sizes

def sweep(r, c):
    F = r * c; tab = neighbours(r, c)
    lab = [label(m, F, tab) for m in range(1 << F)]
    big = [max(s) if s else 0 for _, s in lab]
    tested = wrong = wrong_control = 0; jump_max = 0
    for m in range(1 << F):
        comp, sizes = lab[m]; b = big[m]
        for s in range(F):
            if (m >> s) & 1:
                continue
            M = sum(sizes[i] for i in {comp[q] for q in tab[s] if comp[q] >= 0})
            jump = big[m | (1 << s)] - b; tested += 1
            wrong += jump != max(0, 1 + M - b)
            wrong_control += jump != max(0, M - b)
            jump_max = max(jump_max, jump)
    return F, tested, wrong, wrong_control, jump_max

shapes = [(r, c) for r in range(1, 17) for c in range(r, 17) if r * c <= 16]
total = bad = bad_control = 0; over = []; over_control = []
for r, c in shapes:
    F, tested, wrong, wrong_control, jump = sweep(r, c)
    bound = F - ceil(Fraction(F - 1, 4))
    total += tested; bad += wrong; bad_control += wrong_control
    if jump > bound: over.append((r, c))
    if jump > bound - 1: over_control.append((r, c))
    print("%2dx%-2d F=%2d largest jump %2d px  whole-pixel bound %2d px" % (r, c, F, jump, bound))
print("one-pixel additions tested:", total)
print("change formula max(0, 1+M-b), mismatches:", bad)
print("control, formula without the new pixel, mismatches (must be above 0):", bad_control)
print("grids above the whole-pixel bound:", over)
print("control, grids above the bound lowered by one pixel (must be nonempty):", over_control)
print("RESULT:", "PASS" if bad == 0 and bad_control > 0 and not over and over_control else "FAIL")
