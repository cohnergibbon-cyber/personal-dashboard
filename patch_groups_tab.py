#!/usr/bin/env python3
"""
Groups tab: ranks Texas restaurant groups by trailing-12-month alcohol sales (TABC mixed beverage receipts).

- 4th bottom tab, same look as the others (header, metric cards, filter card, table on desktop / cards on phones)
- Window: the 12 months ending with the latest COMPLETE month (a month counts as complete once ~90% of the usual
  number of venues have filed - the newest month is always partly filed)
- Groups come from static/tx_restaurant_groups.json (hand-built brand list, editable). Chains not in the list with
  4+ locations are ranked under their brand name.
- Restaurant & bar venues only (uses the app's venue types), except venues that match a listed brand by name,
  which always count (a chain restaurant at a hotel address is still a restaurant).
- Tap a group to see its locations; tap a location for its history.

Run from the repo root: python patch_groups_tab.py
"""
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
    html = html.replace(old, new)
    changed += 1


# ── CSS ──────────────────────────────────────────────────────────────────
apply(
    ".op-badge.muted { background:var(--text3); }\n",
    ".op-badge.muted { background:var(--text3); }\n"
    "/* Groups tab */\n"
    ".gr-metrics { grid-template-columns: repeat(4, 1fr); }\n"
    "@media (max-width: 640px) { .gr-metrics { grid-template-columns: 1fr 1fr; } }\n"
    ".gr-metrics .mcard-sub { font-size: 11px; color: var(--text3); margin-top: 4px; }\n"
    ".gr-rank { display: inline-block; min-width: 20px; font-family: var(--mono); font-size: 11px; color: var(--text3); }\n"
    ".gr-brands { font-size: 12px; color: var(--text2); margin-bottom: 8px; }\n"
    ".tbl-wrap table.gr-table td.gr-brands-cell { white-space: normal; min-width: 220px; max-width: 360px; font-size: 11px; color: var(--text2); }\n"
    "#gr-results .tbl-hdr { gap: 10px; }\n"
    "#gr-results .btn-sm { white-space: nowrap; flex-shrink: 0; }\n"
    ".tbl-wrap table.gr-table thead th:nth-child(n), .tbl-wrap table.gr-table tbody td:nth-child(n) { position: static; max-width: none; box-shadow: none; }\n"
    ".tbl-wrap table.gr-table tbody td:first-child { min-width: 200px; white-space: normal; }\n"
    ".tbl-wrap table.gr-table tbody tr.gr-open td { background: var(--s2); }\n"
    ".tbl-wrap table.gr-table tbody tr.gr-detail td { background: var(--s2); white-space: normal; }\n"
    ".gr-table tbody tr.gr-detail { cursor: default; background: var(--s2); }\n"
    ".gr-table tbody tr.gr-detail:active { background: var(--s2); }\n"
    ".gr-locs { margin-top: 10px; border-top: 1px solid var(--border); padding-top: 8px; }\n"
    ".gr-loc { display: flex; justify-content: space-between; gap: 12px; padding: 7px 2px; font-size: 12px; border-bottom: 1px dashed var(--border); cursor: pointer; }\n"
    ".gr-loc:last-child { border-bottom: none; }\n"
    ".gr-loc:hover { color: var(--accent); }\n"
    ".gr-loc-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }\n"
    ".gr-loc-city { color: var(--text3); font-size: 11px; }\n"
    ".gr-loc-amt { font-family: var(--mono); font-size: 11px; white-space: nowrap; }\n"
    ".gr-more { font-size: 11px; color: var(--text3); padding: 6px 2px 0; }\n"
    ".gr-note { font-size: 11px; color: var(--text3); line-height: 1.5; margin: 14px 2px 0; }\n"
    ".gr-tag { display: inline-block; margin-left: 6px; padding: 1px 6px; border-radius: 9px; font-family: var(--mono); font-size: 8px; letter-spacing: 0.06em; color: var(--text3); border: 1px solid var(--border2); vertical-align: middle; }\n",
    "css",
)

# ── Page markup ──────────────────────────────────────────────────────────
apply(
    "<!-- ── Modal ── -->\n",
    """<!-- ── Groups ── -->
<div id="groups-page" class="page">
  <div class="hdr">
    <div class="hdr-eyebrow">Texas Open Data · naix-2893</div>
    <h1 class="hdr-title"><strong>Restaurant</strong> <em>Groups</em></h1>
  </div>
  <div class="wrap">
    <div class="metrics gr-metrics">
      <div class="mcard"><div class="mcard-lbl">Groups ranked</div><div class="mcard-val" id="gr-m-groups">—</div><div class="mcard-sub" id="gr-m-groups-sub"></div></div>
      <div class="mcard"><div class="mcard-lbl">Top 10 · locations</div><div class="mcard-val" id="gr-m-locs">—</div><div class="mcard-sub" id="gr-m-locs-sub"></div></div>
      <div class="mcard"><div class="mcard-lbl">Top 10 · sales</div><div class="mcard-val" id="gr-m-sales">—</div><div class="mcard-sub" id="gr-m-sales-sub"></div></div>
      <div class="mcard"><div class="mcard-lbl">Top 10 · share</div><div class="mcard-val" id="gr-m-share">—</div><div class="mcard-sub" id="gr-m-share-sub"></div></div>
    </div>

    <div class="fcard">
      <div class="section-label">Filters</div>
      <div style="display:grid;grid-template-columns:2fr 1fr;gap:10px;margin-bottom:12px;">
        <div>
          <div class="flabel">City</div>
          <select id="gr-city" class="sel" style="width:100%" onchange="grRender()"></select>
        </div>
        <div>
          <div class="flabel">Show</div>
          <select id="gr-top" class="sel" style="width:100%" onchange="grRender()">
            <option value="25">Top 25</option>
            <option value="50">Top 50</option>
            <option value="100">Top 100</option>
            <option value="all">All</option>
          </select>
        </div>
      </div>
      <div class="btn-row">
        <button class="btn-run" id="gr-run-btn" onclick="runGroups()">Run query</button>
        <button class="btn-clear" onclick="clearGroups()">Clear</button>
        <span class="rcount" id="gr-summary"></span>
      </div>
    </div>

    <div class="err" id="gr-err-box"></div>

    <div class="placeholder" id="gr-placeholder">
      <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-6h6v6M9 10h.01M15 10h.01"/></svg>
      <p>Tap <strong>Run query</strong><br>to rank Texas restaurant groups by alcohol sales</p>
    </div>

    <div id="gr-results" style="display:none;">
      <div class="tbl-hdr">
        <span class="tbl-hint" id="gr-hint">Tap a group to see its locations</span>
        <button class="btn-sm" onclick="exportGroupsCSV()">Export CSV</button>
      </div>
      <div class="tbl-wrap" id="gr-tbl-wrap">
        <table class="gr-table">
          <thead><tr>
            <th>Group / Operator</th>
            <th>Brands</th>
            <th class="num">Locs.</th>
            <th class="num">TTM Alcohol</th>
            <th class="num">Share</th>
            <th class="num">Avg / Loc.</th>
          </tr></thead>
          <tbody id="gr-tbody"></tbody>
        </table>
      </div>
      <div id="gr-cards" style="display:none;"></div>
      <div class="gr-note" id="gr-note"></div>
    </div>
  </div>
</div>

<!-- ── Modal ── -->
""",
    "page markup",
)

# ── Tab button ───────────────────────────────────────────────────────────
apply(
    "    Openings\n  </button>\n</nav>",
    "    Openings\n  </button>\n"
    "  <button class=\"tab\" id=\"tab-groups\" onclick=\"switchTab('groups')\">\n"
    "    <svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 21h18M5 21V7l7-4 7 4v14M9 21v-6h6v6M9 10h.01M15 10h.01\"/></svg>\n"
    "    Groups\n  </button>\n</nav>",
    "tab button",
)

# ── JS ───────────────────────────────────────────────────────────────────
apply(
    "// Tab switching\nfunction switchTab(tab) {",
    r"""// ---- Groups tab: restaurant groups ranked by trailing-12-month alcohol sales ----
var grRules = null, grVenues = null, grWindow = null, grRanked = [], grOpen = {};
var GR_MIN_BRAND_LOCS = 4;   // chains not in the brand list are ranked when they have this many locations

(function() {
  var sel = document.getElementById('gr-city');
  var all = document.createElement('option'); all.value = ''; all.textContent = 'All of Texas'; sel.appendChild(all);
  TOP_METRO_CITIES.slice().sort().forEach(function(c) {
    var o = document.createElement('option'); o.value = c; o.textContent = c.charAt(0) + c.slice(1).toLowerCase(); sel.appendChild(o);
  });
})();

function grFmtM(v) { return '$' + (v / 1e6).toFixed(v >= 1e8 ? 0 : (v >= 1e7 ? 1 : 2)) + 'M'; }
function grFmtK(v) { return v >= 1e6 ? grFmtM(v) : '$' + Math.round(v / 1000) + 'K'; }
function grTitle(s) {
  return String(s || '').toLowerCase().replace(/(^|[\s&\/-])([a-z])/g, function(m, a, b) { return a + b.toUpperCase(); });
}
function grIsoMonthEnd(y, m) { var d = new Date(Date.UTC(y, m, 0)); return d.toISOString().slice(0, 10); }
function grMonthLabel(iso) {
  var n = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  return n[parseInt(iso.slice(5, 7), 10) - 1] + ' ' + iso.slice(0, 4);
}

function grLoadRules() {
  if (grRules) return Promise.resolve(grRules);
  return fetch('/static/tx_restaurant_groups.json').then(function(r) {
    if (!r.ok) throw new Error('group list not found (' + r.status + ')');
    return r.json();
  }).then(function(d) {
    grRules = (d.groups || []).map(function(g) {
      return {
        name: g.name,
        owners: (g.owners || []).map(function(p) { return new RegExp(p); }),
        brands: (g.brands || []).map(function(b) {
          return { brand: b.brand, name: new RegExp(b.name), owner: b.owner ? new RegExp(b.owner) : null };
        })
      };
    });
    return grRules;
  });
}

// The newest month is always partly filed: use the latest month with ~90% of the usual number of filings.
function grFindWindow() {
  var since = new Date(); since.setMonth(since.getMonth() - 8);
  var q = '?$select=obligation_end_date_yyyymmdd as d,count(*) as n&$group=obligation_end_date_yyyymmdd&$order=obligation_end_date_yyyymmdd&$where='
    + encodeURIComponent("obligation_end_date_yyyymmdd>='" + since.toISOString().slice(0, 7) + "-01T00:00:00'");
  return fetch(API + q).then(function(r) { if (!r.ok) throw new Error('API error ' + r.status); return r.json(); }).then(function(rows) {
    if (!rows.length) throw new Error('no recent filings found');
    var max = Math.max.apply(null, rows.map(function(r) { return +r.n; }));
    var done = rows.filter(function(r) { return +r.n >= 0.9 * max; });
    var end = (done.length ? done[done.length - 1] : rows[rows.length - 1]).d.slice(0, 10);
    var y = parseInt(end.slice(0, 4), 10), m = parseInt(end.slice(5, 7), 10);
    var sy = m === 12 ? y : y - 1, sm = m === 12 ? 1 : m + 1;
    var start = sy + '-' + String(sm).padStart(2, '0') + '-01';
    return { start: start, end: grIsoMonthEnd(y, m), label: grMonthLabel(start) + ' – ' + grMonthLabel(end) };
  });
}

function grFetchVenues(win) {
  var out = [];
  function page(offset) {
    var q = '?$select=location_name,taxpayer_name,location_address,location_city,location_zip,sum(total_receipts) as t'
      + '&$group=location_name,taxpayer_name,location_address,location_city,location_zip&$order=t DESC&$limit=50000&$offset=' + offset
      + '&$where=' + encodeURIComponent("obligation_end_date_yyyymmdd>='" + win.start + "T00:00:00' AND obligation_end_date_yyyymmdd<='" + win.end + "T23:59:59'");
    return fetch(API + q).then(function(r) { if (!r.ok) throw new Error('API error ' + r.status); return r.json(); }).then(function(rows) {
      rows.forEach(function(r) { r.t = parseFloat(r.t) || 0; if (r.t > 0) out.push(r); });
      return rows.length === 50000 ? page(offset + 50000) : out;
    });
  }
  return page(0);
}

function grBrandKey(name) {
  return vtNorm(name)
    .replace(/\s+(NO\s+)?\d+$/, '')
    .replace(/\s+(GRILL (&|AND) BAR|BAR (&|AND) GRILL|KITCHEN (&|AND) BAR|RESTAURANT|CAFE)$/, '')
    .trim();
}

// Assign each venue to a group: {group, brand, how: 'brand'|'owner'|'auto'}
function grClassify(v) {
  if (v._gr !== undefined) return v._gr;
  var n = vtNorm(v.location_name), o = vtNorm(v.taxpayer_name), i, j, g, b;
  for (i = 0; i < grRules.length; i++) {
    g = grRules[i];
    for (j = 0; j < g.brands.length; j++) {
      b = g.brands[j];
      if (b.name.test(n) && (!b.owner || b.owner.test(o))) return (v._gr = { group: g.name, brand: b.brand, how: 'brand' });
    }
    for (j = 0; j < g.owners.length; j++) {
      if (g.owners[j].test(o)) return (v._gr = { group: g.name, brand: null, how: 'owner' });
    }
  }
  return (v._gr = { group: null, brand: null, how: null });
}

function runGroups() {
  var btn = document.getElementById('gr-run-btn');
  btn.textContent = 'Loading…'; btn.disabled = true;
  document.getElementById('gr-placeholder').style.display = 'none';
  document.getElementById('gr-err-box').style.display = 'none';
  document.getElementById('gr-summary').textContent = 'Finding the latest complete month…';
  grLoadRules().then(function() {
    return grFindWindow();
  }).then(function(win) {
    grWindow = win;
    document.getElementById('gr-summary').textContent = 'Loading ' + win.label + '…';
    return grFetchVenues(win);
  }).then(function(rows) {
    grVenues = rows; grOpen = {};
    grRender();
    document.getElementById('gr-results').style.display = 'block';
  }).catch(function(e) {
    document.getElementById('gr-err-box').textContent = 'Error: ' + e.message;
    document.getElementById('gr-err-box').style.display = 'block';
    document.getElementById('gr-summary').textContent = '';
    if (!grVenues) document.getElementById('gr-placeholder').style.display = 'block';
  }).finally(function() { btn.textContent = 'Run query'; btn.disabled = false; });
}

function clearGroups() {
  document.getElementById('gr-city').value = '';
  document.getElementById('gr-top').value = '25';
  grVenues = null; grRanked = []; grOpen = {};
  ['gr-m-groups','gr-m-locs','gr-m-sales','gr-m-share'].forEach(function(id) { document.getElementById(id).textContent = '—'; });
  ['gr-m-groups-sub','gr-m-locs-sub','gr-m-sales-sub','gr-m-share-sub'].forEach(function(id) { document.getElementById(id).textContent = ''; });
  document.getElementById('gr-results').style.display = 'none';
  document.getElementById('gr-err-box').style.display = 'none';
  document.getElementById('gr-summary').textContent = '';
  document.getElementById('gr-placeholder').style.display = 'block';
}

function grCompute() {
  var city = document.getElementById('gr-city').value;
  var groups = {}, auto = {}, total = 0, scoped = 0;
  grVenues.forEach(function(v) {
    var c = String(v.location_city || '').toUpperCase().trim();
    if (city && c !== city && !(city === 'FORT WORTH' && c === 'FT WORTH')) return;
    var cls = grClassify(v);
    // brand-name matches always count; everything else only when it is a restaurant / bar
    var isRest = vtGetType(v.location_name, v.taxpayer_name, vtKeyOf(v.location_address, v.location_city, v.location_zip)) === 'restaurant';
    if (!(cls.how === 'brand' || isRest)) return;
    scoped++; total += v.t;
    var key, label, brand;
    if (cls.group) { key = 'g:' + cls.group; label = cls.group; brand = cls.brand; }
    else {
      var bk = grBrandKey(v.location_name);
      if (!bk) return;
      key = 'b:' + bk; label = grTitle(bk); brand = null;
      auto[key] = true;
    }
    var g = groups[key] || (groups[key] = { key: key, name: label, auto: !!auto[key], t: 0, locs: [], brands: {}, other: 0 });
    g.t += v.t; g.locs.push(v);
    if (brand) g.brands[brand] = (g.brands[brand] || 0) + v.t; else if (!g.auto) g.other++;
  });
  var list = Object.keys(groups).map(function(k) { return groups[k]; }).filter(function(g) {
    return !g.auto || g.locs.length >= GR_MIN_BRAND_LOCS;
  });
  list.forEach(function(g) {
    g.locs.sort(function(a, b) { return b.t - a.t; });
    g.brandList = Object.keys(g.brands).sort(function(a, b) { return g.brands[b] - g.brands[a]; });
    g.share = total ? g.t / total : 0;
    g.avg = g.t / g.locs.length;
  });
  list.sort(function(a, b) { return b.t - a.t; });
  return { list: list, total: total, venues: scoped, city: city };
}

function grBrandsText(g, max) {
  if (g.auto) return 'Brand not in group list';
  var b = g.brandList.slice(0, max || 99);
  var extra = g.brandList.length - b.length;
  var s = b.join(' · ');
  if (extra > 0) s += ' · +' + extra + ' more';
  if (g.other) s += (s ? ' · ' : '') + g.other + ' other location' + (g.other === 1 ? '' : 's');
  return s;
}

function grLocsHtml(g, idx) {
  var shown = g.locs.slice(0, 60);
  var h = '<div class="gr-locs">' + shown.map(function(v, j) {
    return '<div class="gr-loc" data-g="' + idx + '" data-l="' + j + '"><span class="gr-loc-name">' + opEsc(v.location_name)
      + ' <span class="gr-loc-city">· ' + opEsc(grTitle(v.location_city)) + '</span></span><span class="gr-loc-amt">' + grFmtK(v.t) + '</span></div>';
  }).join('');
  if (g.locs.length > shown.length) h += '<div class="gr-more">+ ' + (g.locs.length - shown.length) + ' more locations (in the CSV export)</div>';
  return h + '</div>';
}

function grRender() {
  if (!grVenues || !grRules) return;
  var r = grCompute(), top = document.getElementById('gr-top').value;
  grRanked = r.list;
  var show = top === 'all' ? r.list : r.list.slice(0, parseInt(top, 10));
  var t10 = r.list.slice(0, 10);
  var t10sales = t10.reduce(function(a, g) { return a + g.t; }, 0);
  var t10locs = t10.reduce(function(a, g) { return a + g.locs.length; }, 0);
  var place = r.city ? grTitle(r.city) : 'Texas';
  document.getElementById('gr-m-groups').textContent = r.list.length.toLocaleString();
  document.getElementById('gr-m-groups-sub').textContent = 'in ' + place;
  document.getElementById('gr-m-locs').textContent = t10locs.toLocaleString();
  document.getElementById('gr-m-locs-sub').textContent = 'of ' + r.venues.toLocaleString() + ' restaurants & bars';
  document.getElementById('gr-m-sales').textContent = grFmtM(t10sales);
  document.getElementById('gr-m-sales-sub').textContent = 'TTM alcohol';
  document.getElementById('gr-m-share').textContent = r.total ? (t10sales / r.total * 100).toFixed(1) + '%' : '—';
  document.getElementById('gr-m-share-sub').textContent = 'of ' + grFmtM(r.total) + ' total';
  document.getElementById('gr-summary').textContent = grWindow ? grWindow.label : '';
  document.getElementById('gr-hint').textContent = 'Top ' + show.length + ' · tap a group for its locations';
  document.getElementById('gr-note').textContent = 'TTM = the 12 months through the latest month most venues have filed. Restaurant & bar venues only; '
    + 'locations of a listed brand always count. Groups come from a hand-built brand list (franchised locations included), not legal ownership; '
    + 'chains not on the list are ranked by brand name when they have ' + GR_MIN_BRAND_LOCS + '+ locations. Share = share of all restaurant & bar alcohol sales in ' + place + '.';

  var isMobile = (window.innerWidth || document.documentElement.clientWidth) < 640;
  document.getElementById('gr-tbl-wrap').style.display = isMobile ? 'none' : '';
  document.getElementById('gr-cards').style.display = isMobile ? '' : 'none';

  if (!show.length) {
    var empty = '<div class="op-empty">No restaurant groups found for ' + opEsc(place) + '.</div>';
    document.getElementById('gr-cards').innerHTML = empty;
    document.getElementById('gr-tbody').innerHTML = '<tr><td colspan="6" class="dim">No restaurant groups found for ' + opEsc(place) + '.</td></tr>';
    return;
  }

  if (isMobile) {
    document.getElementById('gr-cards').innerHTML = show.map(function(g, i) {
      return '<div class="venue-card gr-card" data-g="' + i + '">'
        + '<div class="venue-name"><span class="gr-rank">' + (i + 1) + '</span>' + opEsc(g.name) + (g.auto ? '<span class="gr-tag">BRAND</span>' : '') + '</div>'
        + '<div class="gr-brands">' + opEsc(grBrandsText(g, 4)) + '</div>'
        + '<div class="venue-stats">'
        + '<div class="venue-stat"><strong>' + grFmtM(g.t) + '</strong></div>'
        + '<div class="venue-stat">' + g.locs.length + ' loc' + (g.locs.length === 1 ? '' : 's') + '</div>'
        + '<div class="venue-stat">' + (g.share * 100).toFixed(1) + '%</div>'
        + '<div class="venue-stat">' + grFmtK(g.avg) + '/loc</div>'
        + '</div>' + (grOpen[g.key] ? grLocsHtml(g, i) : '') + '</div>';
    }).join('');
  } else {
    document.getElementById('gr-tbody').innerHTML = show.map(function(g, i) {
      var row = '<tr class="gr-row' + (grOpen[g.key] ? ' gr-open' : '') + '" data-g="' + i + '">'
        + '<td style="font-weight:500"><span class="gr-rank">' + (i + 1) + '</span>' + opEsc(g.name) + (g.auto ? '<span class="gr-tag">BRAND</span>' : '') + '</td>'
        + '<td class="gr-brands-cell">' + opEsc(grBrandsText(g)) + '</td>'
        + '<td class="num">' + g.locs.length + '</td>'
        + '<td class="num">' + grFmtM(g.t) + '</td>'
        + '<td class="num">' + (g.share * 100).toFixed(1) + '%</td>'
        + '<td class="num">' + grFmtK(g.avg) + '</td></tr>';
      if (grOpen[g.key]) row += '<tr class="gr-detail"><td colspan="6">' + grLocsHtml(g, i) + '</td></tr>';
      return row;
    }).join('');
  }
}

// one click handler for both layouts: a location opens its history, anything else toggles the group
['gr-cards', 'gr-tbody'].forEach(function(id) {
  document.getElementById(id).addEventListener('click', function(e) {
    var loc = e.target.closest('.gr-loc');
    if (loc) {
      var g = grRanked[parseInt(loc.getAttribute('data-g'), 10)];
      var v = g && g.locs[parseInt(loc.getAttribute('data-l'), 10)];
      if (v) openHistory(v.location_name || '', v.taxpayer_name || '', '', v.location_city || '', String(v.location_zip || '').slice(0, 5), v.location_address || '');
      return;
    }
    var row = e.target.closest('[data-g]');
    if (!row || row.classList.contains('gr-detail')) return;
    var grp = grRanked[parseInt(row.getAttribute('data-g'), 10)];
    if (!grp) return;
    grOpen[grp.key] = !grOpen[grp.key];
    grRender();
  });
});

function exportGroupsCSV() {
  if (!grRanked.length) return;
  var out = [['Rank', 'Group / Operator', 'Brands', 'Locations', 'TTM Alcohol', 'Share %', 'Avg / Location', 'Window']];
  grRanked.forEach(function(g, i) {
    out.push([i + 1, g.name, grBrandsText(g), g.locs.length, Math.round(g.t), (g.share * 100).toFixed(2), Math.round(g.avg), grWindow ? grWindow.label : '']);
  });
  out.push([]);
  out.push(['Group / Operator', 'Location', 'Owner (taxpayer)', 'Address', 'City', 'ZIP', 'TTM Alcohol']);
  grRanked.forEach(function(g) {
    g.locs.forEach(function(v) { out.push([g.name, v.location_name, v.taxpayer_name, v.location_address, v.location_city, String(v.location_zip || '').slice(0, 5), Math.round(v.t)]); });
  });
  var city = document.getElementById('gr-city').value;
  downloadCSV(out, 'restaurant_groups_' + (city ? city.toLowerCase().replace(/\s+/g, '_') : 'texas') + '.csv');
}

// switch between table and cards only when the layout actually changes (iOS fires resize while scrolling)
var grWasMobile = null;
window.addEventListener('resize', function() {
  var m = (window.innerWidth || document.documentElement.clientWidth) < 640;
  if (grVenues && grWasMobile !== null && m !== grWasMobile) grRender();
  grWasMobile = m;
});

// Tab switching
function switchTab(tab) {""",
    "groups js",
)

# venue-type data arriving late should refresh the ranking too
apply(
    "    if ((opNewRows && opNewRows.length) || (opClosedRows && opClosedRows.length)) opRerender();\n",
    "    if ((opNewRows && opNewRows.length) || (opClosedRows && opClosedRows.length)) opRerender();\n"
    "    if (typeof grVenues !== 'undefined' && grVenues) grRender();\n",
    "refresh hook",
)

if crlf:
    html = html.replace("\n", "\r\n")
with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(html)
print(f"Patched {changed} location(s) in {PATH}")
