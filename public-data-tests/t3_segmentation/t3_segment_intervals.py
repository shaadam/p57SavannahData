"""P57 test 3 step 2: can an off-the-shelf ADE20K segmenter give per-painting U, T, G, q and identification
intervals under Propositions 2 and 4?  Feasibility run on 20 Met public-domain landscapes (t3_met_objects.json).

Model: nvidia/segformer-b4-finetuned-ade-512-512 (Hugging Face; ADE20K, 150 scene classes), CPU, one thread.
Class groups (declared before the run; the two LAND and two H variants make a coding interval):
  SKY     sky
  TREE    tree, palm
  STRUCT  building, house, hovel, tower, skyscraper, wall, fence, bridge
  LAND strict     earth, grass, field, sand, path, road, dirt track, sidewalk, land
  LAND inclusive  LAND strict + mountain, hill, rock
  H strict        grass, field          H inclusive  H strict + plant
Per painting, over the 2 x 2 variants: q = L/F, G = H/L, A = H/F (min-max interval); C = tree/F;
U = L (visible open ground); hidden ground T lies in [0, Tmax] with two declared bounds:
  Tmax_loose = all TREE+STRUCT pixels; Tmax_col = TREE+STRUCT pixels at or below the highest LAND pixel of the
  same column (hidden ground cannot sit above the visible horizon in that column, a declared convention).
Legacy O = U/(U+T) lies in [U/(U+Tmax), 1]; O >= 0.50 holds for certain iff Tmax <= U (Proposition 2 remark),
  else unresolved.
N proxy = tree four-components of at least 0.1% of F (semantic masks merge touching crowns, so this undercounts);
  D (crowns apart) is not measurable from a semantic mask, so a positive verdict is never definite.
Legacy verdict per painting: definite negative when some component fails at every variant (G max < 0.50, C
  outside 0.05-0.40, L = 0 under both LAND variants, or no tree pixels); unresolved otherwise; then the
  Proposition 4 interval [y/J, (y+u)/J] over the J = 20 frame.
Controls:
  known-answer: a synthetic label map with exact U, T, G, q (must reproduce exactly);
  positive: segmenting each painting after a 0.75 down-and-up resize must agree with the original on >= 80% of
    pixels for the five groups (stability to a small edit);
  negative (must fire): segmenting a pixel-shuffled copy must agree on < 50% of pixels;
  descriptive: share of LAND (inclusive) pixels in the lower half, original vs upside-down copy.
Usage: P57_SEG_MODEL=<folder> python -I t3_segment_intervals.py <imgdir> <outdir>
(the run of 2026-12-10 loaded config.json, preprocessor_config.json and pytorch_model.bin, sha256 bd272711...,
 fetched with curl from huggingface.co/nvidia/segformer-b4-finetuned-ade-512-512, because the hub client
 failed the sandbox certificate check)
"""
import glob
import json
import os
import sys

import numpy as np
import torch
from PIL import Image
from scipy import ndimage as ndi
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

torch.set_num_threads(1)
imgdir, out = sys.argv[1], sys.argv[2]
MODEL = os.environ.get("P57_SEG_MODEL", "nvidia/segformer-b4-finetuned-ade-512-512")  # local folder of the same files when the hub client cannot reach the host
proc = SegformerImageProcessor.from_pretrained(MODEL)
model = SegformerForSemanticSegmentation.from_pretrained(MODEL).eval()
names = {i: n for i, n in model.config.id2label.items()}
byname = {}
for i, n in names.items():
    for part in n.split(";"):
        byname.setdefault(part.strip(), int(i))


def ids(*ns):
    found = [byname[n] for n in ns if n in byname]
    return np.array(found, int), [n for n in ns if n not in byname]


GROUPS = {
    "SKY": ("sky",), "TREE": ("tree", "palm"),
    "STRUCT": ("building", "house", "hovel", "tower", "skyscraper", "wall", "fence", "bridge"),
    "LAND_s": ("earth", "grass", "field", "sand", "path", "road", "dirt track", "sidewalk", "land"),
    "LAND_i": ("earth", "grass", "field", "sand", "path", "road", "dirt track", "sidewalk", "land", "mountain", "hill", "rock"),
    "H_s": ("grass", "field"), "H_i": ("grass", "field", "plant"),
}
GID, missing = {}, {}
for g, ns in GROUPS.items():
    GID[g], missing[g] = ids(*ns)


def segment(img):
    with torch.no_grad():
        x = proc(images=img, return_tensors="pt")
        logits = model(**x).logits
        up = torch.nn.functional.interpolate(logits, size=img.size[::-1], mode="bilinear", align_corners=False)
    return up.argmax(1)[0].numpy()


def group_map(lab):
    g = np.zeros(lab.shape, np.int8)  # 0 other, 1 sky, 2 tree, 3 struct, 4 land(inclusive)
    g[np.isin(lab, GID["SKY"])] = 1
    g[np.isin(lab, GID["TREE"])] = 2
    g[np.isin(lab, GID["STRUCT"])] = 3
    g[np.isin(lab, GID["LAND_i"])] = 4
    return g


def quantities(lab):
    F = lab.size
    tree = np.isin(lab, GID["TREE"]); occ = tree | np.isin(lab, GID["STRUCT"])
    res = dict(F=int(F), C=float(tree.sum() / F), sky=float(np.isin(lab, GID["SKY"]).sum() / F))
    var = {}
    for lv in ("LAND_s", "LAND_i"):
        land = np.isin(lab, GID[lv]); L = int(land.sum())
        # column-bounded hidden-ground bound: occluders at or below the top LAND pixel of each column
        top = np.where(land.any(0), land.argmax(0), lab.shape[0])
        rows = np.arange(lab.shape[0])[:, None]
        tcol = int((occ & (rows >= top[None, :])).sum())
        for hv in ("H_s", "H_i"):
            H = int((np.isin(lab, GID[hv]) & land).sum())
            var[(lv, hv)] = dict(L=L, H=H, q=L / F, G=(H / L if L else None), A=H / F,
                                 Tmax_loose=int(occ.sum()), Tmax_col=tcol)
    qs = [v["q"] for v in var.values()]; As = [v["A"] for v in var.values()]
    Gs = [v["G"] for v in var.values() if v["G"] is not None]
    res.update(q=(min(qs), max(qs)), A=(min(As), max(As)), G=(min(Gs), max(Gs)) if Gs else None)
    Us = [var[(lv, "H_s")]["L"] for lv in ("LAND_s", "LAND_i")]
    for tb in ("Tmax_loose", "Tmax_col"):
        lo = [var[(lv, "H_s")]["L"] / (var[(lv, "H_s")]["L"] + var[(lv, "H_s")][tb]) if var[(lv, "H_s")]["L"] else None
              for lv in ("LAND_s", "LAND_i")]
        lo = [x for x in lo if x is not None]
        res[f"O_low_{tb}"] = min(lo) if lo else None
        res[f"O50_{tb}"] = ("undefined" if not lo else "holds" if min(lo) >= 0.5 else "unresolved")
    lab4, n = ndi.label(tree, structure=ndi.generate_binary_structure(2, 1))
    sz = np.bincount(lab4.ravel())[1:] if n else np.array([])
    res["N_proxy"] = int((sz >= 0.001 * F).sum())
    # legacy verdict
    neg = []
    if all(u == 0 for u in Us): neg.append("no visible ground (L=0 both variants)")
    if res["G"] is not None and res["G"][1] < 0.5: neg.append("G<0.50 at every variant")
    if not (0.05 <= res["C"] <= 0.40): neg.append("C outside 0.05-0.40")
    if tree.sum() == 0: neg.append("no tree pixels")
    res["verdict"] = "negative" if neg else "unresolved"
    res["why"] = neg if neg else ["D not measurable from a semantic mask" + ("; N proxy < 3 (may undercount)" if res["N_proxy"] < 3 else "")]
    return res


def synthetic_control():
    # 100x100: rows 0-39 sky, rows 40-99 ground; ground rows 40-69 grass, 70-99 earth; a 10x10 tree at rows 50-59
    sky, tree, grass, earth = byname["sky"], byname["tree"], byname["grass"], byname["earth"]
    lab = np.full((100, 100), sky)
    lab[40:70] = grass; lab[70:] = earth; lab[50:60, 10:20] = tree
    r = quantities(lab)
    L = 60 * 100 - 100; H = 30 * 100 - 100
    exp = dict(q=L / 10000, G=H / L, A=H / 10000, C=0.01, O_low=L / (L + 100))
    ok = (abs(r["q"][0] - exp["q"]) < 1e-12 and abs(r["G"][0] - exp["G"]) < 1e-12 and abs(r["A"][0] - exp["A"]) < 1e-12
          and abs(r["C"] - 0.01) < 1e-12 and abs(r["O_low_Tmax_col"] - exp["O_low"]) < 1e-12 and r["O50_Tmax_col"] == "holds")
    # wrong variant: a tree above the horizon (rows 10-19) hides no ground under the column bound
    lab2 = lab.copy(); lab2[50:60, 10:20] = grass; lab2[10:20, 10:20] = tree
    r2 = quantities(lab2)
    fires = r2["O_low_Tmax_col"] == 1.0 and r2["O_low_Tmax_loose"] < 1.0
    return ok, fires, r, exp


def main():
    ok, fires, r, exp = synthetic_control()
    print("missing class names:", {k: v for k, v in missing.items() if v})
    print("synthetic known-answer:", ok, "| column-bound control (tree in sky hides no ground):", fires)
    if not (ok and fires):
        sys.exit(2)
    objs = {str(o["objectID"]): o for o in json.load(open(f"{out}/t3_met_objects.json"))}
    rng = np.random.default_rng(57)
    recs = []
    for fn in sorted(glob.glob(f"{imgdir}/met_*.jpg")):
        oid = os.path.basename(fn)[4:-4]
        img = Image.open(fn).convert("RGB")
        lab = segment(img)
        g0 = group_map(lab)
        small = img.resize((int(img.width * 0.75), int(img.height * 0.75)), Image.BILINEAR).resize(img.size, Image.BILINEAR)
        agree_resize = float((group_map(segment(small)) == g0).mean())
        arr = np.asarray(img).reshape(-1, 3).copy(); rng.shuffle(arr)
        agree_shuffle = float((group_map(segment(Image.fromarray(arr.reshape(img.height, img.width, 3)))) == g0).mean())
        flip = img.transpose(Image.FLIP_TOP_BOTTOM)
        gf = group_map(segment(flip))
        h = img.height // 2
        low = lambda g: float((g[h:] == 4).sum() / max((g == 4).sum(), 1))
        q = quantities(lab)
        q.update(objectID=oid, title=objs[oid]["title"], artist=objs[oid]["artist"], W=img.width, H=img.height,
                 agree_resize=agree_resize, agree_shuffle=agree_shuffle, land_lower_half=low(g0), land_lower_half_flipped=low(gf))
        recs.append(q)
        print(oid, q["verdict"], "q", np.round(q["q"], 3), "G", None if q["G"] is None else np.round(q["G"], 3),
              "C %.3f" % q["C"], "O_low_col", None if q["O_low_Tmax_col"] is None else round(q["O_low_Tmax_col"], 3),
              "resize %.2f shuffle %.2f" % (agree_resize, agree_shuffle), flush=True)
    json.dump(recs, open(f"{out}/t3_per_painting.json", "w"), indent=1)


if __name__ == "__main__":
    main()
