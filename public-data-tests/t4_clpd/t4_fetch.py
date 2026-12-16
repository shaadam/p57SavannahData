"""P57 test 4 fetch (run 2026-12-13b s57): download the pinned CLPD files that t4_clpd_gonogo.py reads.

Usage: python3 -I t4_fetch.py <scratch dir>
Writes <scratch>/files.json (file list at the pinned commit), <scratch>/sample12.tsv, <scratch>/img/ and
<scratch>/ann/ (the 12 seed-57 pairs) and <scratch>/all_ann/ (all annotation PNGs, named <split>__<basename>.png).
Then: python3 -I t4_clpd_gonogo.py <scratch> out ; python3 -I t4_clpd_gonogo.py --all <scratch>/all_ann <scratch>
Nothing fetched is committed (licence CC BY-NC 4.0). Three download threads at most (machine cap).
"""
import json
import os
import random
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

REV = "54cba6131985352b643d11394663a214dc008c51"
API = f"https://huggingface.co/api/datasets/Rane7/CLP_dataset/tree/{REV}?recursive=true"
RAW = f"https://huggingface.co/datasets/Rane7/CLP_dataset/resolve/{REV}/"


def listing():
    url, out = API, []
    while url:
        for attempt in range(4):
            try:
                r = urllib.request.urlopen(url, timeout=60)
                page = json.loads(r.read())
                break
            except Exception:
                if attempt == 3:
                    raise
        out += page
        m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link", ""))
        url = m.group(1) if m else None
    return [x["path"] for x in out if x.get("type") == "file"]


def get(args):
    path, dest = args
    if os.path.exists(dest):
        return dest
    for attempt in range(6):
        try:
            data = urllib.request.urlopen(RAW + path, timeout=60).read()
            open(dest, "wb").write(data)
            return dest
        except Exception:  # retry with back-off (rate limits)
            time.sleep(2 ** attempt)
    raise RuntimeError("failed " + path)


def main(scr):
    for d in ("img", "ann", "all_ann"):
        os.makedirs(os.path.join(scr, d), exist_ok=True)
    files = listing()
    json.dump(files, open(os.path.join(scr, "files.json"), "w"))
    imgs, anns = {}, {}
    for p in files:
        m = re.match(r"clp2k/(images|annotations)/(training|validation)/([^/]+)\.(jpg|png)$", p)
        if m:
            (imgs if m.group(1) == "images" else anns)[m.group(2) + "/" + m.group(3)] = p
    pairs = sorted(set(imgs) & set(anns))
    print("pairs", len(pairs))
    s12 = random.Random(57).sample(pairs, 12)
    with open(os.path.join(scr, "sample12.tsv"), "w") as f:
        for k in s12:
            f.write(f"{k}\t{imgs[k]}\t{anns[k]}\n")
    jobs = []
    for k in s12:
        tag = k.replace("/", "__")
        jobs += [(imgs[k], os.path.join(scr, "img", tag + ".jpg")), (anns[k], os.path.join(scr, "ann", tag + ".png"))]
    for k in pairs:
        jobs.append((anns[k], os.path.join(scr, "all_ann", k.replace("/", "__") + ".png")))
    with ThreadPoolExecutor(3) as ex:
        n = sum(1 for _ in ex.map(get, jobs))
    print("fetched", n)


if __name__ == "__main__":
    main(sys.argv[1])
