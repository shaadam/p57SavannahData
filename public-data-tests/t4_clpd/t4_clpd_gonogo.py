"""P57 test 4: CLPD pair integrity and class-mapping go/no-go.

Protocol: PROTOCOL.md in this folder (committed 6094a2e before any image or annotation was opened).
Usage:  python3 -I t4_clpd_gonogo.py <scratch dir with img/ ann/ sample12.tsv> <outdir>
        python3 -I t4_clpd_gonogo.py --all <dir of annotation PNGs> <outdir>   (descriptive, annotations only)
Controls run first and stop the script if any fails to fire.
"""
import glob
import json
import os
import statistics
import sys
from fractions import Fraction

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

KEY = {1: "river", 2: "mountain", 3: "trees", 4: "clouds", 5: "building", 6: "animals", 7: "birds", 8: "boat",
       9: "person", 10: "sky", 11: "bridge", 12: "waterfall", 13: "rock", 14: "grass"}
GRASS, MOUNTAIN, ROCK, TREES = 14, 2, 13, 3
K = {"grass": {GRASS}, "grass+rock": {GRASS, ROCK}, "grass+mountain": {GRASS, MOUNTAIN},
     "grass+mountain+rock": {GRASS, MOUNTAIN, ROCK}}


def quantities(lab):
    """Exact per-variant L, H, G, q, A from an index map (fractions)."""
    F = int(lab.size)
    cnt = np.bincount(lab.ravel().astype(np.int64), minlength=256)
    H = int(cnt[GRASS])
    out = {"F": F, "C": float(Fraction(int(cnt[TREES]), F)), "unlabelled": float(Fraction(int(cnt[0]), F)),
           "mountain": float(Fraction(int(cnt[MOUNTAIN]), F)), "rock": float(Fraction(int(cnt[ROCK]), F)),
           "grass": float(Fraction(H, F)), "out_of_key": int(cnt[15:].sum()), "var": {}}
    for name, cls in K.items():
        L = int(sum(int(cnt[c]) for c in cls))
        q, A = Fraction(L, F), Fraction(H, F)
        G = Fraction(H, L) if L else None
        ident = (A - G * q) if G is not None else None
        out["var"][name] = {"L": L, "H": H, "q": float(q), "A": float(A), "G": (float(G) if G is not None else None),
                            "A_minus_Gq": (str(ident) if ident is not None else None)}
    return out


def defensible(qd):
    v = qd["var"].values()
    Lpos = {x["L"] > 0 for x in v}
    r1 = len(Lpos) == 1
    if r1 and Lpos == {True}:
        r1 = len({x["G"] >= 0.5 for x in v}) == 1
    qs = [x["q"] for x in v]
    r2 = (max(qs) - min(qs)) <= 0.10
    return r1, r2, max(qs) - min(qs)


def key_ok(lab):
    return lab.ndim == 2 and int(lab.max()) <= 14


def boundary(lab):
    b = np.zeros(lab.shape, bool)
    b[:-1, :] |= lab[:-1, :] != lab[1:, :]
    b[:, :-1] |= lab[:, :-1] != lab[:, 1:]
    return b


def grad(img, shape):
    g = np.asarray(img.convert("L").resize((shape[1], shape[0]), Image.BILINEAR), float)
    return np.hypot(ndi.sobel(g, 0), ndi.sobel(g, 1))


def align(lab, gm):
    b = boundary(lab)
    return float(gm[b].mean() / gm.mean()) if b.any() and gm.mean() > 0 else float("nan")


def controls():
    res = {}
    syn = np.zeros((8, 8), np.uint8)
    syn[:2, :] = 10           # 16 sky
    syn[2:4, :] = MOUNTAIN    # 16 mountain
    syn[4, :] = ROCK          # 8 rock
    syn[5:7, :] = GRASS       # 16 grass
    syn[7, :4] = TREES        # 4 trees, 4 unlabelled
    qd = quantities(syn)
    exp = {"grass": (16, 1.0), "grass+rock": (24, Fraction(16, 24)), "grass+mountain": (32, 0.5),
           "grass+mountain+rock": (40, Fraction(16, 40))}
    ok = all(qd["var"][k]["L"] == L and abs(qd["var"][k]["G"] - float(G)) < 1e-15 and
             qd["var"][k]["A_minus_Gq"] == "0" and abs(qd["var"][k]["q"] - L / 64) < 1e-15 for k, (L, G) in exp.items())
    res["known_answer"] = ok
    # wrong denominator variant must differ from H/F. First run used the grass+mountain variant, where q = 1/2
    # makes G(1-q) equal Gq by coincidence, so the control could not fire (2026-12-12 20:3x); the q = 3/8
    # variant is used instead. The control was wrong, not the code under test.
    v = qd["var"]["grass+rock"]
    res["wrong_denominator_differs"] = abs(v["G"] * (1 - v["q"]) - v["A"]) > 1e-9
    bad = syn.copy(); bad[0, 0] = 200
    res["out_of_key_flagged"] = (not key_ok(bad)) and key_ok(syn)
    r1, r2, _ = defensible(qd)
    nm = np.full((8, 8), 10, np.uint8); nm[4:, :] = GRASS
    a1, a2, _ = defensible(quantities(nm))
    hm = np.full((8, 8), 10, np.uint8); hm[4:, :] = MOUNTAIN
    b1, b2, _ = defensible(quantities(hm))
    res["mapping_control_no_ambiguous_defensible"] = a1 and a2
    res["mapping_control_half_mountain_fails_R2"] = not b2
    res["synthetic_main_map_R2_fails"] = not r2   # 24 ambiguous of 64 pixels: width 24/64 > 0.10
    return res


def run_sample(scr, out):
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(scr, "sample12.tsv"))]
    labs, grads, recs = {}, {}, []
    for key, imp, anp in rows:
        tag = key.replace("/", "__")
        im = Image.open(os.path.join(scr, "img", tag + ".jpg")); im.load()
        an = Image.open(os.path.join(scr, "ann", tag + ".png")); an.load()
        lab = np.asarray(an)
        rec = {"key": key, "img_size": list(im.size), "ann_size": list(an.size), "ann_mode": an.mode,
               "same_size": im.size == an.size, "is_512": im.size == (512, 512)}
        rec["key_ok"] = bool(key_ok(lab))
        labs[key] = lab
        grads[key] = im
        recs.append(rec)
    keys = [r["key"] for r in recs]
    for rec in recs:
        k = rec["key"]; lab = labs[k]
        matched = align(lab, grad(grads[k], lab.shape))
        mism = [align(lab, grad(grads[o], lab.shape)) for o in keys if o != k]
        rec["align_matched"] = matched
        rec["align_mismatched_median"] = statistics.median(mism)
        rec["align_beats_median"] = matched > statistics.median(mism)
        rec["align_beats_all"] = matched > max(mism)
        rec["clean"] = bool(rec["same_size"] and rec["key_ok"] and rec["align_beats_median"])
        qd = quantities(lab)
        r1, r2, w = defensible(qd)
        rec.update(q=qd, R1=r1, R2=r2, q_width=w, defensible=bool(r1 and r2))
    n_clean = sum(r["clean"] for r in recs)
    n_def = sum(r["defensible"] for r in recs)
    verdict = "GO" if (n_clean >= 10 and n_def >= 10) else "NO-GO"
    mism_fire = sum(r["align_beats_median"] for r in recs)
    summ = {"n": len(recs), "clean": n_clean, "defensible": n_def, "R1": sum(r["R1"] for r in recs),
            "R2": sum(r["R2"] for r in recs), "verdict": verdict,
            "mismatch_control_fired_in": mism_fire,
            "mismatch_control_fired": mism_fire >= 10}
    json.dump({"summary": summ, "per_pair": recs}, open(os.path.join(out, "t4_sample12.json"), "w"), indent=1)
    return summ, recs


def run_all(anndir, out):
    files = sorted(glob.glob(os.path.join(anndir, "*.png")))
    recs = []
    for f in files:
        lab = np.asarray(Image.open(f))
        if not key_ok(lab):
            recs.append({"file": os.path.basename(f), "key_ok": False}); continue
        qd = quantities(lab)
        r1, r2, w = defensible(qd)
        src = os.path.basename(f).split("__", 1)[-1].split("_")[0]
        v = qd["var"]
        recs.append({"file": os.path.basename(f), "key_ok": True, "src": src, "R1": r1, "R2": r2, "q_width": w,
                     "grass": qd["grass"], "mountain": qd["mountain"], "rock": qd["rock"],
                     "unlabelled": qd["unlabelled"], "C": qd["C"], "size": list(lab.shape),
                     "L_pos_strict": v["grass"]["L"] > 0, "L_pos_incl": v["grass+mountain+rock"]["L"] > 0,
                     "q_min": v["grass"]["q"], "q_max": v["grass+mountain+rock"]["q"],
                     "G_strict": v["grass"]["G"], "G_incl": v["grass+mountain+rock"]["G"]})
    json.dump(recs, open(os.path.join(out, "t4_all_annotations.json"), "w"))
    return recs


if __name__ == "__main__":
    c = controls()
    print("controls", c)
    if not all(c.values()):
        sys.exit("a control did not fire; stop")
    if sys.argv[1] == "--all":
        recs = run_all(sys.argv[2], sys.argv[3])
        ok = [r for r in recs if r["key_ok"]]
        print("annotations", len(recs), "key_ok", len(ok))
        print("R1", sum(r["R1"] for r in ok), "R2", sum(r["R2"] for r in ok),
              "both", sum(r["R1"] and r["R2"] for r in ok))
    else:
        s, recs = run_sample(sys.argv[1], sys.argv[2])
        print(json.dumps(s))
        for r in recs:
            v = r["q"]["var"]
            print(r["key"], "clean", r["clean"], "sz", r["ann_size"], "align %.2f vs %.2f" % (r["align_matched"], r["align_mismatched_median"]),
                  "R1", r["R1"], "R2", r["R2"], "qw %.3f" % r["q_width"],
                  "grass %.3f mtn %.3f rock %.3f unl %.3f C %.3f" % (r["q"]["grass"], r["q"]["mountain"], r["q"]["rock"], r["q"]["unlabelled"], r["q"]["C"]))
