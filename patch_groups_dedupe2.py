#!/usr/bin/env python3
"""Groups tab: merge rows only when they are the SAME restaurant at the same address (an ownership change), not
two different restaurants in one building (e.g. Hudson House and D.L. Mack's at 3699 McKinney Ave).
Run from the repo root: python patch_groups_dedupe2.py"""
import sys
PATH = "static/texas_alcohol_explorer.html"
with open(PATH, "r", encoding="utf-8", newline="") as f:
    html = f.read()
crlf = "\r\n" in html
html = html.replace("\r\n", "\n")
changed = 0
def apply(old, new, label):
    global html, changed
    n = html.count(old)
    if n != 1:
        sys.exit(f"ABORT: expected 1 occurrence of [{label}], found {n}. No changes written.")
    html = html.replace(old, new); changed += 1
apply("""    seenAddr[ak] = 1; total += v.t;""",
      """    seenAddr[ak + '|' + grBrandKey(v.location_name)] = 1; total += v.t;""", "venue count key")
apply("""    var m = g.locMap[ak];
    if (!m) g.locMap[ak] = { main: v, t: v.t };""",
      """    var lk = ak + '|' + (brand || grBrandKey(v.location_name));   // same address AND same restaurant
    var m = g.locMap[lk];
    if (!m) g.locMap[lk] = { main: v, t: v.t };""", "location key")
apply("""else if (!g.auto) g.otherMap[ak] = 1;""", """else if (!g.auto) g.otherMap[lk] = 1;""", "other key")
if crlf: html = html.replace("\n", "\r\n")
with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(html)
print(f"Patched {changed} location(s) in {PATH}")
