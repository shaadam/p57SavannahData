"""What changes on the machine tree masks when the trees with a low detection score are dropped?

Reads the per-painting output of public-data-tests/t1_chcaa/t1_mask_fragility.py (t1_per_painting.jsonl; that script
writes it again when run). The data set gives each detected tree a confidence score; the field score05 of that output
holds the tree count N, crown cover C and share of separate trees D after trees scored below 0.5 are dropped.

Tests: at least three trees; C from 0.05 to 0.40; D at least 0.50; the tree half is all three together.
Controls: the tree half recomputed here must equal the one stored by that script, before and after; dropping trees must
never raise the count; a one-pixel move of the mask edges must change the count in no painting.
Standard library only. Usage: python3 p57_tree-score-threshold.py <t1_per_painting.jsonl>
"""
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
Q = [r for r in rows if r["base"]["N"] >= 1]


def tests(x):
    apart = None if x["D"] is None else x["D"] >= 0.5 - 1e-12
    return x["N"] >= 3, 0.05 <= x["C"] <= 0.40, apart


T = [(r, tests(r["base"]), tests(r["score05"])) for r in Q]
half = lambda t: int(t[0] and t[1] and bool(t[2]))
c1 = all(half(b) == r["base"]["tree_half"] and half(s) == r["score05"]["tree_half"] for r, b, s in T)
c2 = all(r["score05"]["N"] <= r["base"]["N"] for r in Q)
c3 = sum(r["erode1"]["N"] != r["base"]["N"] or r["dilate1"]["N"] != r["base"]["N"] for r in Q) == 0
print(f"paintings with at least one tree {len(Q)}")
print(f"before: at least three trees {sum(b[0] for _, b, _ in T)}, cover band {sum(b[1] for _, b, _ in T)}, "
      f"crowns apart {sum(bool(b[2]) for _, b, _ in T)} of {sum(b[2] is not None for _, b, _ in T)}, tree half {sum(half(b) for _, b, _ in T)}")
print(f"tree count changed in {sum(r['score05']['N'] != r['base']['N'] for r in Q)} of {len(Q)}")
print(f"at-least-three-trees test flipped in {sum(b[0] != s[0] for _, b, s in T)}, cover band in {sum(b[1] != s[1] for _, b, s in T)}, "
      f"tree half in {sum(half(b) != half(s) for _, b, s in T)}, of {len(Q)}")
two = [(b, s) for _, b, s in T if b[2] is not None and s[2] is not None]
print(f"paintings that kept at least two trees {len(two)}; crowns apart flipped in {sum(b[2] != s[2] for b, s in two)} of them")
print(f"CONTROL tree half recomputed equals the stored one, before and after: {c1}")
print(f"CONTROL dropping trees never raises the count: {c2}")
print(f"CONTROL a one-pixel edge move changes the count in no painting: {c3}")
print("VERDICT: all controls held:", c1 and c2 and c3)
sys.exit(0 if c1 and c2 and c3 else 1)
