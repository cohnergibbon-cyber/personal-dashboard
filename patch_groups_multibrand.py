import re, sys
p = 'static/texas_alcohol_explorer.html'
s = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit('ABORT: expected %d of %r, found %d' % (count, old[:60], n))
    s = s.replace(old, new)
if 'id="gr-kind"' in s: sys.exit('ABORT: already patched')
# 1. filter row: city on its own row, then Groups + Show
rep('<div style="display:grid;grid-template-columns:2fr 1fr;gap:10px;margin-bottom:12px;">' + nl + '        <div>' + nl + '          <div class="flabel">City</div>' + nl + '          <select id="gr-city"',
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px;">' + nl + '        <div style="grid-column:1 / -1">' + nl + '          <div class="flabel">City</div>' + nl + '          <select id="gr-city"')
rep('        <div>' + nl + '          <div class="flabel">Show</div>',
    '        <div>' + nl + '          <div class="flabel">Groups</div>' + nl
    + '          <select id="gr-kind" class="sel" style="width:100%" onchange="grRender()">' + nl
    + '            <option value="all">All groups &amp; chains</option>' + nl
    + '            <option value="multi">Multi-brand groups only</option>' + nl
    + '          </select>' + nl + '        </div>' + nl
    + '        <div>' + nl + '          <div class="flabel">Show</div>')
# 2. statewide brand count per group (independent of the city filter)
rep("var groups = {}, auto = {}, total = 0, seenAddr = {};",
    "var groups = {}, auto = {}, total = 0, seenAddr = {}, allBrands = {};" + nl
    + "  var kind = (document.getElementById('gr-kind') || {}).value || 'all';")
rep("    if (city && c !== city && !(city === 'FORT WORTH' && c === 'FT WORTH')) return;" + nl + "    var cls = grClassify(v);",
    "    var cls = grClassify(v);" + nl
    + "    if (cls.group && cls.brand) (allBrands[cls.group] || (allBrands[cls.group] = {}))[cls.brand] = 1;   // brands open anywhere in Texas" + nl
    + "    if (city && c !== city && !(city === 'FORT WORTH' && c === 'FT WORTH')) return;")
# 3. multi-brand filter
rep("    return !g.auto || g.locs.length >= GR_MIN_BRAND_LOCS;",
    "    if (kind === 'multi' && (g.auto || Object.keys(allBrands[g.name] || {}).length < 2)) return false;" + nl
    + "    return !g.auto || g.locs.length >= GR_MIN_BRAND_LOCS;")
# 4. clear resets it
rep("  document.getElementById('gr-top').value = '25';",
    "  document.getElementById('gr-top').value = '25';" + nl + "  document.getElementById('gr-kind').value = 'all';")
open(p, 'w', encoding='utf-8', newline='').write(s)
# syntax check source for node
m = re.findall(r'<script>([\s\S]*?)</script>', s)
open(r'C:\Users\Public\gr_check.js', 'w', encoding='utf-8').write('\n'.join(m))
print('patched OK, scripts:', len(m))
