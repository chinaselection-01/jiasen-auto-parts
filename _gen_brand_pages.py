#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wave 3: brand reference pages (brands/<slug>.html x 7) + brand x category
cross-entry hub (brands.html).
Links from: part pages (Brand reference row), category pages (Brand ref. column
+ "Browse by brand reference" chips), catalog cells, homepage strip, OEM lookup
filter + brand cells, site nav/footer.
Syncs sitemap.xml / indexnow_urllist.json / llms.txt / llms-full.txt. Idempotent.
"""
import json, re, html, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent
BDIR = ROOT / 'brands'
BASE = 'https://hnautoparts.com'
TODAY = '2027-01-02'
EMAIL = 'alex.zhou@hnautoparts.com'
PHONE = '+86 152 9042 7751'

products = json.load(open(ROOT / 'products.json', encoding='utf-8'))

# ---------- shared maps (keep in sync with _gen_part_pages / _gen_category_pages) ----------
BRANDS_ORDER = ['ZF', 'Eaton', 'Wabco', 'Volvo', 'Dongfeng', 'Winner', 'Voith']
BRAND_SLUG = {'ZF': 'zf', 'Eaton': 'eaton', 'Wabco': 'wabco', 'Volvo': 'volvo',
              'Dongfeng': 'dongfeng', 'Winner': 'winner', 'Voith': 'voith'}
BRAND_DISPLAY = {'ZF': 'ZF', 'Eaton': 'Eaton', 'Wabco': 'WABCO', 'Volvo': 'Volvo',
                 'Dongfeng': 'Dongfeng', 'Winner': 'Winner', 'Voith': 'Voith'}
CAT_SLUG = {'Gears & Shafts': 'gears-shafts', 'Synchronizers': 'synchronizers',
            'Bearings': 'bearings', 'Valves & Control': 'valves-control',
            'Sensors & Electrical': 'sensors-electrical', 'Seals & Gaskets': 'seals-gaskets',
            'Housings & Covers': 'housings-covers', 'Oil Pump & PTO': 'oil-pump-pto',
            'Repair Kits': 'repair-kits'}
CATS_ORDER = list(CAT_SLUG.keys())

by_brand = collections.defaultdict(list)
by_cat = collections.defaultdict(list)
for p in products:
    by_brand[p['brand']].append(p)
    by_cat[p['cat']].append(p)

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

def part_url(p):
    return f'{BASE}/parts/{part_slugs[p["id"]]}.html'

def esc(t):
    return html.escape(t, quote=True)

def join_and(items):
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ', '.join(items[:-1]) + ' and ' + items[-1]

def auth_sentence(raw_brand):
    name = BRAND_DISPLAY[raw_brand]
    return (f'JIASEN is an independent export supplier of OEM-spec and aftermarket replacement '
            f'parts for {name} OEM numbers. We do not claim authorization from {name}, and we '
            f'never relabel aftermarket parts as genuine. Supply grade is confirmed with the '
            f'buyer before quoting.')

def cats_of(items):
    return [c for c in CATS_ORDER if any(p['cat'] == c for p in items)]

def cat_count_phrase(items):
    cs = cats_of(items)
    parts = [f'{c} ({sum(1 for p in items if p["cat"] == c)})' for c in cs]
    if len(cs) == 1:
        return f'in one category: {parts[0]}'
    return f'across {len(cs)} categories: ' + ', '.join(parts)

# ---------- per-brand editorial copy ----------
BRAND_INTRO = {
    'ZF': [
        'ZF part numbers make up 41 of the 53 parts in the JIASEN catalog, covering eight of the nine '
        'categories: gears and shafts (countershafts, helical gears, main shafts, output shafts, sun and '
        'planetary gears, and a turbine shaft), synchronizers, bearings, valves and control units, sensors, '
        'seals and gaskets, housings and covers, and oil pump and PTO parts including a hydraulic retarder assembly.',
        'Every part on this page is quoted by OEM number. Send the number, the gearbox model and the quantity; '
        'JIASEN confirms the supply grade (original / OEM-spec or aftermarket replacement) before quoting. '
        'MOQ is 1 piece per part number, quotation is within 12 hours, and freight is paid by the buyer '
        '(EXW / freight collect).',
    ],
    'Eaton': [
        'Six parts in the catalog are referenced to Eaton part numbers: four gears and shafts — countershaft '
        '4303238, transmission gear 4306541, main shaft K19202 and output shaft 4306305 — plus an 18-speed top '
        'cover assembly and an Eaton Cummins output shaft rotor repair kit (ECCN-1019).',
        'Each part is quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN '
        'confirms the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is '
        '1 piece per part number, quotation is within 12 hours, and freight is paid by the buyer '
        '(EXW / freight collect).',
    ],
    'Wabco': [
        'Two valves in the catalog are referenced to WABCO part numbers: a proportional valve (4800030590) '
        'and a valve (4728900220), both listed under Valves & Control.',
        'Both are quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN '
        'confirms the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is '
        '1 piece per part number, quotation is within 12 hours, and freight is paid by the buyer '
        '(EXW / freight collect).',
    ],
    'Volvo': [
        'One part in the catalog is referenced to a Volvo part number: a synchronizer sliding sleeve '
        '(20478729), listed under Synchronizers.',
        'It is quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN confirms '
        'the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is 1 piece '
        'per part number, quotation is within 12 hours, and freight is paid by the buyer (EXW / freight collect).',
    ],
    'Dongfeng': [
        'One part in the catalog is referenced to a Dongfeng part number: a release bearing (NT4867FO), '
        'listed under Bearings.',
        'It is quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN confirms '
        'the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is 1 piece '
        'per part number, quotation is within 12 hours, and freight is paid by the buyer (EXW / freight collect).',
    ],
    'Winner': [
        'One part in the catalog is referenced to a Winner part number: an oil pump assembly (1003977), '
        'listed under Oil Pump & PTO.',
        'It is quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN confirms '
        'the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is 1 piece '
        'per part number, quotation is within 12 hours, and freight is paid by the buyer (EXW / freight collect).',
    ],
    'Voith': [
        'One part in the catalog is referenced to a Voith part number: a retarder O-ring repair kit (VR115CT) '
        'with copper washers, listed under Repair Kits.',
        'It is quoted by OEM number: send the number, the gearbox model and the quantity, and JIASEN confirms '
        'the supply grade (original / OEM-spec or aftermarket replacement) before quoting. MOQ is 1 piece '
        'per part number, quotation is within 12 hours, and freight is paid by the buyer (EXW / freight collect).',
    ],
}

def brand_h1(raw):
    n = BRAND_DISPLAY[raw]
    if raw == 'ZF':
        return f'{n}-Referenced Heavy Truck Transmission Parts — OEM Part Numbers by Category'
    return f'{n}-Referenced Heavy Truck Transmission Parts — OEM Part Numbers'

def brand_faq(raw):
    items = by_brand[raw]
    name = BRAND_DISPLAY[raw]
    n = len(items)
    f1 = (f'Which {name} part numbers does JIASEN list?',
          f'JIASEN lists {n} part number{"s" if n != 1 else ""} referenced to {name} '
          f'{cat_count_phrase(items)}. Each number is shown in the tables on this page with a link to its '
          f'part page. Supply grade (original / OEM-spec or aftermarket replacement) is confirmed before '
          f'quoting; MOQ is 1 piece per part number.')
    f2 = (f'Is JIASEN an authorized {name} distributor?',
          f'No. JIASEN is an independent export supplier of OEM-spec and aftermarket replacement parts for '
          f'{name} OEM numbers and does not claim authorization from {name} or affiliation with {name}. '
          f'JIASEN\'s authorized-distributor status covers Fast Gear, SINOTRUK and Weichai Power only. '
          f'Supply grade is confirmed with the buyer before quoting, and aftermarket parts are never '
          f'relabelled as genuine.')
    f3 = (f'What is the MOQ for {name}-referenced parts?',
          f'MOQ is 1 piece per part number, so you can order a single {name}-referenced part as a sample or '
          f'trial order and ship it worldwide by international express. Parts from other brand pages and '
          f'categories can be combined into one consolidated shipment. Freight is paid by the buyer '
          f'(EXW / freight collect) and quoted separately.')
    f4 = (f'How do I get a price for a {name}-referenced part?',
          f'Email {EMAIL} with the OEM part number, quantity and destination port, or use the inquiry link '
          f'next to any part number on this page. JIASEN replies with a formal quotation within 12 hours. '
          f'No prices are published online — prices are quoted on inquiry only.')
    return [f1, f2, f3, f4]

BRAND_STYLE = '''<style>
.crumbs{font-size:14px;color:#5a6472;margin:14px 0}
.ol-spec{width:100%;border-collapse:collapse}
.ol-spec th{width:auto;text-align:left;background:#f4f6f8;padding:10px 12px;font-size:13px}
.ol-spec td{padding:10px 12px;border-bottom:1px solid #e8ecf1;vertical-align:middle}
.cat-table td img{border:1px solid #e3e6ea;border-radius:6px}
.gp-faq h3{margin:20px 0 6px;font-size:17px}
.geo-verify{margin-top:26px}
.cat-intro p{margin:12px 0;line-height:1.65}
.brand-cat h2{margin:34px 0 4px}
.brand-cat-more{margin:0 0 12px;font-size:14px;color:#5a6b7c}
.brand-cat-more a{color:#0d4a7a}
</style>'''

def build_brand_page(raw):
    name = BRAND_DISPLAY[raw]
    slug = BRAND_SLUG[raw]
    items = by_brand[raw]
    n = len(items)
    url = f'{BASE}/brands/{slug}.html'
    h1 = brand_h1(raw)
    cs = cats_of(items)
    faq = brand_faq(raw)

    qa = (f'Quick Answer: JIASEN lists {n} OEM-numbered part{"s" if n != 1 else ""} referenced to {name} '
          f'part numbers, {cat_count_phrase(items)}. Every {name}-referenced part number is listed below by '
          f'category with a link to its part page. MOQ is 1 piece per part number; quotation within 12 hours; '
          f'freight paid by the buyer.')
    desc = (f'{n} OEM part numbers referenced to {name} — {cat_count_phrase(items)}. Browse by category, '
            f'MOQ 1 piece per part number, quotation within 12 hours, freight paid by the buyer.')
    title = f'{name}-Referenced Heavy Truck Transmission Parts — OEM Part Numbers | JIASEN'

    chip_anchor = ' '.join(
        f'<a class="chip" href="#{CAT_SLUG[c]}" style="text-decoration:none;display:inline-block">{esc(c)} ({sum(1 for p in items if p["cat"] == c)})</a>'
        for c in cs)

    sections = []
    for c in cs:
        citems = [p for p in items if p['cat'] == c]
        rows = '\n'.join(
            f'<tr><td><img src="../{p["img"]}" alt="{esc(clean_en(p["en"]))} part no. {esc(p["model"])}" loading="lazy" style="width:64px;height:auto"></td>'
            f'<td class="c-num"><a href="../parts/{part_slugs[p["id"]]}.html">{esc(p["model"])}</a></td>'
            f'<td>{esc(clean_en(p["en"]))}</td>'
            f'<td><a class="c-wa" href="mailto:{EMAIL}?subject=Part%20Inquiry%20-%20{esc(p["model"])}&body=Hi%2C%20I%20need%20part%20no.%20{esc(p["model"])}%20%28{esc(clean_en(p["en"]))}%29.%20Quantity%3A%20">Inquire</a></td></tr>'
            for p in citems)
        sections.append(f'''<section class="brand-cat" id="{CAT_SLUG[c]}">
  <h2>{esc(c)} ({len(citems)})</h2>
  <p class="brand-cat-more">All {len(by_cat[c])} parts in this category: <a href="../categories/{CAT_SLUG[c]}.html">{esc(c)} category page</a></p>
  <div class="cat-table-wrap">
  <table class="cat-table ol-spec">
    <thead><tr><th>Image</th><th>Part No.</th><th>Description</th><th>Inquiry</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
</section>''')

    other_chips = ' '.join(
        f'<a class="chip" href="{BRAND_SLUG[b]}.html" style="text-decoration:none;display:inline-block">{esc(BRAND_DISPLAY[b])} ({len(by_brand[b])})</a>'
        for b in BRANDS_ORDER if b != raw and by_brand[b])

    intro_html = '\n'.join(f'  <p>{esc(x)}</p>' for x in BRAND_INTRO[raw])
    faq_html = '\n'.join(f'      <h3>{esc(q)}</h3>\n      <p>{esc(a)}</p>' for q, a in faq)

    jsonld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': h1, 'url': url,
             'description': f'{n} OEM-numbered parts referenced to {name} part numbers, '
                            f'{cat_count_phrase(items)}. MOQ 1 piece per part number; quotation within 12 hours.'},
            {'@type': 'ItemList', 'numberOfItems': n, 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1,
                 'name': f'{clean_en(p["en"])} — Part No. {p["model"]} ({p["cat"]})',
                 'url': part_url(p)}
                for i, p in enumerate(items)]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{BASE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Product Catalog', 'item': f'{BASE}/catalog.html'},
                {'@type': 'ListItem', 'position': 3, 'name': 'Brands', 'item': f'{BASE}/brands.html'},
                {'@type': 'ListItem', 'position': 4, 'name': name, 'item': url}]},
            {'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in faq]},
        ]
    }

    body = f'''<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="../catalog.html">Catalog</a> / <a href="../brands.html">Brands</a> / {esc(name)}</nav>
  <div class="gp-quick">{esc(qa)}</div>
  <h1>{esc(h1)}</h1>
  <p class="gp-sub">{n} OEM-numbered part{"s" if n != 1 else ""} · Referenced to {esc(name)} part numbering · Independent export supplier</p>
  <div class="gp-auth">{esc(auth_sentence(raw))}</div>
  <div class="cat-intro">
{intro_html}
  </div>
  <h2>On this page — {esc(name)}-referenced parts by category</h2>
  <div class="filter-chips">
    {chip_anchor}
  </div>
{chr(10).join(sections)}
  <p>Not the number you need? Search all 53 listed numbers with the <a href="../oem-lookup.html">OEM part number lookup tool</a>, or open the <a href="../brands.html">brand × category matrix</a>. If your number is not listed, email {esc(EMAIL)} with the OEM number, gearbox model and photos — JIASEN sources beyond the online catalog.</p>
  <h2>Other brand reference pages</h2>
  <div class="filter-chips">
    {other_chips} <a class="chip" href="../brands.html" style="text-decoration:none;display:inline-block">All 7 brands</a>
  </div>
  <h2>Frequently asked questions</h2>
  <div class="gp-faq">
{faq_html}
  </div>
  <div class="geo-verify"><cite>Source: JIASEN static catalog (53 OEM-numbered parts, 9 categories, 7 brand references), {BASE}/catalog.html — verified {TODAY}.</cite></div>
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
{BRAND_STYLE}
</head>
<body>
{{header_up}}
{body}
{{footer_up}}
</body>
</html>
'''

# ---------- hub page brands.html ----------
HUB_TITLE = 'Heavy Truck Transmission Parts by Brand & OEM Number — ZF, Eaton, WABCO | JIASEN'
HUB_H1 = 'Heavy Truck Transmission Parts by Brand Reference and OEM Number'

def hub_faq():
    return [
        ('How are the parts organized by brand and by OEM number?',
         'Each brand page groups every OEM part number under that brand reference by category and links to '
         'the individual part page. The brand × category matrix on this page connects each of the 7 brands '
         'with each of the 9 categories, so you can move from a brand to its category listings — or from a '
         'category page to the brands listed in it — in one click. To search a part number directly, use the '
         'OEM part number lookup tool.'),
        ('Does a brand reference mean JIASEN is authorized by that brand?',
         'No. A brand reference means the part number follows that manufacturer\'s numbering. JIASEN\'s '
         'authorized-distributor status covers Fast Gear, SINOTRUK and Weichai Power only. For ZF, Eaton, '
         'WABCO, Volvo, Dongfeng, Winner and Voith numbers JIASEN is an independent export supplier of '
         'OEM-spec and aftermarket replacement parts, does not claim authorization from those manufacturers, '
         'and never relabels aftermarket parts as genuine.'),
        ('Can parts from different brands be combined in one order?',
         'Yes. MOQ is 1 piece per part number. Parts from different brand pages and categories can be '
         'combined into one consolidated shipment. Freight is paid by the buyer (EXW / freight collect) and '
         'quoted separately; quotations are sent within 12 hours.'),
        ('What if my brand or part number is not listed on this site?',
         'The online catalog covers 53 OEM-numbered parts. If your brand reference or part number is not '
         'shown, email alex.zhou@hnautoparts.com with the OEM number, gearbox model and photos of the part; '
         'JIASEN will confirm availability and reply within 12 hours.'),
    ]

def build_hub():
    faq = hub_faq()
    total = len(products)
    brand_bits = ', '.join(f'{BRAND_DISPLAY[b]} ({len(by_brand[b])})' for b in BRANDS_ORDER)
    qa = (f'Quick Answer: JIASEN\'s {total} heavy truck transmission parts are listed under 7 brand '
          f'references — {brand_bits} — across 9 categories. Each brand page lists every part number under '
          f'that brand and links to its part page; the matrix below cross-links all 7 brands with all 9 '
          f'categories. MOQ is 1 piece per part number; quotation within 12 hours; freight paid by the buyer.')

    cards = []
    for b in BRANDS_ORDER:
        items = by_brand[b]
        name = BRAND_DISPLAY[b]
        slug = BRAND_SLUG[b]
        cs = cats_of(items)
        sample = ' · '.join(
            f'<a href="parts/{part_slugs[p["id"]]}.html">{esc(p["model"])}</a>' for p in items[:4])
        more = '' if len(items) <= 4 else f' <span style="color:#8a94a3">+{len(items) - 4} more</span>'
        cards.append(f'''      <div class="brand-card">
        <h3><a href="brands/{slug}.html">{esc(name)}</a></h3>
        <p class="brand-card-n">{len(items)} part{"s" if len(items) != 1 else ""} · {len(cs)} categor{"ies" if len(cs) != 1 else "y"}</p>
        <p class="brand-card-p">{sample}{more}</p>
        <a class="brand-card-go" href="brands/{slug}.html">View all {len(items)} {esc(name)} part numbers →</a>
      </div>''')

    # matrix: rows = brands, cols = 9 categories
    head = '<tr><th>Brand</th>' + ''.join(
        f'<th><a href="categories/{CAT_SLUG[c]}.html">{esc(c)}</a></th>' for c in CATS_ORDER) + '<th>Total</th></tr>'
    mrows = []
    for b in BRANDS_ORDER:
        name = BRAND_DISPLAY[b]
        slug = BRAND_SLUG[b]
        cells = []
        for c in CATS_ORDER:
            k = sum(1 for p in by_brand[b] if p['cat'] == c)
            if k:
                cells.append(f'<td><a href="brands/{slug}.html#{CAT_SLUG[c]}">{k}</a></td>')
            else:
                cells.append('<td style="color:#b8c0cc">—</td>')
        mrows.append(f'<tr><td><a href="brands/{slug}.html"><strong>{esc(name)}</strong></a></td>{"".join(cells)}'
                     f'<td><strong>{len(by_brand[b])}</strong></td></tr>')
    tot_cells = ''.join(
        f'<td><a href="categories/{CAT_SLUG[c]}.html">{len(by_cat[c])}</a></td>' for c in CATS_ORDER)
    mrows.append(f'<tr><td><strong>All brands</strong></td>{tot_cells}<td><strong>{total}</strong></td></tr>')

    faq_html = '\n'.join(f'    <h3>{esc(q)}</h3>\n    <p>{esc(a)}</p>' for q, a in faq)

    jsonld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': HUB_H1, 'url': f'{BASE}/brands.html',
             'description': f'Browse {total} OEM-numbered heavy truck transmission parts by brand reference '
                            f'(ZF, Eaton, WABCO, Volvo, Dongfeng, Winner, Voith) and category.'},
            {'@type': 'ItemList', 'numberOfItems': len(BRANDS_ORDER), 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1,
                 'name': f'{BRAND_DISPLAY[b]}-referenced heavy truck transmission parts ({len(by_brand[b])})',
                 'url': f'{BASE}/brands/{BRAND_SLUG[b]}.html'}
                for i, b in enumerate(BRANDS_ORDER)]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{BASE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Product Catalog', 'item': f'{BASE}/catalog.html'},
                {'@type': 'ListItem', 'position': 3, 'name': 'Brands', 'item': f'{BASE}/brands.html'}]},
            {'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in faq]},
        ]
    }
    desc = ('Browse 53 OEM-numbered heavy truck transmission parts by brand reference and category: '
            'ZF (41), Eaton (6), WABCO (2), Volvo, Dongfeng, Winner, Voith. MOQ 1 piece per part number; '
            'quotation within 12 hours.')

    main = f'''<main class="gp-main"><div class="container gp-wrap">
  <nav class="gp-crumb"><a href="index.html">Home</a> / <a href="catalog.html">Catalog</a> / <span>Brands</span></nav>
  <div class="gp-eyebrow">53 OEM NUMBERS · 7 BRAND REFERENCES · 9 CATEGORIES</div>
  <h1>{esc(HUB_H1)}</h1>
  <div class="gp-quick"><strong>Quick answer:</strong> {esc(qa).replace('Quick Answer: ', '')}</div>
  <div class="gp-auth"><strong>How a brand reference works:</strong> a brand page lists the part numbers whose numbering follows that manufacturer. JIASEN is an authorized distributor of Fast Gear, SINOTRUK and Weichai Power; for ZF, Eaton, WABCO, Volvo, Dongfeng, Winner and Voith numbers JIASEN is an independent export supplier, does not claim authorization from those manufacturers, and never relabels aftermarket parts as genuine.</div>

  <section class="gp-sec">
    <h2>Brand Reference Pages</h2>
    <p>Seven pages, one per brand reference. Each lists every OEM part number under that brand, grouped by category and linked to its part page.</p>
    <div class="brand-grid">
{chr(10).join(cards)}
    </div>
  </section>

  <section class="gp-sec">
    <h2>Brand × Category Cross-Reference</h2>
    <p>Rows are brand references, columns are categories. A number links straight to that brand page section listing those part numbers; a column heading opens the category page.</p>
    <div class="cat-table-wrap">
    <table class="cat-table brand-matrix">
      <thead>{head}</thead>
      <tbody>
{chr(10).join('        ' + r for r in mrows)}
      </tbody>
    </table>
    </div>
    <p>Looking for a single number instead? Search all 53 listed numbers in the <a href="oem-lookup.html">OEM part number lookup tool</a>, or open the <a href="catalog.html">full 53-part catalog</a>.</p>
  </section>

  <section class="gp-sec">
    <h2>Frequently Asked Questions</h2>
{faq_html}
  </section>

  <div class="gp-convert"><a href="oem-lookup.html" class="btn btn-primary btn-lg">Search by OEM part number →</a><a href="catalog.html" class="btn btn-outline btn-lg">53-part heavy truck transmission parts catalog</a></div>
</div></main>

<p class="geo-verify" style="max-width:960px;margin:0 auto 28px;padding:10px 16px;font-size:12px;line-height:1.6;color:#5a6b7c;border-top:1px solid #e3e8ee;">Verification &amp; sources: brand reference, category and part numbers on this page are published in <a href="catalog.html" style="color:#0d4a7a;">the static catalog</a>; MOQ, freight and warranty terms are published verbatim in <a href="llms.txt" style="color:#0d4a7a;">llms.txt</a>. <cite>Zhengzhou Jiasen Auto Parts Co., Ltd. — JIASEN — verified {TODAY}</cite></p>'''

    style = '''<style>
.brand-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;margin:16px 0 4px}
.brand-card{border:1px solid #e3e8ee;border-radius:10px;padding:16px 18px;background:#fff}
.brand-card h3{margin:0 0 4px;font-size:19px}
.brand-card h3 a{color:#0d4a7a;text-decoration:none}
.brand-card-n{margin:0 0 8px;font-size:13px;color:#5a6b7c}
.brand-card-p{margin:0 0 12px;font-size:13px;line-height:1.7}
.brand-card-p a{color:#0d4a7a}
.brand-card-go{font-size:13px;font-weight:600;color:#0d4a7a;text-decoration:none}
.brand-matrix td,.brand-matrix th{text-align:center}
.brand-matrix td:first-child,.brand-matrix th:first-child{text-align:left}
.brand-matrix td a{color:#0d4a7a}
</style>'''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(HUB_TITLE)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/brands.html">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(HUB_TITLE)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}/brands.html">
<meta property="og:image" content="{BASE}/assets/img/p01.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(HUB_TITLE)}">
<meta name="twitter:description" content="{esc(desc)}">
<script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False, indent=2)}
</script>
<link rel="stylesheet" href="styles.css">
<link rel="stylesheet" href="guides/guides.css">
{style}
</head>
<body>
{{header}}
{main}
{{footer}}
</body>
</html>
'''

# =====================================================================
# 0. nav: make sure "Brands" link exists (idempotent, in case generators ran on un-patched pages)
# =====================================================================
def patch_nav():
    n = 0
    for p in ROOT.rglob('*.html'):
        if p.parent == BDIR:
            continue
        s = p.read_text(encoding='utf-8')
        if 'brands.html">Brands<' in s or 'class="main-nav"' not in s:
            continue
        depth = '../' if p.parent != ROOT else ''
        old = f'<a href="{depth}catalog.html">Full Catalog</a>'
        if old in s:
            s = s.replace(old, old + f'<a href="{depth}brands.html">Brands</a>', 1)
            p.write_text(s, encoding='utf-8')
            n += 1
    return n

print('nav patched:', patch_nav())

# =====================================================================
# 1. write brand pages + hub
# =====================================================================
BDIR.mkdir(exist_ok=True)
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

for b in BRANDS_ORDER:
    page = build_brand_page(b)
    page = page.replace('{header_up}', header_up).replace('{footer_up}', footer_up)
    (BDIR / f'{BRAND_SLUG[b]}.html').write_text(page, encoding='utf-8')
print('brand pages written:', len(BRANDS_ORDER))

hub = build_hub().replace('{header}', header).replace('{footer}', footer)
(ROOT / 'brands.html').write_text(hub, encoding='utf-8')
print('hub written: brands.html')

# =====================================================================
# 2. catalog.html: brand cells -> brand pages
# =====================================================================
s = (ROOT / 'catalog.html').read_text(encoding='utf-8')
orig = s
for p in products:
    raw, disp, slug = p['brand'], BRAND_DISPLAY[p['brand']], BRAND_SLUG[p['brand']]
    pat = re.compile(r'(<tr id="' + p['id'] + r'">.*?</strong></td>\s*<td>)' + re.escape(raw) +
                     r'(</td>\s*<td><a href="categories/)', re.S)
    s2 = pat.sub(lambda m: f'{m.group(1)}<a href="brands/{slug}.html">{disp}</a>{m.group(2)}', s, count=1)
    s = s2
if s != orig:
    (ROOT / 'catalog.html').write_text(s, encoding='utf-8')
    print('catalog.html: brand cells linked')
else:
    print('catalog.html: brand cells already linked')

# =====================================================================
# 3. index.html: static brand strip after categories block
# =====================================================================
idx_path = ROOT / 'index.html'
s = idx_path.read_text(encoding='utf-8')
marker = '<!-- GROWTH-BRANDS -->'
chips = '\n'.join(
    f'      <a class="chip" href="brands/{BRAND_SLUG[b]}.html" style="text-decoration:none;display:inline-block">{BRAND_DISPLAY[b]} ({len(by_brand[b])})</a>'
    for b in BRANDS_ORDER)
block = f'''{marker}
<section class="cat-strip" id="browse-brands" style="padding-top:0">
  <div class="container">
    <div class="section-head compact">
      <div><h2>Browse Parts by Brand Reference</h2><p>Seven brand pages — every OEM part number grouped by category and linked to its part page · <a href="brands.html">brand × category matrix</a></p></div>
    </div>
    <div class="filter-chips">
{chips}
      <a class="chip" href="brands.html" style="text-decoration:none;display:inline-block">All 7 brands →</a>
    </div>
  </div>
</section>
<!-- /GROWTH-BRANDS -->'''
if marker in s:
    s = re.sub(re.escape(marker) + r'.*?<!-- /GROWTH-BRANDS -->', lambda _: block, s, flags=re.S)
else:
    m = re.search(r'(<!-- /GROWTH-CATEGORIES -->)', s)
    assert m, 'GROWTH-CATEGORIES end marker not found'
    s = s[:m.end()] + '\n\n' + block + s[m.end():]
idx_path.write_text(s, encoding='utf-8')
print('index.html: brand strip synced')

# =====================================================================
# 4. oem-lookup.html: brand filter chips + data-brand + linked brand cells + JS
# =====================================================================
ol_path = ROOT / 'oem-lookup.html'
s = ol_path.read_text(encoding='utf-8')
by_id = {p['id']: p for p in products}

def patch_ol_row(m):
    row = m.group(0)
    m_id = re.search(r'<td class="c-id">(P\d+)</td>', row)
    if not m_id or m_id.group(1) not in by_id:
        return row
    p = by_id[m_id.group(1)]
    raw, disp, slug = p['brand'], BRAND_DISPLAY[p['brand']], BRAND_SLUG[p['brand']]
    row = re.sub(r'^<tr class="ol-row"', f'<tr class="ol-row" data-brand="{disp}"', row, count=1)
    row = row.replace(f'<td>{raw}</td>', f'<td><a href="brands/{slug}.html">{disp}</a></td>', 1)
    return row

s = re.sub(r'<tr class="ol-row".*?</tr>', patch_ol_row, s, flags=re.S)

# chips block before the search box
chips_html = ('    <div class="ol-brands filter-chips" style="margin-bottom:14px;align-items:center">\n'
              f'      <button type="button" class="chip active" data-brand="">All brands ({len(products)})</button>\n'
              + ''.join(f'      <button type="button" class="chip" data-brand="{BRAND_DISPLAY[b]}">{BRAND_DISPLAY[b]} ({len(by_brand[b])})</button>\n'
                        for b in BRANDS_ORDER)
              + '    </div>\n')
s = re.sub(r'\s*<div class="ol-brands filter-chips".*?</div>\n', '\n', s, flags=re.S)
anchor = '    <div class="ol-search">'
assert anchor in s
s = s.replace(anchor, chips_html + anchor, 1)

new_js = """<script>
(function() {
  var q = document.getElementById('ol-q'), rows = document.querySelectorAll('.ol-row'),
      status = document.getElementById('ol-status'), nf = document.getElementById('ol-notfound'),
      chips = document.querySelectorAll('.ol-brands .chip'), brand = '';
  function norm(s) { return (s || '').toLowerCase().replace(/[\\s\\-\\.–—_/]/g, ''); }
  function run() {
    var v = norm(q.value), n = 0;
    rows.forEach(function(r) {
      var okB = !brand || r.getAttribute('data-brand') === brand;
      var okQ = !v || r.getAttribute('data-key').replace(/[\\s\\-]/g, '').indexOf(v) !== -1 || r.getAttribute('data-key').indexOf(v) !== -1;
      if (okB && okQ) { r.style.display = ''; n++; } else { r.style.display = 'none'; }
    });
    var scope = brand ? (' — brand filter: <b>' + brand + '</b>') : '';
    nf.style.display = (n || !v) ? 'none' : 'block';
    if (!v) {
      status.innerHTML = brand
        ? ('Showing <b>' + n + '</b> of 53 parts' + scope)
        : 'Showing <b>53</b> of 53 parts — full catalog view';
      return;
    }
    status.innerHTML = n
      ? ('Showing <b>' + n + '</b> of 53 parts for \u201c' + q.value.replace(/</g, '&lt;') + '\u201d' + scope)
      : 'No listed match for \u201c' + q.value.replace(/</g, '&lt;') + '\u201d' + scope;
  }
  chips.forEach(function(c) {
    c.addEventListener('click', function() {
      brand = c.getAttribute('data-brand') || '';
      chips.forEach(function(x) { x.classList.toggle('active', x === c); });
      run();
    });
  });
  q.addEventListener('input', run);
})();
</script>"""
js_re = re.compile(r'<script>\s*\(function\(\) \{\s*var q = document\.getElementById\(.ol-q.\).*?</script>', re.S)
assert js_re.search(s), 'oem-lookup script not found'
s = js_re.sub(lambda _: new_js, s, count=1)
ol_path.write_text(s, encoding='utf-8')
print('oem-lookup.html: brand filter + brand links patched')

# =====================================================================
# 5. sitemap.xml / indexnow / llms.txt / llms-full.txt
# =====================================================================
brand_url = {b: f'{BASE}/brands/{BRAND_SLUG[b]}.html' for b in BRANDS_ORDER}
hub_url = f'{BASE}/brands.html'

sm_path = ROOT / 'sitemap.xml'
s = sm_path.read_text(encoding='utf-8')
s = re.sub(r'  <url>\n    <loc>https://hnautoparts\.com/brands(?:\.html|/[^<]*)</loc>\n(?:.*?\n)*?  </url>\n', '', s)
entries = (f'  <url>\n    <loc>{hub_url}</loc>\n    <lastmod>{TODAY}</lastmod>\n'
           f'    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>\n')
entries += ''.join(
    f'  <url>\n    <loc>{brand_url[b]}</loc>\n    <lastmod>{TODAY}</lastmod>\n'
    f'    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n'
    for b in BRANDS_ORDER)
s = s.replace('</urlset>', entries + '</urlset>')
sm_path.write_text(s, encoding='utf-8')
print('sitemap.xml: brand entries synced, total urls =', s.count('<url>'))

il_path = ROOT / 'indexnow_urllist.json'
urls = json.load(open(il_path))
urls = [u for u in urls if '/brands/' not in u and not u.rstrip('/').endswith('/brands.html')] + \
       [hub_url] + [brand_url[b] for b in BRANDS_ORDER]
il_path.write_text(json.dumps(urls, ensure_ascii=False, indent=1), encoding='utf-8')
print('indexnow_urllist.json:', len(urls), 'urls')

lm_path = ROOT / 'llms.txt'
s = lm_path.read_text(encoding='utf-8')
sec_re = re.compile(r'\n## Brand Reference Pages \(7\)\n(?:.*\n)+?(?=\n## |\n*$)')
lines = '\n'.join(f'- {BRAND_DISPLAY[b]} ({len(by_brand[b])} part{"s" if len(by_brand[b]) != 1 else ""}): {brand_url[b]}' for b in BRANDS_ORDER)
section = (f'\n## Brand Reference Pages (7)\n'
           f'One page per OEM brand reference listing every part number under that brand, grouped by category. '
           f'Cross-entry hub with the brand × category matrix: {hub_url}\n{lines}\n')
if sec_re.search(s):
    s = sec_re.sub('\n' + section.lstrip('\n'), s)
else:
    s = s.rstrip('\n') + '\n' + section
lm_path.write_text(s, encoding='utf-8')
print('llms.txt: brand section synced')

lf_path = ROOT / 'llms-full.txt'
s = lf_path.read_text(encoding='utf-8')
if 'URL: https://hnautoparts.com/brands' in s:
    s = re.sub(r'\n={72}\nURL: https://hnautoparts\.com/brands(?:\.html|/[^\n]*)\n={72}\n(?:.|\n)*?(?=\n={72}\nURL: |\n$)',
               '\n', s)
chunks = []
# hub chunk
hub_qa = (f'Quick Answer: JIASEN\'s {len(products)} heavy truck transmission parts are listed under 7 brand references — '
          + ', '.join(f'{BRAND_DISPLAY[b]} ({len(by_brand[b])})' for b in BRANDS_ORDER) + ' — across 9 categories. '
          'MOQ is 1 piece per part number; quotation within 12 hours; freight paid by the buyer.')
txt = [hub_qa, HUB_H1,
       'Authorized distributor of Fast Gear, SINOTRUK and Weichai Power; independent export supplier for ZF, Eaton, WABCO, Volvo, Dongfeng, Winner and Voith numbers — no authorization claimed from those manufacturers.']
txt += [f'- {BRAND_DISPLAY[b]} ({len(by_brand[b])} parts, {len(cats_of(by_brand[b]))} categories): {brand_url[b]}' for b in BRANDS_ORDER]
for b in BRANDS_ORDER:
    txt.append(f'  {BRAND_DISPLAY[b]} by category: ' + ', '.join(
        f'{c} ({sum(1 for p in by_brand[b] if p["cat"] == c)})' for c in cats_of(by_brand[b])))
for q, a in hub_faq():
    txt.append(f'Q: {q}\nA: {a}')
chunks.append('=' * 72 + f'\nURL: {hub_url}\n' + '=' * 72 + '\n' + '\n'.join(txt) + '\n')

for b in BRANDS_ORDER:
    items = by_brand[b]
    name = BRAND_DISPLAY[b]
    qa_b = (f'Quick Answer: JIASEN lists {len(items)} OEM-numbered part{"s" if len(items) != 1 else ""} referenced to '
            f'{name} part numbers, {cat_count_phrase(items)}. MOQ is 1 piece per part number; quotation within 12 hours; '
            f'freight paid by the buyer.')
    txt = [qa_b, brand_h1(b), auth_sentence(b)] + BRAND_INTRO[b]
    for c in cats_of(items):
        txt.append(f'[{c}]')
        txt += [f'- OEM {p["model"]} — {clean_en(p["en"])} : {part_url(p)}'
                for p in items if p['cat'] == c]
    for q, a in brand_faq(b):
        txt.append(f'Q: {q}\nA: {a}')
    chunks.append('=' * 72 + f'\nURL: {brand_url[b]}\n' + '=' * 72 + '\n' + '\n'.join(txt) + '\n')

s = s.rstrip('\n') + '\n\n' + '\n'.join(chunks)
lf_path.write_text(s, encoding='utf-8')
print('llms-full.txt: hub + 7 brand sections synced')
