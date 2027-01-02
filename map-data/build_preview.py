#!/usr/bin/env python3
"""Embed buildings.json and roads.json into preview_template.html -> preview.html (works from file://)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def embed(name):
    d = json.load(open(os.path.join(HERE, name)))
    s = json.dumps(d, separators=(",", ":"), ensure_ascii=False)
    return s.replace("</", "<\\/")
tpl = open(os.path.join(HERE, "preview_template.html")).read()
html = tpl.replace("__BUILDINGS__", embed("buildings.json")).replace("__ROADS__", embed("roads.json"))
open(os.path.join(HERE, "preview.html"), "w").write(html)
print("wrote preview.html", len(html), "bytes")
