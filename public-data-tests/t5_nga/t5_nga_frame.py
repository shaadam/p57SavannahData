"""P57 test 5: National Gallery of Art open-data accession frame.

Protocol: PROTOCOL.md in this folder (committed 6094a2e before any data CSV was opened).
Usage: python3 -I t5_nga_frame.py <dir with the six CSVs at commit 940b8eef> <outdir>
One clarification of the protocol, made while writing this script and before any count was printed: a unit
with a missing beginYear or endYear counts as eligibility-unresolved (the protocol named only overlapping spans).
Controls run first and stop the script if one fails to fire.
"""
import json
import os
import sys

import pandas as pd


def build(objects, images, assoc, terms, oc, cons):
    o = objects.copy()
    o["objectid"] = o["objectid"].astype(int)
    insep = assoc[assoc["relationship"].str.lower() == "inseparable"]
    child2parent = dict(zip(insep["childobjectid"].astype(int), insep["parentobjectid"].astype(int)))
    units = o[(o["accessioned"] == 1) & (o["isvirtual"] == 0) & (~o["objectid"].isin(child2parent))].copy()
    # images: map a child's images to its parent unit (follow chains)
    def top(i):
        seen = set()
        while i in child2parent and i not in seen:
            seen.add(i); i = child2parent[i]
        return i
    im = images.dropna(subset=["depictstmsobjectid"]).copy()
    im["unit"] = im["depictstmsobjectid"].astype(int).map(top)
    g = im.groupby("unit")
    units["n_img"] = units["objectid"].map(g.size()).fillna(0).astype(int)
    units["n_open"] = units["objectid"].map(g["openaccess"].sum()).fillna(0).astype(int)
    # artist nationalities
    art = oc[oc["roletype"].str.lower() == "artist"][["objectid", "constituentid"]]
    art = art.merge(cons[["constituentid", "nationality"]], on="constituentid", how="left")
    nat = art.groupby("objectid")["nationality"].apply(lambda s: " | ".join(sorted(set(str(x) for x in s if pd.notna(x)))))
    units["nat"] = units["objectid"].map(nat).fillna("")
    th = terms[(terms["termtype"] == "Theme") & terms["term"].str.contains("landscape", case=False, na=False)]
    units["landscape"] = units["objectid"].isin(set(th["objectid"].astype(int)))
    return units


def date_status(u, lo, hi):
    b, e = u["beginyear"], u["endyear"]
    inside = (b >= lo) & (e <= hi)
    overlap = (b <= hi) & (e >= lo)
    missing = b.isna() | e.isna()
    return pd.Series(["eligible" if (not m and i) else "unresolved" if (m or ov) else "out"
                      for i, ov, m in zip(inside, overlap, missing)], index=u.index)


def stratum(units, cls, natword, lo, hi):
    u = units
    if cls:
        u = u[u["classification"] == cls]
    if natword:
        u = u[u["nat"].str.contains(natword, case=False)]
    u = u[u["landscape"]] if lo is not None else u
    if lo is not None:
        st = date_status(u, lo, hi)
        el, un = u[st == "eligible"], u[st == "unresolved"]
    else:
        el, un = u, u.iloc[0:0]
    J = len(el)
    return {"J": J, "eligibility_unresolved": len(un),
            "with_image": int((el["n_img"] > 0).sum()), "with_open_image": int((el["n_open"] > 0).sum()),
            "more_than_one_image": int((el["n_img"] > 1).sum()), "no_image": int((el["n_img"] == 0).sum()),
            "image_rows": int(el["n_img"].sum()),
            "image_rows_per_unit": (float(el["n_img"].sum()) / J) if J else None}, el, un


def toy():
    objects = pd.DataFrame({"objectid": [1, 2, 3, 4], "accessioned": [1, 1, 1, 1], "isvirtual": [0, 0, 0, 1],
                            "classification": ["Painting"] * 4, "beginyear": [1650, 1660, 1650, 1650],
                            "endyear": [1655, 1690, 1655, 1655]})
    images = pd.DataFrame({"depictstmsobjectid": [1, 1, 3], "openaccess": [1, 0, 1]})
    assoc = pd.DataFrame({"parentobjectid": [1], "childobjectid": [3], "relationship": ["inseparable"]})
    terms = pd.DataFrame({"termid": [1, 2], "objectid": [1, 2], "termtype": ["Theme", "Theme"],
                          "term": ["Landscape", "Landscape"]})
    oc = pd.DataFrame({"objectid": [1, 2], "constituentid": [9, 9], "roletype": ["artist", "artist"]})
    cons = pd.DataFrame({"constituentid": [9], "nationality": ["Dutch"]})
    u = build(objects, images, assoc, terms, oc, cons)
    s0, _, _ = stratum(u, "Painting", None, None, None)
    s1, _, _ = stratum(u, "Painting", "Dutch", 1640, 1680)
    ok = (s0["J"] == 2 and s0["with_image"] == 1 and s0["image_rows"] == 3 and s0["no_image"] == 1
          and s0["image_rows_per_unit"] == 1.5 and s1["J"] == 1 and s1["eligibility_unresolved"] == 1
          and s1["more_than_one_image"] == 1)
    wrong_rows_as_units = s0["image_rows"] != s0["J"]
    return ok, wrong_rows_as_units


def main(d, out):
    ok, wr = toy()
    print("toy known-answer", ok, "| toy rows-as-units differs", wr)
    if not (ok and wr):
        sys.exit("toy control failed; stop")
    rd = lambda n, **k: pd.read_csv(os.path.join(d, n + ".csv"), low_memory=False, **k)
    objects = rd("objects"); images = rd("published_images"); assoc = rd("object_associations")
    terms = rd("objects_terms"); oc = rd("objects_constituents"); cons = rd("constituents")
    res = {"rows": {"objects": len(objects), "published_images": len(images), "object_associations": len(assoc),
                    "objects_terms": len(terms)},
           "relationship_values": assoc["relationship"].value_counts().to_dict(),
           "isvirtual_values": objects["isvirtual"].value_counts().to_dict(),
           "accessioned_values": objects["accessioned"].value_counts().to_dict()}
    units = build(objects, images, assoc, terms, oc, cons)
    res["units_all"] = len(units)
    strata = {"S0 all paintings": ("Painting", None, None, None),
              "S1 Dutch landscape paintings 1640-1680": ("Painting", "Dutch", 1640, 1680),
              "S2 Chinese landscapes 1700-1750 (any classification)": (None, "Chinese", 1700, 1750),
              "S3 Japanese landscape prints 1830-1860": ("Print", "Japanese", 1830, 1860)}
    keep = {}
    for name, a in strata.items():
        s, el, un = stratum(units, *a)
        res[name] = s; keep[name] = (el, un)
    # extra descriptive: any-date Chinese and Japanese works and landscapes
    for natw in ("Chinese", "Japanese"):
        u = units[units["nat"].str.contains(natw, case=False)]
        res[f"{natw} artist units, any date"] = {"all": len(u), "landscape theme": int(u["landscape"].sum()),
                                                  "by classification": u["classification"].value_counts().head(6).to_dict()}
    s0 = res["S0 all paintings"]
    # wrong-variant controls on real data
    res["control_rows_as_units_differs"] = s0["image_rows"] != s0["J"]
    res["control_image_first_frame_differs"] = s0["with_image"] != s0["J"]
    # positive record and planted record
    v = units[units["accessionnum"] == "1942.9.97"]
    s1_ids = set(keep["S1 Dutch landscape paintings 1640-1680"][0]["objectid"])
    if len(v) == 1:
        r = v.iloc[0]
        res["positive_record"] = {"title": r["title"], "attribution": r["attribution"], "classification": r["classification"],
                                  "nat": r["nat"], "begin": r["beginyear"], "end": r["endyear"],
                                  "in_S1": int(r["objectid"]) in s1_ids, "landscape": bool(r["landscape"]),
                                  "n_img": int(r["n_img"]), "n_open": int(r["n_open"])}
        pr = res["positive_record"]
        res["control_positive_record"] = (pr["classification"] == "Painting" and "Dutch" in pr["nat"]
                                          and pr["begin"] >= 1640 and pr["end"] <= 1680 and not pr["in_S1"])
    else:
        res["positive_record"] = f"found {len(v)} rows"; res["control_positive_record"] = False
    res["control_planted_absent"] = int((objects["accessionnum"] == "9999.99.999").sum()) == 0
    # go/no-go
    a = s0["no_image"] > 0
    b = res["S1 Dutch landscape paintings 1640-1680"]["J"] >= 12
    res["criterion_a_painting_without_image_exists"] = bool(a)
    res["criterion_b_S1_J_at_least_12"] = bool(b)
    res["verdict"] = ("GO" if (a and b) else "GO, image independence unconfirmed" if b else "NO-GO")
    # S1 listing (identifiers and metadata only, CC0)
    el, un = keep["S1 Dutch landscape paintings 1640-1680"]
    cols = ["objectid", "accessionnum", "attribution", "title", "displaydate", "beginyear", "endyear", "n_img", "n_open"]
    pd.concat([el[cols].assign(eligibility="eligible"), un[cols].assign(eligibility="unresolved")]).to_csv(
        os.path.join(out, "t5_S1_frame.tsv"), sep="\t", index=False)
    json.dump(res, open(os.path.join(out, "t5_summary.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
