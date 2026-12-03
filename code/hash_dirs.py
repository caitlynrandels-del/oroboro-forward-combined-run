#!/usr/bin/env python3
"""Hash protected folders (read-only). Excludes __pycache__ only. Usage: hash_dirs.py out.json"""
import os, sys, json, hashlib
DIRS = ["oroboro-metastasis-wall", "inverse-backwards-run", "oroboro-metastasis-ecosystem", "oroboro-metastasis-ecosystem-bio",
        "oroboro-multidb-sim-v3", "oroboro-multidb-sim-v4", "oroboro-launcher", "oroboro-research", "oroboro-prevention-sim",
        "oroboro-metastasis-sim"]
def dh(d):
    H = hashlib.sha256(); n = 0
    for root, ds, fs in os.walk(d):
        ds[:] = sorted(x for x in ds if x != "__pycache__")
        for f in sorted(fs):
            p = os.path.join(root, f)
            if os.path.islink(p) or not os.path.isfile(p): continue
            H.update(os.path.relpath(p, d).encode())
            with open(p, "rb") as fh:
                for ch in iter(lambda: fh.read(1 << 20), b""): H.update(ch)
            n += 1
    return dict(sha256=H.hexdigest(), files=n)
out = {d: dh("/workspace/" + d) for d in DIRS if os.path.isdir("/workspace/" + d)}
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps({k: v["files"] for k, v in out.items()}))
