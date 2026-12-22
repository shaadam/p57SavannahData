"""Do the crowns-apart flips on the machine tree masks depend on the 0.50 cutoff?

Reads the per-painting output of public-data-tests/t1_chcaa/t1_mask_fragility.py (t1_per_painting.jsonl; that script
writes it again when run). D is the share of trees whose mask touches no other. The edit moves the edge of every tree
mask inward (erosion) or outward (dilation) by one pixel. A verdict is D >= cutoff.

Prints: how often the edit changes D itself; how many verdicts flip at cutoffs from 0.10 to 0.90; and the flips at the
0.50 cutoff by picture size, in three groups of equal number.
Controls: at 0.50 the counts must equal those of p57_chcaa-flips_1212x.json; an edit that changes nothing must flip
nothing at any cutoff; a cutoff above one must flip nothing.
Standard library only. Usage: python3 p57_tree-cutoff-sweep.py <t1_per_painting.jsonl> <p57_chcaa-flips_1212x.json>
"""
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
known = json.load(open(sys.argv[2], encoding="utf-8"))
P = [r for r in rows if r["base"]["N"] >= 2 and r["base"]["D"] is not None]
n = len(P)
EPS = 1e-12


def flips(cut, inward="erode1", outward="dilate1", group=None):
    """Paintings whose verdict differs from the unedited one: either direction, inward, outward."""
    group = P if group is None else group
    base = [r["base"]["D"] >= cut - EPS for r in group]
    a = [(r[inward]["D"] >= cut - EPS) != b for r, b in zip(group, base)]
    c = [(r[outward]["D"] >= cut - EPS) != b for r, b in zip(group, base)]
    return sum(x or y for x, y in zip(a, c)), sum(a), sum(c)


print(f"paintings read {len(rows)}; with at least two trees {n}")
got = flips(0.5)
want = (known["D1"], known["per_kind"]["D_erode1"], known["per_kind"]["D_dilate1"])
c1 = got == want and n == known["n_D"]
c2 = max(flips(k / 100, "base", "base")[0] for k in range(1, 100)) == 0
c3 = flips(1.01)[0] == 0
print(f"CONTROL cutoff 0.50 gives {got[0]} flips, {got[1]} inward and {got[2]} outward, as in the flip counts by edit size: {c1}")
print(f"CONTROL an edit that changes nothing flips nothing at any cutoff: {c2}")
print(f"CONTROL a cutoff above one flips nothing: {c3}")

move = [max(abs(r["erode1"]["D"] - r["base"]["D"]), abs(r["dilate1"]["D"] - r["base"]["D"])) for r in P]
print(f"a one-pixel move changed D in {sum(m > EPS for m in move)} of {n}; by at least 0.10 in {sum(m >= 0.10 - EPS for m in move)}, "
      f"by at least 0.25 in {sum(m >= 0.25 - EPS for m in move)}, by at least 0.50 in {sum(m >= 0.50 - EPS for m in move)}")
print("cutoff  passed before  flipped  inward  outward")
table = {}
for k in range(10, 91, 5):
    e, a, c = flips(k / 100)
    table[k] = e
    print(f"  {k / 100:.2f}  {sum(r['base']['D'] >= k / 100 - EPS for r in P):13d}  {e:7d}  {a:6d}  {c:7d}")
mid = [table[k] for k in range(20, 81, 5)]
print(f"cutoffs 0.20 to 0.80 in steps of 0.05: fewest flips {min(mid)}, most {max(mid)}, of {n}")
S = sorted(P, key=lambda r: r["F"])
third = n // 3
for name, group in (("smallest", S[:third]), ("middle", S[third:2 * third]), ("largest", S[2 * third:])):
    print(f"{name} {len(group)} pictures ({group[0]['F']:,} to {group[-1]['F']:,} pixels): {flips(0.5, group=group)[0]} flipped at 0.50")
print("VERDICT: all controls held:", c1 and c2 and c3)
sys.exit(0 if c1 and c2 and c3 else 1)
