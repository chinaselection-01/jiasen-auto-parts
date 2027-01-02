#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate one SEO landing page per OEM part number (53 pages in parts/),
link them from catalog.html + oem-lookup.html, and sync sitemap /
indexnow_urllist.json / llms.txt / llms-full.txt. Idempotent.
"""
import json, re, html, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent
PARTS = ROOT / 'parts'
BASE = 'https://hnautoparts.com'
TODAY = '2027-01-01'
EMAIL = 'alex.zhou@hnautoparts.com'
CAT_SLUG = {'Gears & Shafts': 'gears-shafts', 'Synchronizers': 'synchronizers', 'Bearings': 'bearings', 'Valves & Control': 'valves-control', 'Sensors & Electrical': 'sensors-electrical', 'Seals & Gaskets': 'seals-gaskets', 'Housings & Covers': 'housings-covers', 'Oil Pump & PTO': 'oil-pump-pto', 'Repair Kits': 'repair-kits'}
PHONE = '+86 152 9042 7751'
AUTH_BRANDS = {'Fast Gear', 'SINOTRUK', 'Weichai'}
# brand reference pages (brands/<slug>.html) — keep in sync with _gen_brand_pages.py
BRAND_SLUG = {'ZF': 'zf', 'Eaton': 'eaton', 'Wabco': 'wabco', 'Volvo': 'volvo',
              'Dongfeng': 'dongfeng', 'Winner': 'winner', 'Voith': 'voith'}
BRAND_DISPLAY = {'ZF': 'ZF', 'Eaton': 'Eaton', 'Wabco': 'WABCO', 'Volvo': 'Volvo',
                 'Dongfeng': 'Dongfeng', 'Winner': 'Winner', 'Voith': 'Voith'}

products = json.load(open(ROOT / 'products.json', encoding='utf-8'))
cats = collections.Counter(p['cat'] for p in products)

def slugify(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return s[:60].rstrip('-') or 'part'

def clean_en(en):
    return re.sub(r'^Wholesale\s+', '', en).strip()

def esc(t):
    return html.escape(t, quote=True)

# ---- build slugs (dedupe) ----
slugs = {}
used = set()
for p in products:
    base = slugify(f"{p['model']}-{clean_en(p['en'])}")
    s, n = base, 2
    while s in used:
        s = f'{base}-{n}'; n += 1
    used.add(s)
    slugs[p['id']] = s

# ---- fetch site header/footer/nav from catalog.html ----
cat_src = open(ROOT / 'catalog.html', encoding='utf-8').read()
header = re.search(r'<header.*?</header>', cat_src, re.S).group(0)
footer = re.search(r'<footer.*?</footer>', cat_src, re.S).group(0)

def uplevel(s):
    """prefix root-relative hrefs with ../ so they work from parts/"""
    def rep(m):
        pre, href = m.group(1), m.group(2)
        if href.startswith(('http', 'mailto:', 'tel:', '#', '../', '/')):
            return m.group(0)
        return f'{pre}../{href}"'
    return re.sub(r'(href=")((?!http|mailto:|tel:|#|\.\./)[^"]+)"', rep, s)

header_up, footer_up = uplevel(header), uplevel(footer)

FAQ_ITEMS_TMPL = [
    ('What is part number {num}?',
     'Part number {num} is listed in the JIASEN catalog as {name} in the {cat} category, referenced to {brand_ref} part numbering. JIASEN sources this part to the grade you specify — original / OEM-spec grade or aftermarket replacement grade — and confirms the exact source before quoting.'),
    ('What is the minimum order quantity for {num}?',
     'The minimum order quantity is 1 piece per part number, so you can order a single {name_lower} ({num}) as a sample or trial order and we ship it worldwide by international express. Larger wholesale orders can combine multiple part numbers into one consolidated shipment.'),
    ('How do I get a price for part {num}?',
     'Email {email} with part number {num}, your quantity and destination port, or use the one-click inquiry link on this page. JIASEN replies with a formal quotation within 12 hours. Freight is paid by the buyer (EXW / freight collect) and quoted separately.'),
]

def auth_sentence(brand):
    if brand in AUTH_BRANDS:
        return (f'JIASEN is an authorized distributor of {brand}; authorization documents '
                f'are available on request during buyer due diligence.')
    return (f'JIASEN is an independent export supplier of OEM-spec and aftermarket replacement '
            f'parts for {brand} OEM numbers. We do not claim authorization from {brand}, and we '
            f'never relabel aftermarket parts as genuine. Supply grade is confirmed with the '
            f'buyer before quoting.')

def page_text(p):
    """Plain-text body used both in the HTML page and in llms-full.txt."""
    name = clean_en(p['en'])
    num = p['model']
    brand_ref = f'{p["brand"]} part' if p['brand'] not in AUTH_BRANDS else f'{p["brand"]}'
    qa = (f'Quick Answer: OEM part number {num} — {name} — is available from JIASEN '
          f'(Zhengzhou Jiasen Auto Parts Co., Ltd.) in the {p["cat"]} category. '
          f'MOQ is 1 piece per part number, quotations are sent within 12 hours, '
          f'and all freight is paid by the buyer.')
    lines = [
        qa,
        f'OEM {num} — {name}',
        f'Part number {num} is a {name.lower()} for heavy truck manual transmissions, listed '
        f'under the {p["cat"]} category in the JIASEN catalog. {auth_sentence(p["brand"])}',
        'Supply and ordering terms: supply grade (original / OEM-spec or aftermarket replacement) '
        'is confirmed with the buyer before quoting; mixed grades, brands and categories can be '
        'consolidated into one export shipment. MOQ is 1 piece per part number; single-unit and '
        'sample orders ship worldwide by international express. Prices are not published on this '
        'website — send the part number, quantity and destination port and JIASEN replies with a '
        f'formal quotation within 12 hours. All shipping and freight costs are paid by the buyer '
        '(EXW / freight collect).',
        'Warranty: original / OEM-spec grade parts carry a 12-month warranty from the B/L date; '
        'aftermarket replacement grade parts carry a 6-month warranty against manufacturing '
        'defects confirmed by factory inspection. Confirmed defects are replaced in the next '
        'shipment or credited at invoice value, with replacement freight paid by JIASEN.',
        f'To order or price {num}: email {EMAIL} or call {PHONE}, or use the OEM part number '
        f'lookup tool at {BASE}/oem-lookup.html to check all 53 listed numbers instantly.',
    ]
    return lines

def faq_jsonld(p):
    items = []
    for q_t, a_t in FAQ_ITEMS_TMPL:
        subs = dict(num=p['model'], name=clean_en(p['en']),
                    name_lower=clean_en(p['en']).lower(), cat=p['cat'],
                    brand_ref=p['brand'], email=EMAIL)
        items.append({'q': q_t.format(**subs), 'a': a_t.format(**subs)})
    return items

def build_page(p):
    name = clean_en(p['en'])
    num = p['model']
    slug = slugs[p['id']]
    url = f'{BASE}/parts/{slug}.html'
    img_url = f'{BASE}/{p["img"]}'
    related = [q for q in products if q['cat'] == p['cat'] and q['id'] != p['id']][:3]
    faq = faq_jsonld(p)

    title = f'OEM {num} {name} — {p["brand"]}-Referenced Heavy Truck Transmission Part | JIASEN'
    desc = (f'Buy OEM part number {num} ({name}, {p["cat"]}) from JIASEN, China. '
            f'MOQ 1 piece, quotation within 12 hours, worldwide express shipping, '
            f'freight paid by buyer.')

    jsonld = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'Product',
             'name': f'OEM {num} {name}',
             'image': img_url,
             'description': desc,
             'sku': num, 'mpn': num,
             'category': p['cat'],
             'brand': {'@type': 'Brand', 'name': 'JIASEN'},
             'manufacturer': {'@type': 'Organization',
                              'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.'},
             'offers': {'@type': 'Offer', 'url': url,
                        'availability': 'https://schema.org/InStock',
                        'priceCurrency': 'USD',
                        'seller': {'@type': 'Organization',
                                   'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.'}}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{BASE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Product Catalog', 'item': f'{BASE}/catalog.html'},
                {'@type': 'ListItem', 'position': 3, 'name': f'OEM {num} {name}', 'item': url}]},
            {'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': f['q'],
                 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in faq]},
        ]
    }

    # visible FAQ must match JSON-LD verbatim
    faq_html = '\n'.join(
        f'      <h3>{esc(f["q"])}</h3>\n      <p>{esc(f["a"])}</p>' for f in faq)

    related_html = '\n'.join(
        f'        <li><a href="{slugs[q["id"]]}.html">OEM {q["model"]} — {esc(clean_en(q["en"]))}</a>'
        f' <span class="ol-cat">{esc(q["cat"])}</span></li>'
        for q in related)

    mail_subject = f'Part%20Inquiry%20-%20{esc(num)}'
    body_html = f'''<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="../catalog.html">Catalog</a> / OEM {esc(num)}</nav>
  <div class="gp-quick">{esc(page_text(p)[0])}</div>
  <h1>OEM {esc(num)} — {esc(name)}</h1>
  <p class="gp-sub">{esc(p["cat"])} · Referenced to {esc(p["brand"])} part numbering · JIASEN export catalog</p>
  <table class="cat-table ol-spec">
    <tbody>
      <tr><th>Part number</th><td><strong>{esc(num)}</strong></td></tr>
      <tr><th>Part name</th><td>{esc(name)}</td></tr>
      <tr><th>Category</th><td><a href="../categories/{CAT_SLUG[p["cat"]]}.html">{esc(p["cat"])}</a></td></tr>
      <tr><th>Brand reference</th><td><a href="../brands/{BRAND_SLUG[p["brand"]]}.html">{esc(BRAND_DISPLAY[p["brand"]])}</a></td></tr>
      <tr><th>Supply grade</th><td>Original / OEM-spec or aftermarket replacement — confirmed before quoting</td></tr>
      <tr><th>MOQ</th><td>1 piece per part number</td></tr>
      <tr><th>Freight</th><td>Paid by the buyer (EXW / freight collect), quoted separately</td></tr>
      <tr><th>Warranty</th><td>12 months (OEM-spec grade) / 6 months (aftermarket grade) — see <a href="../quality-warranty.html">quality and warranty policy</a></td></tr>
    </tbody>
  </table>
  <figure class="part-fig"><img src="../{p["img"]}" alt="{esc(name)} part no. {esc(num)}" loading="lazy"></figure>
  <div class="gp-auth">{auth_sentence(p["brand"])}</div>
  <div class="cta-row">
    <a class="c-wa" href="mailto:{EMAIL}?subject={mail_subject}&body=Hi%2C%20I%20need%20part%20no.%20{esc(num)}%20%28{esc(name)}%29.%20Quantity%3A%20%0ADestination%20port%3A%20">Email inquiry — reply within 12 hours</a>
    <a class="c-wa c-wa-2" href="tel:{PHONE.replace(' ', '')}">{esc(PHONE)}</a>
  </div>
  <p>Not the number you need? Check all 53 listed numbers in the <a href="../oem-lookup.html">OEM part number lookup tool</a>, or browse the <a href="../catalog.html">53-part heavy truck transmission parts catalog</a>. If your number is not listed, email photos of the part and your gearbox model to {esc(EMAIL)} — we source beyond the listed catalog.</p>
  <h2>Related parts in {esc(p["cat"])}</h2>
  <ul class="ol-related">
{related_html}
  </ul>
  <h2>Frequently asked questions about OEM {esc(num)}</h2>
  <div class="gp-faq">
{faq_html}
  </div>
  <div class="geo-verify"><cite>Source: JIASEN static catalog (53 OEM-numbered parts), {BASE}/catalog.html — verified {TODAY}.</cite></div>
</main>'''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img_url}">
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
.ol-spec th{{width:150px;text-align:left;background:#f4f6f8}}
.part-fig{{margin:18px 0}}
.part-fig img{{max-width:420px;width:100%;height:auto;border:1px solid #e3e6ea;border-radius:10px}}
.cta-row{{display:flex;gap:14px;margin:18px 0;flex-wrap:wrap;align-items:center}}
.c-wa-2{{white-space:nowrap}}
.ol-related{{padding-left:22px}}
.ol-related li{{margin:6px 0}}
.gp-faq h3{{margin:20px 0 6px;font-size:17px}}
.geo-verify{{margin-top:26px}}
</style>
</head>
<body>
{header_up}
{body_html}
{footer_up}
</body>
</html>
'''

# ---- 1. write pages ----
PARTS.mkdir(exist_ok=True)
written = []
for p in products:
    f = PARTS / f'{slugs[p["id"]]}.html'
    f.write_text(build_page(p), encoding='utf-8')
    written.append(f.name)
print(f'pages written: {len(written)} -> {written[0]} ... {written[-1]}')

part_url = {p['id']: f'{BASE}/parts/{slugs[p["id"]]}.html' for p in products}

# ---- 2. catalog.html: link part-number cell + ItemList urls ----
s = cat_src
for p in products:
    num, slug = p['model'], slugs[p['id']]
    old_cell = f'<td class="c-num">{num}</td>'
    new_cell = f'<td class="c-num"><a href="parts/{slug}.html">{num}</a></td>'
    if old_cell in s:
        s = s.replace(old_cell, new_cell, 1)
s = s.replace(f'"url": "{BASE}/#{{}}".format', '')  # no-op guard
s = re.sub(r'"url":\s*"https://hnautoparts\.com/#(P\d\d\d)"',
           lambda m: f'"url": "{part_url[m.group(1)]}"', s)
if s != cat_src:
    (ROOT / 'catalog.html').write_text(s, encoding='utf-8')
    print('catalog.html: part numbers linked + ItemList urls updated')
else:
    print('catalog.html: already up to date')

# ---- 3. oem-lookup.html: link part names ----
ol_path = ROOT / 'oem-lookup.html'
s = ol_path.read_text(encoding='utf-8')
orig = s
for p in products:
    num, slug = p['model'], slugs[p['id']]
    name = clean_en(p['en'])
    # link the strong name inside ol-row (only first occurrence per number row)
    pat = re.compile(r'(<tr class="ol-row" data-key="[^"]*' + re.escape(num.lower()) +
                     r'[^"]*">.*?)<td><strong>' + re.escape(name) + r'</strong>', re.S)
    m = pat.search(s)
    if m and f'<strong><a href="parts/{slug}.html">{name}</a></strong>' not in m.group(0):
        seg = m.group(0)
        seg2 = seg.replace(f'<td><strong>{name}</strong>',
                           f'<td><strong><a href="parts/{slug}.html">{name}</a></strong>', 1)
        s = s[:m.start()] + seg2 + s[m.end():]
if s != orig:
    ol_path.write_text(s, encoding='utf-8')
    print('oem-lookup.html: part names linked')
else:
    print('oem-lookup.html: already up to date')

# ---- 4. sitemap.xml ----
sm_path = ROOT / 'sitemap.xml'
s = sm_path.read_text(encoding='utf-8')
s = re.sub(r'  <url>\n    <loc>https://hnautoparts\.com/parts/[^<]*</loc>\n(?:.*?\n)*?  </url>\n', '', s)
entries = ''.join(
    f'  <url>\n    <loc>{part_url[p["id"]]}</loc>\n    <lastmod>{TODAY}</lastmod>\n'
    f'    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n'
    for p in products)
s = s.replace('</urlset>', entries + '</urlset>')
sm_path.write_text(s, encoding='utf-8')
print('sitemap.xml: parts/ entries synced')

# ---- 5. indexnow_urllist.json ----
il_path = ROOT / 'indexnow_urllist.json'
urls = json.load(open(il_path))
urls = [u for u in urls if '/parts/' not in u] + [part_url[p['id']] for p in products]
il_path.write_text(json.dumps(urls, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'indexnow_urllist.json: {len(urls)} urls')

# ---- 6. llms.txt ----
lm_path = ROOT / 'llms.txt'
s = lm_path.read_text(encoding='utf-8')
sec_re = re.compile(r'\n## Part Detail Pages \(53 OEM numbers\)\n(?:- .*\n)+')
part_lines = '\n'.join(
    f'- OEM {p["model"]} — {clean_en(p["en"])} ({p["brand"]}-referenced, {p["cat"]}): {part_url[p["id"]]}'
    for p in products)
section = f'\n## Part Detail Pages (53 OEM numbers)\nOne static page per OEM part number; each page states supply grade, MOQ 1 piece, 12-hour quotation and freight-paid-by-buyer terms.\n{part_lines}\n'
if sec_re.search(s):
    s = sec_re.sub('\n' + section.lstrip('\n'), s)
else:
    s = s.rstrip('\n') + '\n' + section
lm_path.write_text(s, encoding='utf-8')
print('llms.txt: part pages section synced')

# ---- 7. llms-full.txt ----
lf_path = ROOT / 'llms-full.txt'
s = lf_path.read_text(encoding='utf-8')
head_re = re.compile(r'\n={72}\nURL: https://hnautoparts\.com/parts/[^\n]*\n={72}\n(?:.|\n)*?(?=\n={72}\nURL: |\n$)')
if 'URL: https://hnautoparts.com/parts/' in s:
    s = head_re.sub('\n', s)
chunks = []
for p in products:
    url = part_url[p['id']]
    txt = '\n'.join(page_text(p)) + '\n'
    chunks.append(f'========================================================================\nURL: {url}\n========================================================================\n{txt}')
s = s.rstrip('\n') + '\n\n' + '\n\n'.join(chunks)
lf_path.write_text(s, encoding='utf-8')
print('llms-full.txt: 53 part sections synced')
