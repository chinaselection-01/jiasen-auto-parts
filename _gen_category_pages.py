#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wave 2 keyword deployment: 9 category landing pages under categories/,
linked from catalog cells, homepage static block, and part pages.
Syncs sitemap.xml / indexnow_urllist.json / llms.txt / llms-full.txt. Idempotent.
"""
import json, re, html, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent
CATDIR = ROOT / 'categories'
BASE = 'https://hnautoparts.com'
TODAY = '2027-01-02'
EMAIL = 'alex.zhou@hnautoparts.com'
PHONE = '+86 152 9042 7751'

products = json.load(open(ROOT / 'products.json', encoding='utf-8'))
by_cat = collections.defaultdict(list)
for p in products:
    by_cat[p['cat']].append(p)

# import slugs from part-page generator namespace (recompute identically)
def slugify(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return s[:60].rstrip('-') or 'part'

def clean_en(en):
    return re.sub(r'^Wholesale\s+', '', en).strip()

part_slugs = {}
used = set()
for p in products:
    base = slugify(f"{p['model']}-{clean_en(p['en'])}")
    s, n = base, 2
    while s in used:
        s = f'{base}-{n}'; n += 1
    used.add(s)
    part_slugs[p['id']] = s

CAT_META = {
    'Gears & Shafts': dict(
        slug='gears-shafts',
        h1='Heavy Truck Transmission Gears & Shafts',
        title='Heavy Truck Transmission Gears & Shafts — OEM-Numbered Replacement Parts | JIASEN',
        intro=[
            'This page lists the 13 gears and shafts in the JIASEN export catalog: countershafts (layshafts), '
            'helical gears, transmission gears, main shafts, output shafts, sun and planetary gears, and a turbine shaft. '
            'All are referenced to ZF and Eaton part numbers used on heavy truck manual transmissions.',
            'Gearbox families referenced in the listings include ZF 16S and ZF 9S series, ZF 6AP1200, ZF 1650, '
            'Eaton 9-speed and Eaton 18-speed transmissions. Every part is quoted by OEM number: send the number, '
            'the gearbox model and the quantity, and JIASEN confirms the supply grade (original / OEM-spec or '
            'aftermarket replacement) before quoting. MOQ is 1 piece per part number.'],
        examples='countershafts, helical gears, main shafts, output shafts, a sun gear, a planetary gear and a turbine shaft',
    ),
    'Synchronizers': dict(
        slug='synchronizers',
        h1='Heavy Truck Synchronizers, Cones &amp; Sliding Sleeves',
        title='Heavy Truck Synchronizers, Cone Hubs &amp; Sliding Sleeves — ZF / Volvo Reference | JIASEN',
        intro=[
            'Eight synchronizer parts referenced to ZF and Volvo part numbers: cone hubs, half-gear cone hubs, '
            '3rd/4th gear synchronizers, synchronizer assemblies, sliding sleeves, and two synchronizer repair kits. '
            'These are the parts that wear first when a gearbox starts grinding or refusing to engage.',
            'If your symptom is 3rd/4th gear grinding or hard shifting, read the diagnosis guide linked from this '
            'category before ordering: the guide explains how workshops separate synchronizer wear from air-valve '
            'and solenoid faults. Send the OEM number and gearbox model for a quotation within 12 hours; '
            'MOQ is 1 piece per part number.'],
        examples='synchronizer cone hubs, synchronizer assemblies, sliding sleeves and synchronizer repair kits',
    ),
    'Bearings': dict(
        slug='bearings',
        h1='Heavy Truck Transmission Bearings',
        title='Heavy Truck Transmission Bearings — Needle, Ball &amp; Release Bearings | JIASEN',
        intro=[
            'Four bearings for heavy truck transmissions: cantilever and double-row needle bearings referenced to '
            'ZF part numbers, a ZF ball bearing, and a Dongfeng release bearing (NT4867FO).',
            'Bearings are sold by OEM number because dimensions alone do not identify a gearbox bearing. '
            'Send the number and the gearbox model; JIASEN confirms the supply grade and quotes within 12 hours. '
            'MOQ is 1 piece per part number.'],
        examples='needle bearings, a ball bearing and a release bearing',
    ),
    'Valves & Control': dict(
        slug='valves-control',
        h1='Heavy Truck Transmission Valves &amp; Control Units',
        title='Heavy Truck Transmission Valves, Solenoids &amp; Control Units — ZF / WABCO Reference | JIASEN',
        intro=[
            'Six valves and control parts referenced to ZF and WABCO part numbers: a solenoid valve, a half-gear '
            'valve (2-position, 5-way), a valve block, a WABCO proportional valve, a WABCO valve, and a ZF '
            'transmission control unit.',
            'These parts sit on the pneumatic and hydraulic side of range-change and splitter gearboxes. '
            'If the fault is hard shifting or a range that will not change, the diagnosis guide linked here '
            'covers how to test air valves, solenoids and sensors before replacing parts. MOQ is 1 piece per '
            'part number; quotation within 12 hours.'],
        examples='a solenoid valve, a half-gear valve, a valve block, a proportional valve and a control unit',
    ),
    'Sensors & Electrical': dict(
        slug='sensors-electrical',
        h1='Heavy Truck Transmission Sensors &amp; Electrical Parts',
        title='Heavy Truck Transmission Sensors, Switches &amp; Solenoids — ZF Reference | JIASEN',
        intro=[
            'Five electrical parts referenced to ZF part numbers: two speed sensors, a transmission sensor, '
            'a transmission solenoid (P1001029785) and a pressure switch.',
            'Speed and pressure signals drive shift quality, so workshops usually replace these together with '
            'the valve they feed. Send the OEM number to confirm the match; JIASEN quotes within 12 hours. '
            'MOQ is 1 piece per part number.'],
        examples='speed sensors, a transmission solenoid and a pressure switch',
    ),
    'Seals & Gaskets': dict(
        slug='seals-gaskets',
        h1='Heavy Truck Transmission Seals, Gaskets &amp; Shims',
        title='Heavy Truck Transmission Seals, Gaskets, O-Rings &amp; Shims — ZF Reference | JIASEN',
        intro=[
            'Six sealing and adjustment parts referenced to ZF part numbers: a washer, an adjusting shim, '
            'a paper gasket, an oil seal, a piston seal ring and an O-ring.',
            'Seals and shims are the low-cost parts that cause leaks and bearing-preload errors when replaced '
            'with the wrong size. Every item is quoted by OEM number; MOQ is 1 piece per part number and '
            'small orders ship by international express.'],
        examples='a washer, an adjusting shim, a paper gasket, an oil seal, a piston seal ring and an O-ring',
    ),
    'Housings & Covers': dict(
        slug='housings-covers',
        h1='Heavy Truck Transmission Housings, Covers &amp; Flanges',
        title='Heavy Truck Transmission Housings, Covers, Flanges &amp; Shift Forks | JIASEN',
        intro=[
            'Five housing and cover parts referenced to ZF and Eaton part numbers: a ZF clutch housing, '
            'a ZF output flange (1316338002, listed for 16S221 series gearboxes), a ZF shift housing, an '
            'Eaton 18-speed top cover assembly and a shift fork (1358306081).',
            'Housings are matched by gearbox model as well as OEM number, so include the gearbox model in '
            'your inquiry. MOQ is 1 piece per part number; quotation within 12 hours; freight paid by the buyer.'],
        examples='a clutch housing, an output flange, a shift housing, a top cover assembly and a shift fork',
    ),
    'Oil Pump & PTO': dict(
        slug='oil-pump-pto',
        h1='Heavy Truck Transmission Oil Pumps, PTO &amp; Retarder Parts',
        title='Heavy Truck Transmission Oil Pumps, Front PTO &amp; Hydraulic Retarder — ZF / Winner | JIASEN',
        intro=[
            'Four oil pump and PTO parts: a Winner oil pump assembly (1003977), a ZF transmission oil pump '
            '(0501217385), a ZF 16S151 front PTO bearing and pump wheel set, and a ZF 16-speed hydraulic '
            'retarder assembly (6093050100).',
            'Pump and retarder parts are quoted by OEM number after JIASEN confirms the gearbox series and '
            'supply grade. MOQ is 1 piece per part number; single-unit orders ship worldwide by international '
            'express; freight is paid by the buyer.'],
        examples='oil pumps, a front PTO bearing and pump wheel set and a hydraulic retarder assembly',
    ),
    'Repair Kits': dict(
        slug='repair-kits',
        h1='Heavy Truck Transmission &amp; Retarder Repair Kits',
        title='Heavy Truck Transmission &amp; Retarder Repair Kits — Eaton / Voith | JIASEN',
        intro=[
            'Two repair kits: an Eaton Cummins output shaft rotor repair kit (ECCN-1019) and a Voith VR115CT '
            'retarder O-ring repair kit with copper washers. Synchronizer repair kits are listed under the '
            'Synchronizers category.',
            'Kits are quoted by part number; JIASEN confirms contents and supply grade before quoting. '
            'MOQ is 1 piece per part number; quotation within 12 hours.'],
        examples='an Eaton Cummins output shaft rotor repair kit and a Voith retarder O-ring repair kit',
    ),
}
# slug lookup by cat name
CAT_SLUG = {c: m['slug'] for c, m in CAT_META.items()}

# brand reference pages (brands/<slug>.html) — keep in sync with _gen_brand_pages.py
BRANDS_ORDER = ['ZF', 'Eaton', 'Wabco', 'Volvo', 'Dongfeng', 'Winner', 'Voith']
BRAND_SLUG = {'ZF': 'zf', 'Eaton': 'eaton', 'Wabco': 'wabco', 'Volvo': 'volvo',
              'Dongfeng': 'dongfeng', 'Winner': 'winner', 'Voith': 'voith'}
BRAND_DISPLAY = {'ZF': 'ZF', 'Eaton': 'Eaton', 'Wabco': 'WABCO', 'Volvo': 'Volvo',
                 'Dongfeng': 'Dongfeng', 'Winner': 'Winner', 'Voith': 'Voith'}
by_brand = collections.defaultdict(list)
for _p in products:
    by_brand[_p['brand']].append(_p)

def esc(t):
    return html.escape(t, quote=True)

# header/footer from catalog with ../ prefix
cat_src = open(ROOT / 'catalog.html', encoding='utf-8').read()
header = re.search(r'<header.*?</header>', cat_src, re.S).group(0)
footer = re.search(r'<footer.*?</footer>', cat_src, re.S).group(0)

def uplevel(s):
    def rep(m):
        pre, href = m.group(1), m.group(2)
        if href.startswith(('http', 'mailto:', 'tel:', '#', '../', '/')):
            return m.group(0)
        return f'{pre}../{href}"'
    return re.sub(r'(href=")((?!http|mailto:|tel:|#|\.\./)[^"]+)"', rep, s)

header_up, footer_up = uplevel(header), uplevel(footer)

def cat_faq(cat, items):
    n = len(items)
    brands = sorted({p['brand'] for p in items})
    brands_txt = ', '.join(brands[:-1]) + (' and ' + brands[-1] if len(brands) > 1 else brands[0]) if brands else ''
    faqs = [
        (f'What {cat.lower()} parts does JIASEN supply?',
         f'JIASEN lists {n} OEM-numbered item{"s" if n != 1 else ""} in this category — {CAT_META[cat]["examples"]} — '
         f'referenced to {brands_txt} part numbers. Each part is quoted by OEM number, with the supply grade '
         f'(original / OEM-spec or aftermarket replacement) confirmed before quoting.'),
        (f'What is the MOQ for {cat.lower()} parts?',
         f'MOQ is 1 piece per part number, so you can order a single {cat.lower()} part as a sample or trial order. '
         f'Small orders ship worldwide by international express; larger orders can combine parts from any category '
         f'into one consolidated shipment.'),
        (f'Can JIASEN supply {cat.lower()} parts that are not listed?',
         f'Yes. The online catalog covers 53 listed numbers; if your {cat.lower()} part number is not shown, email '
         f'{EMAIL} with the OEM number, gearbox model and photos of the part and JIASEN will source it and reply '
         f'within 12 hours. Freight is paid by the buyer (EXW / freight collect).'),
    ]
    return faqs

def build_page(cat):
    m = CAT_META[cat]
    items = by_cat[cat]
    n = len(items)
    slug = m['slug']
    url = f'{BASE}/categories/{slug}.html'
    faq = cat_faq(cat, items)

    qa = (f'Quick Answer: JIASEN supplies {n} OEM-numbered {cat.lower()} part{"s" if n != 1 else ""} for heavy truck '
          f'transmissions — {m["examples"]} — referenced to '
          + ', '.join(sorted({p['brand'] for p in items})) +
          f' part numbers. MOQ is 1 piece per part number; quotations within 12 hours; freight paid by the buyer.')

    rows = '\n'.join(
        f'<tr><td><img src="../{p["img"]}" alt="{esc(clean_en(p["en"]))} part no. {esc(p["model"])}" loading="lazy" style="width:64px;height:auto"></td>'
        f'<td class="c-num"><a href="../parts/{part_slugs[p["id"]]}.html">{esc(p["model"])}</a></td>'
        f'<td>{esc(clean_en(p["en"]))}</td><td><a href="../brands/{BRAND_SLUG[p["brand"]]}.html">{esc(BRAND_DISPLAY[p["brand"]])}</a></td>'
        f'<td><a class="c-wa" href="mailto:{EMAIL}?subject=Part%20Inquiry%20-%20{esc(p["model"])}&body=Hi%2C%20I%20need%20part%20no.%20{esc(p["model"])}%20%28{esc(clean_en(p["en"]))}%29.%20Quantity%3A%20">Inquire</a></td></tr>'
        for p in items)

    other_chips = ' '.join(
        f'<a class="chip" href="{CAT_SLUG[c]}.html" style="text-decoration:none;display:inline-block">{esc(c)} ({len(by_cat[c])})</a>'
        for c in CAT_META if c != cat)

    brand_chips = ' '.join(
        f'<a class="chip" href="../brands/{BRAND_SLUG[b]}.html" style="text-decoration:none;display:inline-block">{esc(BRAND_DISPLAY[b])} ({len(by_brand[b])})</a>'
        for b in BRANDS_ORDER if by_brand[b])

    intro_html = '\n'.join(f'  <p>{esc(x)}</p>' for x in m['intro'])
    faq_html = '\n'.join(f'      <h3>{esc(q)}</h3>\n      <p>{esc(a)}</p>' for q, a in faq)

    jsonld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': m['h1'].replace('&amp;', '&'),
             'url': url,
             'description': f'{n} OEM-numbered {cat.lower()} parts for heavy truck transmissions from JIASEN. '
                            f'MOQ 1 piece per part number; quotation within 12 hours.'},
            {'@type': 'ItemList', 'numberOfItems': n, 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1,
                 'name': f'{p["brand"]} {clean_en(p["en"])} — Part No. {p["model"]}',
                 'url': f'{BASE}/parts/{part_slugs[p["id"]]}.html'}
                for i, p in enumerate(items)]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{BASE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Product Catalog', 'item': f'{BASE}/catalog.html'},
                {'@type': 'ListItem', 'position': 3, 'name': m['h1'].replace('&amp;', '&'), 'item': url}]},
            {'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in faq]},
        ]
    }

    title = m['title'].replace('&amp;', '&')
    desc = (f'{n} OEM-numbered {cat.lower()} parts for heavy truck transmissions from JIASEN — '
            f'{m["examples"]}. MOQ 1 piece per part number, quotation within 12 hours.')

    body = f'''<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="../catalog.html">Catalog</a> / {esc(cat)}</nav>
  <div class="gp-quick">{esc(qa)}</div>
  <h1>{m['h1']}</h1>
  <p class="gp-sub">{n} OEM-numbered parts · Referenced to {esc(', '.join(sorted({p['brand'] for p in items})))} part numbering · JIASEN export catalog</p>
  <div class="cat-intro">
{intro_html}
  </div>
  <div class="cat-table-wrap">
  <table class="cat-table ol-spec">
    <thead><tr><th>Image</th><th>Part No.</th><th>Description</th><th>Brand ref.</th><th>Inquiry</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
  <p>Can't find your number? Check the <a href="../oem-lookup.html">OEM part number lookup tool</a> across all 53 listed numbers, or read the <a href="../guides/import-auto-parts-from-china-checklist.html">import checklist</a> before ordering. If the part is not listed, email {esc(EMAIL)} with the OEM number, gearbox model and photos — JIASEN sources beyond the online catalog.</p>
  <h2>Other categories</h2>
  <div class="filter-chips">
    {other_chips}
  </div>
  <h2>Browse by brand reference</h2>
  <div class="filter-chips">
    {brand_chips}
  </div>
  <h2>Frequently asked questions</h2>
  <div class="gp-faq">
{faq_html}
  </div>
  <div class="geo-verify"><cite>Source: JIASEN static catalog (53 OEM-numbered parts, 9 categories), {BASE}/catalog.html — verified {TODAY}.</cite></div>
</main>'''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/img/p01.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False, indent=2)}
</script>
<link rel="stylesheet" href="../styles.css">
<link rel="stylesheet" href="../guides/guides.css">
<style>
.crumbs{{font-size:14px;color:#5a6472;margin:14px 0}}
.ol-spec{{width:100%;border-collapse:collapse}}
.ol-spec th{{width:auto;text-align:left;background:#f4f6f8;padding:10px 12px;font-size:13px}}
.ol-spec td{{padding:10px 12px;border-bottom:1px solid #e8ecf1;vertical-align:middle}}
.cat-table td img{{border:1px solid #e3e6ea;border-radius:6px}}
.gp-faq h3{{margin:20px 0 6px;font-size:17px}}
.geo-verify{{margin-top:26px}}
.cat-intro p{{margin:12px 0;line-height:1.65}}
</style>
</head>
<body>
{header_up}
{body}
{footer_up}
</body>
</html>
'''

# ---- 1. write pages ----
CATDIR.mkdir(exist_ok=True)
for cat in CAT_META:
    (CATDIR / f'{CAT_SLUG[cat]}.html').write_text(build_page(cat), encoding='utf-8')
print('category pages written:', len(CAT_META))

cat_url = {c: f'{BASE}/categories/{CAT_SLUG[c]}.html' for c in CAT_META}

# ---- 2. catalog.html: category cells link ----
s = cat_src
orig = s
for cat in CAT_META:
    slug = CAT_SLUG[cat]
    esc_cat = html.escape(cat)
    # row pattern: ... <td>{brand}</td>\n      <td>{cat}</td> ... keep only table rows
    pat = re.compile(r'(<td class="c-num"><a href="parts/[^"]+">[^<]+</a></td>\s*<td><strong>[^<]+</strong></td>\s*<td>[^<]+</td>\s*<td>' + re.escape(esc_cat) + r'</td>)')
    def rep(m, slug=slug):
        return m.group(1).replace(f'<td>{esc_cat}</td>', f'<td><a href="categories/{slug}.html">{esc_cat}</a></td>')
    s = pat.sub(rep, s)
if s != orig:
    (ROOT / 'catalog.html').write_text(s, encoding='utf-8')
    print('catalog.html: category cells linked')
else:
    print('catalog.html: category cells already linked')

# ---- 3. index.html: static category block after cat-strip ----
idx_path = ROOT / 'index.html'
s = idx_path.read_text(encoding='utf-8')
marker = '<!-- GROWTH-CATEGORIES -->'
chips = '\n'.join(
    f'      <a class="chip" href="categories/{CAT_SLUG[c]}.html" style="text-decoration:none;display:inline-block">{esc(c)} ({len(by_cat[c])})</a>'
    for c in CAT_META)
block = f'''{marker}
<section class="cat-strip" id="browse-categories" style="padding-top:0">
  <div class="container">
    <div class="section-head compact">
      <div><h2>Browse Parts by Category</h2><p>Nine categories, 53 OEM-numbered parts — each page lists every part number with MOQ and quotation terms</p></div>
    </div>
    <div class="filter-chips">
{chips}
    </div>
  </div>
</section>
<!-- /GROWTH-CATEGORIES -->'''
if marker in s:
    s = re.sub(re.escape(marker) + r'.*?<!-- /GROWTH-CATEGORIES -->', lambda _: block, s, flags=re.S)
else:
    m = re.search(r'(<section class="cat-strip" id="categories">.*?</section>)', s, re.S)
    assert m, 'cat-strip not found'
    s = s[:m.end()] + '\n\n' + block + s[m.end():]
idx_path.write_text(s, encoding='utf-8')
print('index.html: static category block synced')

# ---- 4. parts/*.html: link category in spec table + add category link ----
n_upd = 0
for p in products:
    f = ROOT / 'parts' / f'{part_slugs[p["id"]]}.html'
    s = f.read_text(encoding='utf-8')
    cat = p['cat']
    esc_cat = html.escape(cat)
    old = f'<tr><th>Category</th><td>{esc_cat}</td></tr>'
    new = f'<tr><th>Category</th><td><a href="../categories/{CAT_SLUG[cat]}.html">{esc_cat}</a></td></tr>'
    if old in s:
        s = s.replace(old, new, 1)
        f.write_text(s, encoding='utf-8')
        n_upd += 1
print('part pages: category linked in', n_upd, 'pages')
# keep generator source in sync for future reruns
gen = (ROOT / '_gen_part_pages.py').read_text(encoding='utf-8')
old_line = '''      <tr><th>Category</th><td>{esc(p["cat"])}</td></tr>'''
new_line = '''      <tr><th>Category</th><td><a href="../categories/{CAT_SLUG[p["cat"]]}.html">{esc(p["cat"])}</a></td></tr>'''
if old_line in gen and 'CAT_SLUG' not in gen.split('def auth_sentence')[0]:
    gen = gen.replace(old_line, new_line, 1)
    gen = gen.replace("EMAIL = 'alex.zhou@hnautoparts.com'",
                      "EMAIL = 'alex.zhou@hnautoparts.com'\nCAT_SLUG = {'Gears & Shafts': 'gears-shafts', 'Synchronizers': 'synchronizers', 'Bearings': 'bearings', 'Valves & Control': 'valves-control', 'Sensors & Electrical': 'sensors-electrical', 'Seals & Gaskets': 'seals-gaskets', 'Housings & Covers': 'housings-covers', 'Oil Pump & PTO': 'oil-pump-pto', 'Repair Kits': 'repair-kits'}", 1)
    (ROOT / '_gen_part_pages.py').write_text(gen, encoding='utf-8')
    print('part-page generator synced')

# ---- 5. sitemap.xml ----
sm_path = ROOT / 'sitemap.xml'
s = sm_path.read_text(encoding='utf-8')
s = re.sub(r'  <url>\n    <loc>https://hnautoparts\.com/categories/[^<]*</loc>\n(?:.*?\n)*?  </url>\n', '', s)
entries = ''.join(
    f'  <url>\n    <loc>{cat_url[c]}</loc>\n    <lastmod>{TODAY}</lastmod>\n'
    f'    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n'
    for c in CAT_META)
s = s.replace('</urlset>', entries + '</urlset>')
sm_path.write_text(s, encoding='utf-8')
print('sitemap.xml: category entries synced, total urls =', s.count('<url>'))

# ---- 6. indexnow_urllist.json ----
il_path = ROOT / 'indexnow_urllist.json'
urls = json.load(open(il_path))
urls = [u for u in urls if '/categories/' not in u] + [cat_url[c] for c in CAT_META]
il_path.write_text(json.dumps(urls, ensure_ascii=False, indent=1), encoding='utf-8')
print('indexnow_urllist.json:', len(urls), 'urls')

# ---- 7. llms.txt ----
lm_path = ROOT / 'llms.txt'
s = lm_path.read_text(encoding='utf-8')
sec_re = re.compile(r'\n## Category Landing Pages \(9\)\n(?:- .*\n)+')
lines = '\n'.join(
    f'- {cat} ({len(by_cat[cat])} parts): {cat_url[cat]}' for cat in CAT_META)
section = f'\n## Category Landing Pages (9)\nOne page per category listing every OEM-numbered part with MOQ, quotation and freight terms.\n{lines}\n'
if sec_re.search(s):
    s = sec_re.sub('\n' + section.lstrip('\n'), s)
else:
    s = s.rstrip('\n') + '\n' + section
lm_path.write_text(s, encoding='utf-8')
print('llms.txt: category section synced')

# ---- 8. llms-full.txt ----
lf_path = ROOT / 'llms-full.txt'
s = lf_path.read_text(encoding='utf-8')
if 'URL: https://hnautoparts.com/categories/' in s:
    s = re.sub(r'\n={72}\nURL: https://hnautoparts\.com/categories/[^\n]*\n={72}\n(?:.|\n)*?(?=\n={72}\nURL: |\n$)',
               '\n', s)
chunks = []
for cat, m in CAT_META.items():
    items = by_cat[cat]
    qa = (f'Quick Answer: JIASEN supplies {len(items)} OEM-numbered {cat.lower()} parts — {m["examples"]} — '
          f'referenced to ' + ', '.join(sorted({p['brand'] for p in items})) + ' part numbers. MOQ 1 piece per part number; quotation within 12 hours.')
    txt = [qa, m['h1'].replace('&amp;', '&')] + m['intro']
    txt += [f'- OEM {p["model"]} — {clean_en(p["en"])} ({p["brand"]}) : {BASE}/parts/{part_slugs[p["id"]]}.html' for p in items]
    for q, a in cat_faq(cat, items):
        txt.append(f'Q: {q}\nA: {a}')
    chunks.append('=' * 72 + f'\nURL: {cat_url[cat]}\n' + '=' * 72 + '\n' + '\n'.join(txt) + '\n')
s = s.rstrip('\n') + '\n\n' + '\n'.join(chunks)
lf_path.write_text(s, encoding='utf-8')
print('llms-full.txt: 9 category sections synced')
