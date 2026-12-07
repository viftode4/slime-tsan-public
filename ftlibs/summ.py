# usage: python summ.py LOG...   one entry per distinct TSan report with a frame inside a site-packages extension module (made by SLIME)
import re, sys, collections
sig = collections.OrderedDict()
for fn in sys.argv[1:]:
    t = open(fn, errors="replace").read()
    for blk in re.split(r"(?=WARNING: ThreadSanitizer)", t)[1:]:
        kind = re.sub(r" \(pid=\d+\)", "", blk.split("\n", 1)[0])
        frames = re.findall(r"^\s+#\d+ (.*?) \(([^()\s]+)\+0x[0-9a-f]+\)\s*$", blk, re.M)
        ext = [(f.strip(), m.rsplit("/", 1)[-1]) for f, m in frames if "site-packages/" in m]
        if not ext: continue
        s = (kind, tuple(ext[:4]))
        d = sig.setdefault(s, [0, fn]); d[0] += 1
for (kind, fr), (n, fn) in sig.items():
    print(f"{n:4d}x {kind}\n      " + "\n      ".join(f"{f} [{m}]" for f, m in fr) + f"\n      first in {fn}")
print("DISTINCT-EXT-REPORTS", len(sig))
