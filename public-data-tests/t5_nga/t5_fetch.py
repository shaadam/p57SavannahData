"""P57 test 5 fetch (run 2026-12-13b s57): download the six pinned NGA open-data tables and check their hashes.

Usage: python3 -I t5_fetch.py <scratch dir>
Then:  python3 -I t5_nga_frame.py <scratch dir> out ; python3 -I t5b_landscape_definitions.py <scratch dir> out
Hashes are those of t5_provenance.tsv (run 2026-12-12x c57); a mismatch stops the script. CC0 1.0; nothing
fetched is committed.
"""
import hashlib
import os
import sys
import urllib.request

REV = "940b8eefcb1adc7cc23ee383a5843599017412ff"
RAW = f"https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/{REV}/data/"
HERE = os.path.dirname(os.path.abspath(__file__))


def expected():
    out = {}
    for line in open(os.path.join(HERE, "t5_provenance.tsv")):
        f = line.rstrip("\n").split("\t")
        if len(f) >= 2 and f[0].startswith("data/"):
            out[f[0][5:]] = f[1]
    return out


def main(scr):
    os.makedirs(scr, exist_ok=True)
    exp = expected()
    for name, sha in exp.items():
        dest = os.path.join(scr, name)
        for attempt in range(4):
            if not os.path.exists(dest):
                try:
                    urllib.request.urlretrieve(RAW + name, dest + ".part")
                    os.replace(dest + ".part", dest)
                except Exception:
                    if os.path.exists(dest + ".part"):
                        os.remove(dest + ".part")
                    continue
            break
        got = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        print(name, "OK" if got == sha else "MISMATCH " + got)
        if got != sha:
            sys.exit("hash mismatch")


if __name__ == "__main__":
    main(sys.argv[1])
