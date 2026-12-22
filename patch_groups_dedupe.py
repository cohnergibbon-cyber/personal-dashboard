#!/usr/bin/env python3
"""Groups tab: count each location once. A venue that changed owners during the 12 months has one row per owner
in the state data; those rows are now merged by street address + ZIP (sales added together, the bigger row's
name/owner shown). Run from the repo root: python patch_groups_dedupe.py"""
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

apply("""  var groups = {}, auto = {}, total = 0, scoped = 0;""",
      """  var groups = {}, auto = {}, total = 0, seenAddr = {};""", "vars")
apply("""    scoped++; total += v.t;""",
      """    var ak = opStreetKey(v.location_address) + '|' + String(v.location_zip || '').slice(0, 5);
    seenAddr[ak] = 1; total += v.t;""", "count addresses")
apply("""    var g = groups[key] || (groups[key] = { key: key, name: label, auto: !!auto[key], t: 0, locs: [], brands: {}, other: 0 });
    g.t += v.t; g.locs.push(v);
    if (brand) g.brands[brand] = (g.brands[brand] || 0) + v.t; else if (!g.auto) g.other++;""",
      """    var g = groups[key] || (groups[key] = { key: key, name: label, auto: !!auto[key], t: 0, locMap: {}, brands: {}, otherMap: {} });
    g.t += v.t;
    // one location per street address: rows from an ownership change are added together
    var m = g.locMap[ak];
    if (!m) g.locMap[ak] = { main: v, t: v.t };
    else { m.t += v.t; if (v.t > m.main.t) m.main = v; }
    if (brand) g.brands[brand] = (g.brands[brand] || 0) + v.t; else if (!g.auto) g.otherMap[ak] = 1;""", "merge locations")
apply("""  var list = Object.keys(groups).map(function(k) { return groups[k]; }).filter(function(g) {""",
      """  Object.keys(groups).forEach(function(k) {
    var g = groups[k];
    g.locs = Object.keys(g.locMap).map(function(a) { var m = g.locMap[a]; var o = Object.assign({}, m.main); o.t = m.t; return o; });
    g.other = Object.keys(g.otherMap).length;
  });
  var list = Object.keys(groups).map(function(k) { return groups[k]; }).filter(function(g) {""", "build locs")
apply("""  return { list: list, total: total, venues: scoped, city: city };""",
      """  return { list: list, total: total, venues: Object.keys(seenAddr).length, city: city };""", "return")
if crlf: html = html.replace("\n", "\r\n")
with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(html)
print(f"Patched {changed} location(s) in {PATH}")
