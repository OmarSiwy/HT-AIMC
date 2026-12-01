#!/usr/bin/env python3
"""usage: oa.py name "title words"  -> web/oa_<name>.json ; prints the best matches with DOI and abstract (OpenAlex, no key, no contact)."""
import sys, json, urllib.parse, urllib.request, os
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name, q = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
u = "https://api.openalex.org/works?per-page=%d&search=%s" % (n, urllib.parse.quote(q))
req = urllib.request.Request(u, headers={"User-Agent": "research-reader"})
raw = urllib.request.urlopen(req, timeout=40).read()
open(os.path.join(S, "web", "oa_%s.json" % name), "wb").write(raw)
for w in json.loads(raw).get("results", []):
    inv = w.get("abstract_inverted_index") or {}
    words = sorted((p, t) for t, ps in inv.items() for p in ps)
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
    print("##", name, "|", w.get("title"), "|", w.get("publication_year"), "|", src, "|", w.get("doi"))
    print("   ABSTRACT:", " ".join(t for _, t in words) if words else "(none in OpenAlex)")
