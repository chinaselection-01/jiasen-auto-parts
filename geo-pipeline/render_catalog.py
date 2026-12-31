#!/usr/bin/env python3
"""Render a crawler-readable static catalog of all 53 OEM-numbered parts."""
import json, os, html, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://hnautoparts.com/'
TEL_DISPLAY = '+86 152 9042 7751'
TEL_HREF = 'tel:+8615290427751'
CONTACT_EMAIL = 'alex.zhou@hnautoparts.com'
TODAY = datetime.date.today().isoformat()
p = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))

def mail(text, subject='Product Inquiry - JIASEN'):
    return 'mailto:%s?subject=%s&body=%s' % (CONTACT_EMAIL,
           urllib.parse.quote(subject, safe=''), urllib.parse.quote(text, safe=''))

rows = []
items_ld = []
for x in p:
    q = 'Hi, I need part no. %s (%s, %s). Please send your quotation.' % (x['model'], x['en'], x['brand'])
    rows.append('''<tr id="%s">
      <td><img src="%s" alt="%s %s part no. %s" loading="lazy"></td>
      <td class="c-id">%s</td>
      <td class="c-num">%s</td>
      <td><strong>%s</strong></td>
      <td>%s</td>
      <td>%s</td>
      <td><a class="c-wa" href="%s">Inquire</a></td>
    </tr>''' % (html.escape(x['id']), html.escape(x['img']), html.escape(x['brand']), html.escape(x['en']),
                html.escape(str(x['model'])), html.escape(x['id']),
                html.escape(str(x['model'])), html.escape(x['en']),
                html.escape(x['brand']), html.escape(x['cat']),
                mail(q, 'Part Inquiry - %s' % x['model'])))
    items_ld.append({
        '@type': 'ListItem', 'position': len(items_ld) + 1,
        'name': '%s %s — Part No. %s' % (x['brand'], x['en'], x['model']),
        'url': BASE + '#%s' % x['id']
    })

org = {
    '@type': 'Organization', '@id': BASE + '#organization',
    'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.', 'alternateName': 'JIASEN', 'url': BASE,
    'description': 'Authorized distributor of Fast Gear, SINOTRUK and Weichai Power; export supplier of heavy truck transmission replacement parts.',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Zhengzhou',
                'addressRegion': 'Henan', 'addressCountry': 'CN'}
}
itemlist = {'@type': 'ItemList', 'numberOfItems': len(p), 'itemListElement': items_ld}
ld = '\n'.join('<script type="application/ld+json">\n%s\n</script>' %
               json.dumps(b, ensure_ascii=False, indent=2) for b in [org, itemlist])

out = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Full Product Catalog — 53 OEM-Numbered Heavy Truck Transmission Parts | JIASEN</title>
<meta name="description" content="Complete JIASEN catalog of 53 OEM-numbered heavy truck transmission replacement parts across 9 categories and 7 brands: ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner.">
<meta name="keywords" content="heavy truck transmission parts catalog, ZF gearbox parts OEM numbers, Eaton transmission parts, synchronizer, valve block, oil pump">
<meta name="robots" content="index, follow">
<meta property="og:title" content="JIASEN Full Product Catalog — 53 OEM-Numbered Transmission Parts">
<meta property="og:description" content="53 OEM-numbered heavy truck transmission parts across 9 categories, sourced from Shiyan, China.">
<meta property="og:type" content="website">
<meta property="og:url" content="%(base)s">
<link rel="canonical" href="%(base)s">
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%%3E%%3Crect width='64' height='64' rx='12' fill='%%230d4a7a'%%3E%%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='%%23fff'%%3EJ%%3C/text%%3E%%3Ccircle cx='50' cy='16' r='6' fill='%%23e8791f'%%3E%%3C/svg%%3E">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css">
<link rel="stylesheet" href="guides/guides.css">
%(ld)s
</head>
<body>
<div class="topbar"><div class="container topbar-inner">
  <span class="tb-welcome">Heavy Truck Transmission Parts — Sourced from Shiyan, China</span>
  <div class="tb-links"><a href="%(tel)s">Tel %(tel_display)s</a><span class="tb-sep">|</span><a href="index.html">Main Site</a></div>
</div></div>
<header class="site-header"><div class="container header-inner">
  <a href="index.html" class="brand"><span class="brand-mark">JIA<span>S</span>EN</span><span class="brand-sub">TRANSMISSION PARTS</span></a>
  <nav class="main-nav"><a href="index.html">Products</a><a href="catalog.html">Full Catalog</a><a href="guides/index.html">Buyer's Guides</a><a href="index.html#contact">Contact</a></nav>
  <div class="header-actions"><a href="%(mail_gen)s" class="btn btn-wa">Email Inquiry</a></div>
</div></header>

<main class="gp-main"><div class="container gp-wrap">
  <nav class="gp-crumb"><a href="index.html">Home</a> / <span>Full Product Catalog</span></nav>
  <div class="gp-eyebrow">STATIC OEM CATALOG · 53 PARTS</div>
  <h1>Full Product Catalog — Heavy Truck Transmission Parts</h1>
  <div class="gp-quick"><strong>Quick answer:</strong> Zhengzhou Jiasen Auto Parts Co., Ltd. is an authorized distributor of Fast Gear (Shaanxi Fast Gear), SINOTRUK and Weichai Power, and lists 53 OEM-numbered heavy truck transmission replacement parts across 9 categories and 7 brands (ZF, Eaton, Volvo, WABCO, Dongfeng, Voith, Winner), sourced through a partner factory in Shiyan, China. Send the OEM part number, quantity and destination port for a formal quotation.</div>
  <div class="gp-auth"><strong>Authorized Distributor:</strong> Fast Gear (Shaanxi Fast Gear) &middot; SINOTRUK (China National Heavy Duty Truck Group) &middot; Weichai Power &mdash; authorization documents available on request. Independent export supplier for ZF, Eaton, Volvo and WABCO OEM-numbered replacement parts. <strong>MOQ 1 piece</strong> per part number &mdash; single units, samples and trial orders ship worldwide by international express; larger mixed orders consolidate by sea, air or express. <strong>Freight is paid by the buyer</strong> and quoted separately (EXW / freight collect; no free shipping).</div>
  <div class="gp-convert"><a href="%(mail_gen)s" class="btn btn-wa btn-lg">Email Inquiry →</a><a href="%(tel)s" class="btn btn-outline btn-lg">Call %(tel_display)s</a><a href="guides/zf-transmission-parts-supplier.html" class="btn btn-primary btn-lg">ZF Parts Buyer's Guide</a></div>

  <section class="gp-sec">
    <h2>All 53 OEM-Numbered Parts</h2>
    <p>Prices are quoted on inquiry — we do not publish unit prices online. Send the exact part number, quantity and destination port through the inquiry link on any row to receive a formal quotation within 12 hours. <strong>Part No.</strong> is the primary identifier; if you are unsure of your number, send photos and the gearbox model by email.</p>
    <div class="cat-table-wrap">
    <table class="cat-table"><thead><tr><th>Image</th><th>ID</th><th>Part No.</th><th>Description</th><th>Brand</th><th>Category</th><th>Inquiry</th></tr></thead>
    <tbody>
%(rows)s
    </tbody></table></div>
  </section>
</div></main>

<footer class="site-footer"><div class="container footer-inner">
  <div class="footer-brand"><span class="brand-mark">JIA<span>S</span>EN</span><p>Reliable heavy truck transmission parts, sourced direct and shipped worldwide.</p></div>
  <div class="footer-col"><h4>Explore</h4><a href="index.html">All Products</a><a href="catalog.html">Static Catalog</a><a href="guides/index.html">Buyer's Guides</a><a href="index.html#contact">Contact</a></div>
  <div class="footer-col"><h4>Contact</h4><a href="mailto:%(email)s">%(email)s</a><a href="%(tel)s">Tel %(tel_display)s</a><span>Zhengzhou Jiasen Auto Parts Co., Ltd.</span></div>
</div><div class="container footer-bottom"><span>© 2026 Zhengzhou Jiasen Auto Parts Co., Ltd. All rights reserved.</span><span>Products &amp; images sourced from partner factory in Shiyan, China.</span></div></footer>
<a href="%(tel)s" class="float-wa" aria-label="Call us">☎</a>
<a href="mailto:%(email)s" class="float-wa float-wx" aria-label="Email us" style="background:var(--primary);box-shadow:0 6px 24px rgba(13,74,122,.35)">✉</a>
</body>
</html>
''' % dict(base=BASE + 'catalog.html', ld=ld, rows='\n'.join(rows),
           email=CONTACT_EMAIL, tel=TEL_HREF, tel_display=TEL_DISPLAY,
           mail_gen=mail('Hi, I need heavy truck transmission parts. Please send your catalog and quotation.'))

# fix favicon stray tag
out = out.replace("rx='12' fill='%230d4a7a'></text>", "rx='12' fill='%230d4a7a'>")
open(os.path.join(ROOT, 'catalog.html'), 'w', encoding='utf-8').write(out)
print('rendered catalog.html:', len(p), 'parts')
