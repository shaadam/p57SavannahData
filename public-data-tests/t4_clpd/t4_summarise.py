"""P57 test 4 summary (run 2026-12-12x c57). Reads out/t4_sample12.json, the all-annotation JSON (scratch) and
run 10zi test 3's committed per-painting file; writes out/t4_summary.txt.
Usage: python3 -I t4_summarise.py <t4 out dir> <t4_all_annotations.json> <t3_per_painting.json>
The all-annotation part is descriptive (PROTOCOL.md); the 12-pair result is the pre-stated test.
"""
import collections
import json
import re
import statistics
import sys

out, allp, t3p = sys.argv[1:4]
s12 = json.load(open(out + "/t4_sample12.json"))
alls = [r for r in json.load(open(allp)) if r["key_ok"]]
t3 = json.load(open(t3p))
L = []
p = L.append

S = s12["summary"]
p("TEST 4, CLPD, pinned Rane7/CLP_dataset 54cba6131985352b643d11394663a214dc008c51")
p(f"12-pair go/no-go: clean {S['clean']}/12, mapping-defensible {S['defensible']}/12 (R1 {S['R1']}, R2 {S['R2']}) -> {S['verdict']}")
p(f"mismatched-image alignment control fired in {S['mismatch_control_fired_in']}/12 annotations")


def comp_pass(G):
    return G is not None and G >= 0.5


def flips(r):
    # ground component (L > 0 and G >= 0.50; L = 0 counts as not passing) at the two extreme members of K.
    # H is fixed and L only grows from grass-only to grass+mountain+rock, so G = H/L is monotone along K and
    # the two middle members lie between the extremes; the extremes therefore decide whether the verdict flips.
    return comp_pass(r["G_strict"]) != comp_pass(r["G_incl"])


n = len(alls)
r1 = sum(r["R1"] for r in alls); r2 = sum(r["R2"] for r in alls); both = sum(r["R1"] and r["R2"] for r in alls)
p("")
p(f"ALL ANNOTATIONS (descriptive): {n} masks; R1 {r1}, R2 {r2}, both {both} ({100*both/n:.1f} percent defensible)")
fl = sum(flips(r) for r in alls)
p(f"ground component G >= 0.50 passes under grass-only LAND and fails with mountain and rock added, or the reverse: {fl}/{n}")
lz = sum((not r["L_pos_strict"]) and r["L_pos_incl"] for r in alls)
p(f"no ground at all under grass-only LAND but ground present once mountain or rock count: {lz}/{n}")
p(f"no grass, mountain or rock at all (L = 0 under every member of K): {sum(not r['L_pos_incl'] for r in alls)}/{n}")
qw = [r["q_width"] for r in alls]
p(f"q width (max minus min picture share of ground across K): median {statistics.median(qw):.3f}, "
  f"quartiles {statistics.quantiles(qw, n=4)[0]:.3f} to {statistics.quantiles(qw, n=4)[2]:.3f}")
amb_gt = sum(r["mountain"] + r["rock"] > r["grass"] for r in alls)
p(f"mountain plus rock exceed grass: {amb_gt}/{n}; any grass: {sum(r['grass'] > 0 for r in alls)}/{n}")
p(f"median shares: grass {statistics.median(r['grass'] for r in alls):.3f}, mountain {statistics.median(r['mountain'] for r in alls):.3f}, "
  f"rock {statistics.median(r['rock'] for r in alls):.3f}, unlabelled {statistics.median(r['unlabelled'] for r in alls):.3f}")
p(f"not 512 x 512: {sum(r['size'] != [512, 512] for r in alls)}/{n}")
p("")
p("BY SOURCE PREFIX (defensible / n)")
by = collections.defaultdict(list)
for r in alls:
    stem = r["file"].split("__", 1)[1].rsplit(".", 1)[0]
    src = stem.split("_")[0]
    by[src if src in ("smithsonian", "met", "Princeton", "harvard") else "named painting"].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    p(f"  {k}: {sum(x['R1'] and x['R2'] for x in v)}/{len(v)}")
parents = collections.Counter(re.sub(r"_\d+$", "", r["file"].split("__", 1)[1].rsplit(".", 1)[0]) for r in by["named painting"])
p(f"tiles from named paintings: {len(by['named painting'])} tiles from {len(parents)} named works; "
  f"museum tiles with no object identifier: {n - len(by['named painting'])}")
p("")
# European contrast, run 10zi test 3 (machine masks; LAND strict vs inclusive differs by mountain, hill, rock)
ok3 = [r for r in t3 if r.get("q")]
r2_3 = sum((r["q"][1] - r["q"][0]) <= 0.10 for r in ok3)
w3 = [r["q"][1] - r["q"][0] for r in ok3]
p(f"CONTRAST, 20 Met European landscapes (run 10zi test 3, ADE20K machine masks): R2 holds in {r2_3}/{len(ok3)}; "
  f"median q width {statistics.median(w3):.3f}. Different mask sources; a contrast, not a test.")
# consistency control: the counts recomputed here must equal those printed by t4_clpd_gonogo.py --all
p("")
p(f"consistency: R1 {r1}, R2 {r2}, both {both} (gonogo --all printed 151, 197, 116)")
assert (r1, r2, both) == (151, 197, 116), "recount disagrees with the run"
open(out + "/t4_summary.txt", "w").write("\n".join(L) + "\n")
print("\n".join(L))
