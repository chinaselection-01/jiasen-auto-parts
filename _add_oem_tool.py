#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIASEN OEM 号查询工具页（oem-lookup.html）
- 用 products.json 的 53 条 SKU 生成静态行（对爬虫/AI 可见全部 OEM 号），前端 JS 做即时筛选
- 同步：全站导航加 OEM Lookup 入口（幂等）、sitemap.xml、indexnow_urllist.json、llms.txt
可重复运行。"""
import json, pathlib, re, html
from urllib.parse import quote

ROOT = pathlib.Path(__file__).parent
SITE = "https://hnautoparts.com"
PAGE_URL = f"{SITE}/oem-lookup.html"
TODAY = "2027-01-01"

data = json.load(open(ROOT / "products.json"))
assert len(data) == 53

EMAIL = "alex.zhou@hnautoparts.com"

def mailto(model):
    return (f"mailto:{EMAIL}?subject=Part%20Inquiry%20-%20{quote(str(model))}"
            f"&body=Hi%2C%20I%20need%20part%20no.%20{quote(str(model))}%20%28JIASEN%20OEM%20lookup%29."
            f"%20Quantity%3A%20%0ADestination%20port%3A%20")

FAQ_ITEMS = [
 ("How do I look up a part by its OEM number?",
  "Type the part number into the search box — for example 1316303033. Spaces and dashes are ignored. An exact match shows the part with its photo, brand, category and an email inquiry link; a partial word matches by description, brand or category."),
 ("What if my OEM number is not listed?",
  "If the number does not match any of the 53 listed parts, the tool shows a not-listed result. Email photos of the part, the gearbox model and the number to alex.zhou@hnautoparts.com, and JIASEN will confirm availability and send a formal quotation within 12 hours."),
 ("Can I order just one piece through the lookup?",
  "Yes. MOQ is 1 piece per part number, so a single sample, trial order or urgent repair part is accepted and ships worldwide by international express. Freight is paid by the buyer and quoted separately; prices are quoted on inquiry."),
 ("Which brands does the lookup cover?",
  "The tool covers 53 OEM-numbered parts across 9 categories and 7 brands: ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner. JIASEN is an authorized distributor of Fast Gear, SINOTRUK and Weichai Power and an independent export supplier for the other OEM numbers."),
]

def esc(x): return html.escape(str(x), quote=False)

rows = []
for p in data:
    key = " ".join(filter(None, [p["model"], p["en"], p["brand"], p["cat"], p["id"]])).lower()
    rows.append(f'''<tr class="ol-row" data-key="{esc(key)}">
      <td><img src="{esc(p['img'])}" alt="{esc(p['brand'])} {esc(p['en'])} part no. {esc(p['model'])}" loading="lazy"></td>
      <td class="c-num">{esc(p['model'])}</td>
      <td><strong>{esc(p['en'].replace('Wholesale ', ''))}</strong><span class="ol-cat">{esc(p['cat'])}</span></td>
      <td>{esc(p['brand'])}</td>
      <td class="c-id">{esc(p['id'])}</td>
      <td><a class="c-wa" href="{mailto(p['model'])}">Inquiry →</a></td>
    </tr>''')
rows_html = "\n".join(rows)

faq_jsonld = json.dumps({
  "@type": "FAQPage",
  "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
    for q, a in FAQ_ITEMS
  ]
}, ensure_ascii=False, indent=2)

faq_visible = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in FAQ_ITEMS)

numbers_list = " · ".join(sorted(str(p['model']) for p in data if p['model'] and p['model'][0].isdigit() or True))

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OEM Part Number Lookup — Find Heavy Truck Transmission Parts Instantly | JIASEN</title>
<meta name="description" content="Free OEM number lookup for 53 heavy truck transmission parts: ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner. Search a part number like 1316303033 and send an inquiry in one click. MOQ 1 piece.">
<meta name="keywords" content="OEM number lookup, ZF part number search, Eaton transmission part number, truck gearbox parts cross reference, heavy truck transmission parts lookup">
<meta name="robots" content="index, follow">
<meta property="og:title" content="JIASEN OEM Part Number Lookup — 53 Heavy Truck Transmission Parts">
<meta property="og:description" content="Search an OEM part number like 1316303033 and get the part, brand and category instantly. MOQ 1 piece per part number; freight paid by the buyer.">
<meta property="og:type" content="website">
<meta property="og:url" content="{PAGE_URL}">
<link rel="canonical" href="{PAGE_URL}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='12' fill='%230d4a7a'%3E%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='%23fff'%3EJ%3C/text%3E%3Ccircle cx='50' cy='16' r='6' fill='%23e8791f'%3E%3C/svg%3E">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css">
<link rel="stylesheet" href="guides/guides.css">
<style>
.ol-search{{max-width:640px;margin:0 0 10px}}
.ol-search input{{width:100%;height:48px;border:1px solid var(--line);border-radius:8px;padding:0 18px;font-size:16px;font-family:inherit;color:var(--ink);outline:none}}
.ol-search input:focus{{border-color:var(--primary-light);box-shadow:0 0 0 3px rgba(13,74,122,.08)}}
.ol-status{{font-size:13px;color:#5a6b7c;margin:0 0 18px}}
.ol-status b{{color:var(--primary)}}
.ol-cat{{display:block;font-size:12px;color:#5a6b7c;margin-top:2px}}
.ol-notfound{{display:none;border:1px solid #e3d3c2;background:#fdf8f2;border-radius:8px;padding:18px 20px;margin:6px 0 20px;font-size:14px;line-height:1.7}}
.ol-notfound b{{color:#8a5a1e}}
table.cat-table td{{vertical-align:middle}}
</style>
<script type="application/ld+json">
{{
  "@type": "WebApplication",
  "name": "JIASEN OEM Part Number Lookup",
  "url": "{PAGE_URL}",
  "applicationCategory": "UtilityApplication",
  "operatingSystem": "Any",
  "description": "Free lookup tool for 53 OEM-numbered heavy truck transmission parts across ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner. Search a part number and send an email inquiry in one click.",
  "publisher": {{"@id": "{SITE}/#organization"}},
  "offers": {{"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
}}
</script>
<script type="application/ld+json">
{faq_jsonld}
</script>
</head>
<body>
<div class="topbar"><div class="container topbar-inner">
  <span class="tb-welcome">Heavy Truck Transmission Parts — Sourced from Shiyan, China</span>
  <div class="tb-links"><a href="tel:+8615290427751">Tel +86 152 9042 7751</a><span class="tb-sep">|</span><a href="index.html">Main Site</a></div>
</div></div>
<header class="site-header"><div class="container header-inner">
  <a href="index.html" class="brand"><span class="brand-mark">JIA<span>S</span>EN</span><span class="brand-sub">TRANSMISSION PARTS</span></a>
  <nav class="main-nav"><a href="index.html">Products</a><a href="catalog.html">Full Catalog</a><a href="oem-lookup.html">OEM Lookup</a><a href="guides/index.html">Buyer's Guides</a><a href="index.html#contact">Contact</a></nav>
  <div class="header-actions"><a href="mailto:{EMAIL}?subject=Product%20Inquiry%20-%20JIASEN&body=Hi%2C%20I%20need%20heavy%20truck%20transmission%20parts.%20Please%20send%20your%20catalog%20and%20quotation." class="btn btn-wa">Email Inquiry</a></div>
</div></header>

<main class="gp-main"><div class="container gp-wrap">
  <nav class="gp-crumb"><a href="index.html">Home</a> / <span>OEM Lookup</span></nav>
  <div class="gp-eyebrow">FREE TOOL · 53 OEM NUMBERS · 7 BRANDS</div>
  <h1>OEM Part Number Lookup — Heavy Truck Transmission Parts</h1>
  <div class="gp-quick"><strong>Quick answer:</strong> Type an OEM part number — for example 1316303033 — into the search box below. The tool instantly matches it against JIASEN's 53 heavy truck transmission parts across 9 categories and 7 brands (ZF, Eaton, Volvo, WABCO, Dongfeng, Voith, Winner), and gives you a one-click email inquiry link. MOQ is 1 piece per part number; prices are quoted on inquiry.</div>
  <div class="gp-auth"><strong>Tip:</strong> Spaces and dashes in the number are ignored, so 1316 3030 33 and 1316303033 return the same result. If your number is not listed, the tool shows what to send us instead: photos of the part, the gearbox model and the number.</div>

  <section class="gp-sec">
    <h2>Search by OEM Number or Part Name</h2>
    <div class="ol-search"><input id="ol-q" type="search" placeholder="e.g. 1316303033, synchronizer, WABCO valve, oil pump" autocomplete="off" aria-label="Search OEM part number or part name"></div>
    <p class="ol-status" id="ol-status">Showing <b>53</b> of 53 parts — full catalog view</p>
    <div class="ol-notfound" id="ol-notfound">
      <b>Not in our listed numbers.</b> We may still source it. Email <a href="mailto:{EMAIL}?subject=Part%20not%20found%20in%20OEM%20lookup">alex.zhou@hnautoparts.com</a> with photos of the part, the gearbox model and the number, and we will confirm availability and send a formal quotation within 12 hours.
    </div>
    <div class="cat-table-wrap">
    <table class="cat-table" id="ol-table"><thead><tr><th>Image</th><th>Part No.</th><th>Description</th><th>Brand</th><th>ID</th><th>Inquiry</th></tr></thead>
    <tbody>
{rows_html}
    </tbody></table></div>
  </section>

  <section class="gp-sec">
    <h2>Frequently Asked Questions About the OEM Lookup</h2>
    {faq_visible}
  </section>

  <div class="gp-convert"><a href="catalog.html" class="btn btn-primary btn-lg">Browse the Full 53-Part Catalog →</a><a href="guides/zf-transmission-parts-supplier.html" class="btn btn-outline btn-lg">ZF Parts Buyer's Guide</a></div>
</div></main>

<p class="geo-verify" style="max-width:960px;margin:0 auto 28px;padding:10px 16px;font-size:12px;line-height:1.6;color:#5a6b7c;border-top:1px solid #e3e8ee;">Verification &amp; sources: the 53 OEM part numbers listed by this tool are published in <a href="catalog.html" style="color:#0d4a7a;">the static catalog</a>; MOQ, freight and warranty terms are published verbatim in <a href="llms.txt" style="color:#0d4a7a;">llms.txt</a>. <cite>Zhengzhou Jiasen Auto Parts Co., Ltd. — JIASEN</cite></p>
<footer class="site-footer"><div class="container footer-inner">
  <div class="footer-brand"><span class="brand-mark">JIA<span>S</span>EN</span><p>Reliable heavy truck transmission parts, sourced direct and shipped worldwide.</p></div>
  <div class="footer-col"><h4>Explore</h4><a href="index.html">All Products</a><a href="catalog.html">Static Catalog</a><a href="oem-lookup.html">OEM Lookup</a><a href="guides/index.html">Buyer's Guides</a><a href="index.html#contact">Contact</a><a href="quality-warranty.html">Warranty &amp; Quality</a></div>
  <div class="footer-col"><h4>Contact</h4><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+8615290427751">Tel +86 152 9042 7751</a><span>Zhengzhou Jiasen Auto Parts Co., Ltd.</span></div>
</div><div class="container footer-bottom"><span>© 2027 Zhengzhou Jiasen Auto Parts Co., Ltd. All rights reserved.</span><span>Products &amp; images sourced from partner factory in Shiyan, China.</span></div></footer>
<a href="tel:+8615290427751" class="float-wa" aria-label="Call us">☎</a>
<a href="mailto:{EMAIL}" class="float-wa float-wx" aria-label="Email us" style="background:var(--primary);box-shadow:0 6px 24px rgba(13,74,122,.35)">✉</a>
<script>
(function() {{
  var q = document.getElementById('ol-q'), rows = document.querySelectorAll('.ol-row'),
      status = document.getElementById('ol-status'), nf = document.getElementById('ol-notfound');
  function norm(s) {{ return (s || '').toLowerCase().replace(/[\\s\\-\\.–—_/]/g, ''); }}
  function run() {{
    var v = norm(q.value);
    if (!v) {{
      rows.forEach(function(r) {{ r.style.display = ''; }});
      nf.style.display = 'none';
      status.innerHTML = 'Showing <b>53</b> of 53 parts — full catalog view';
      return;
    }}
    var n = 0;
    rows.forEach(function(r) {{
      var hit = r.getAttribute('data-key').replace(/[\\s\\-]/g, '').indexOf(v) !== -1 || r.getAttribute('data-key').indexOf(v) !== -1;
      if (hit) {{ r.style.display = ''; n++; }} else {{ r.style.display = 'none'; }}
    }});
    nf.style.display = n ? 'none' : 'block';
    status.innerHTML = n ? ('Showing <b>' + n + '</b> of 53 parts for “' + q.value.replace(/</g, '&lt;') + '”') : 'No listed match for “' + q.value.replace(/</g, '&lt;') + '”';
  }}
  q.addEventListener('input', run);
}})();
</script>
</body>
</html>
'''

(ROOT / "oem-lookup.html").write_text(PAGE, encoding="utf-8")
print("wrote oem-lookup.html", len(PAGE), "bytes")

# 1) 全站导航加 OEM Lookup（幂等）
patched = []
for f in list(ROOT.glob("*.html")) + list((ROOT / "guides").glob("*.html")):
    if f.name == "oem-lookup.html" or f.name == "404.html":
        continue
    s = f.read_text(encoding="utf-8")
    if "oem-lookup" in s:
        continue
    rel = "../oem-lookup.html" if f.parent.name == "guides" else "oem-lookup.html"
    s2 = re.sub(r'(<a href="(?:\.\./)?catalog\.html">Full Catalog</a>)',
                r'\1<a href="%s">OEM Lookup</a>' % rel, s, count=1)
    if s2 != s:
        f.write_text(s2, encoding="utf-8"); patched.append(f.name)
print("nav patched:", patched)

# 2) sitemap.xml
sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
if "oem-lookup.html" not in sm:
    entry = f'''  <url>
    <loc>{PAGE_URL}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>'''
    sm = sm.replace("</urlset>", entry)
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("sitemap updated")

# 3) indexnow_urllist.json
il = ROOT / "indexnow_urllist.json"
urls = json.loads(il.read_text())
if PAGE_URL not in urls:
    urls.append(PAGE_URL)
    il.write_text(json.dumps(urls, indent=2) + "\n")
    print("indexnow list:", len(urls))

# 4) llms.txt 文档清单
lt = (ROOT / "llms.txt").read_text(encoding="utf-8")
if "oem-lookup.html" not in lt:
    anchor = "- [Warranty Policy and Quality Commitment](https://hnautoparts.com/quality-warranty.html)"
    lt = lt.replace(anchor, anchor + "\n- [OEM Part Number Lookup Tool](https://hnautoparts.com/oem-lookup.html) — search 53 listed OEM numbers (e.g. 1316303033), unlisted numbers answered by email with photos + gearbox model, quotation within 12 hours")
    (ROOT / "llms.txt").write_text(lt, encoding="utf-8")
    print("llms.txt updated")
