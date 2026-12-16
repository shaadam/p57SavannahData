"""P57 test 3 step 1: pick 20 public-domain Met European landscape paintings and fetch their small images.
Rule (fixed before looking at any image): Met API v1.1 search departmentId=11 (European Paintings), hasImages,
isPublicDomain, q=landscape, in the API's returned order; keep an object when isPublicDomain is true,
classification is Paintings, primaryImageSmall is set, and the title contains 'landscape' (case-insensitive);
stop at 20.  Images go to a scratch folder and are not committed (CC0 under Met Open Access, but the repo holds
no third-party images); the object list with URLs is written to the output folder.
Usage: python3 t3_fetch_met.py <search.json> <imgdir> <outdir>
"""
import json
import sys
import time
import urllib.request

search, imgdir, out = sys.argv[1:4]
ids = json.load(open(search))["objectIDs"]
keep, seen = [], 0
for oid in ids:
    seen += 1
    with urllib.request.urlopen(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}", timeout=60) as r:
        o = json.load(r)
    time.sleep(0.1)
    if not (o.get("isPublicDomain") and o.get("classification") == "Paintings" and o.get("primaryImageSmall")
            and "landscape" in o.get("title", "").lower()):
        continue
    fn = f"{imgdir}/met_{oid}.jpg"
    for attempt in range(4):  # the image host sometimes cuts a transfer short (first run, 2026-12-10)
        try:
            urllib.request.urlretrieve(o["primaryImageSmall"], fn)
            break
        except urllib.error.ContentTooShortError:
            time.sleep(2)
    else:
        print("image fetch failed, skipped", oid); continue
    keep.append(dict(objectID=oid, title=o["title"], artist=o.get("artistDisplayName"), date=o.get("objectDate"),
                     medium=o.get("medium"), image=o["primaryImageSmall"], url=o.get("objectURL")))
    if len(keep) == 20:
        break
json.dump(keep, open(f"{out}/t3_met_objects.json", "w"), indent=1)
print(f"kept {len(keep)} after reading {seen} of {len(ids)} returned ids (search total in file)")
for k in keep:
    print(k["objectID"], k["artist"], "|", k["title"], "|", k["date"])
