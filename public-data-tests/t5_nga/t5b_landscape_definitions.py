"""P57 test 5b (run 2026-12-12x c57), POST HOC, labelled as such: how much the Dutch 1640-1680 landscape frame J
depends on which metadata field defines "landscape". Written after t5_nga_frame.py returned NO-GO (J = 10 under
the pre-stated Theme-term rule). It does not change that verdict; it measures the eligibility sensitivity that
Proposition 4's closing remark names ("changing eligibility ... changes the denominator").
Usage: python3 -I t5b_landscape_definitions.py <csv dir> <outdir>
Definitions (each applied to Dutch-artist paintings with both dates inside 1640-1680, units as in t5):
  theme      objects_terms termType 'Theme', term contains 'landscape' (the pre-stated rule)
  browse     objects_terms visualBrowserTheme == 'landscape' (the museum's normalised web theme)
  title      title contains one of a fixed word list (below), case-insensitive
  keyword    objects_terms termType 'Keyword', term contains 'landscape' (added after reading two records:
             Hobbema's A Wooded Landscape, 1937.1.61, carries Landscape as a Keyword, not a Theme)
Control (must fire): the definitions must not all give the same set; a definition applied to a shuffled
title column must give a set whose overlap with 'theme' is lower than the real title set's overlap.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t5_nga_frame as T  # noqa: E402

WORDS = "landscape|river|dune|view of|forest|wood|road|winter|meadow|pasture|panorama|waterfall"
d, out = sys.argv[1], sys.argv[2]
rd = lambda n: pd.read_csv(os.path.join(d, n + ".csv"), low_memory=False)
o, im, a, t, oc, c = [rd(n) for n in ["objects", "published_images", "object_associations", "objects_terms",
                                       "objects_constituents", "constituents"]]
u = T.build(o, im, a, t, oc, c)
dp = u[(u["classification"] == "Painting") & u["nat"].str.contains("Dutch", case=False)]
st = T.date_status(dp, 1640, 1680)
de = dp[st == "eligible"]
browse_ids = set(t.loc[t["visualbrowsertheme"] == "landscape", "objectid"].astype(int))
sets = {"theme": set(de.loc[de["landscape"], "objectid"]),
        "browse": set(de.loc[de["objectid"].isin(browse_ids), "objectid"]),
        "title": set(de.loc[de["title"].str.contains(WORDS, case=False, na=False), "objectid"]),
        "keyword": set(de["objectid"]) & set(t.loc[(t["termtype"] == "Keyword") & t["term"].str.contains(
            "landscape", case=False, na=False), "objectid"].astype(int))}
res = {"dutch_paintings": len(dp), "date_status": st.value_counts().to_dict(), "date_eligible": len(de)}
for k, s in sets.items():
    sub = de[de["objectid"].isin(s)]
    res[k] = {"J": len(s), "with_image": int((sub["n_img"] > 0).sum()), "with_open_image": int((sub["n_open"] > 0).sum())}
res["union"] = len(set.union(*sets.values()))
res["intersection"] = len(set.intersection(*sets.values()))
res["pairwise_overlap"] = {f"{x}&{y}": len(sets[x] & sets[y]) for x in sets for y in sets if x < y}
rng = np.random.default_rng(57)
sh = de.assign(title=rng.permutation(de["title"].values))
sh_set = set(sh.loc[sh["title"].str.contains(WORDS, case=False, na=False), "objectid"])
res["control_definitions_differ"] = len({frozenset(s) for s in sets.values()}) > 1
res["control_shuffled_title_overlap_with_theme"] = len(sh_set & sets["theme"])
res["control_shuffle_fires"] = len(sh_set & sets["theme"]) < len(sets["title"] & sets["theme"])
de.assign(theme=de["objectid"].isin(sets["theme"]), browse=de["objectid"].isin(sets["browse"]),
          title_words=de["objectid"].isin(sets["title"]), keyword=de["objectid"].isin(sets["keyword"]))[
    ["objectid", "accessionnum", "attribution", "title", "displaydate", "theme", "browse", "title_words", "keyword",
     "n_img", "n_open"]
].query("theme or browse or title_words or keyword").to_csv(os.path.join(out, "t5b_landscape_definitions.tsv"), sep="\t", index=False)
json.dump(res, open(os.path.join(out, "t5b_summary.json"), "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
