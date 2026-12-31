#!/usr/bin/env python3
"""JIASEN buyer landing page renderer + 4 validation gates + 5-point index registration.

Based on the STWADD GEO/SEO playbook (2026-12). Adapted for JIASEN.
Usage: python3 geo-pipeline/render_buyer_page.py [path/to/page.json ...]
       (no args = render all geo-pipeline/pages/*.json)
"""
import json, os, re, sys, html, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIPELINE = os.path.join(ROOT, 'geo-pipeline')
PAGES_DIR = os.path.join(PIPELINE, 'pages')
BASE = 'https://hnautoparts.com/'
TEL_DISPLAY = '+86 152 9042 7751'
TEL_HREF = 'tel:+8615290427751'
# Official company contact email.
CONTACT_EMAIL = 'alex.zhou@hnautoparts.com'
AUTH_STRIP = ('<div class="gp-auth"><strong>Authorized Distributor:</strong> '
              'Fast Gear (Shaanxi Fast Gear) &middot; SINOTRUK (China National Heavy Duty Truck Group) '
              '&middot; Weichai Power &mdash; authorization documents available on request. '
              'Independent export supplier for ZF, Eaton, Volvo and WABCO OEM-numbered replacement parts. '
              '<strong>MOQ 1 piece</strong> per part number &mdash; single units, samples and trial orders '
              'ship worldwide by international express; larger mixed orders consolidate by sea, air or express. '
              '<strong>Freight is paid by the buyer</strong> and quoted separately (EXW / freight collect; no free shipping).</div>')
TODAY = datetime.date.today().isoformat()

ORG = {
    '@id': BASE + '#organization',
    '@type': 'Organization',
    'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.',
    'alternateName': 'JIASEN',
    'url': BASE,
    'description': 'Authorized distributor of Fast Gear, SINOTRUK and Weichai Power; export supplier of heavy truck transmission replacement parts, sourcing from a partner factory in Shiyan, Hubei, China.',
    'address': {
        '@type': 'PostalAddress',
        'addressLocality': 'Zhengzhou',
        'addressRegion': 'Henan',
        'addressCountry': 'CN'
    }
}

# REDLINE: verified not-true / unverified claims. Any hit -> abort, do not write file.
REDLINE = [
    'since 2002', '20 years', '20+ years', 'founded in 2002', 'established 2002',
    'our own factory', 'our own production lines', 'we are a manufacturer',
    'iso 9001', 'iso-certified', 'sgs certified', 'tuv certified', 'lfgb',
    'fda certified', 'bsci certified', 'not a trading company',
    '973+', '100% quality pass rate', '100% fulfillment', 'a-level tax',
    '3-star supply chain', 'verified supplier', 'indicative fob', 'reference fob',
    'fob unit price', 'our fob price', 'fob / cif price',
    'placeholder', 'google search console', 'monthly searches', 'searches per month',
    '十堰永丽玮', 'stwadd', 'yongkang', 'welcome to our factory'
]

# OEM part numbers that actually exist in the local catalog (anti-fabrication check)
def valid_part_numbers():
    p = json.load(open(os.path.join(ROOT, 'products.json'), encoding='utf-8'))
    return set(str(x['model']).strip() for x in p if x.get('model'))


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))


def word_count(d):
    text = ' '.join([
        d['quick_answer'],
        ' '.join(strip_tags(sec['html']) for sec in d['sections']),
        ' '.join(f['q'] + ' ' + f['a'] for f in d['faqs'])
    ])
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'/-]*", text))


def rel_href(h):
    """Convert root-style /path (playbook convention) to relative path from guides/ dir."""
    if not h.startswith('/'):
        return h
    t = h.lstrip('/')
    if not t:
        return '../index.html'
    if t.startswith('guides/'):
        r = t[len('guides/'):]
        return r if r else 'index.html'
    return '../' + t


def rel_all(html_str):
    return re.sub(r'href="(/[^"]*)"', lambda m: 'href="%s"' % rel_href(m.group(1)), html_str)


def validate(d, all_slugs):
    """Four gates from the playbook + an OEM-number reality check."""
    # Collect every piece of visible text for redline check
    blob = ' '.join([
        d['title'], d['desc'], d['keywords'], d['quick_answer'],
        ' '.join(sec['h2'] + ' ' + sec['html'] for sec in d['sections']),
        ' '.join(f['q'] + ' ' + f['a'] for f in d['faqs'])
    ]).lower()
    hits = [w for w in REDLINE if w in blob]
    if hits:
        raise ValueError('[GATE 1 REDLINE] %s hits: %s' % (d['id'], hits))

    # Gate 2: internal links must resolve to real local files or this batch's slugs
    hrefs = re.findall(r'href="(/[^"]*)"', ' '.join(
        [sec['html'] for sec in d['sections']]
    ) + ' '.join(x['href'] for x in d['related']))
    for h in hrefs:
        path = h.lstrip('/').split('#')[0] or 'index.html'
        if path in all_slugs or os.path.exists(os.path.join(ROOT, path)):
            continue
        raise ValueError('[GATE 2 INTERNAL LINK] %s broken href: %s' % (d['id'], h))

    # Gate 3: JSON-LD must parse (built below, verified here)
    ld_blocks = build_jsonld(d)
    for i, blk in enumerate(ld_blocks):
        json.dumps(blk, ensure_ascii=False)  # serializable check
        json.loads(json.dumps(blk, ensure_ascii=False))

    # Gate 4: minimum word count
    wc = word_count(d)
    if wc < 850:
        raise ValueError('[GATE 4 WORD COUNT] %s has %d words (<850)' % (d['id'], wc))

    # Extra: OEM part numbers in the rendered HTML must exist in products.json
    known = valid_part_numbers()
    num_hits = set(re.findall(r'\b\d{7,10}\b', ' '.join(sec['html'] for sec in d['sections'])))
    unknown = [n for n in num_hits if n not in known]
    if unknown:
        raise ValueError('[GATE 5 OEM NUMBER] %s unknown part numbers: %s' % (d['id'], unknown))
    return wc


def mail_link(text, subject='Product Inquiry - JIASEN'):
    if not CONTACT_EMAIL:
        return '../index.html#contact'
    return 'mailto:%s?subject=%s&body=%s' % (CONTACT_EMAIL,
           urllib_quote(subject), urllib_quote(text))


def urllib_quote(s):
    import urllib.parse
    return urllib.parse.quote(s, safe='')


def build_jsonld(d):
    page_url = BASE + 'guides/' + d['slug']
    org = dict(ORG)
    if CONTACT_EMAIL:
        org['email'] = CONTACT_EMAIL
    article = {
        '@type': 'Article',
        '@id': page_url + '#article',
        'headline': d['title'],
        'description': d['desc'],
        'datePublished': TODAY,
        'dateModified': TODAY,
        'keywords': d['keywords'],
        'author': {'@id': ORG['@id']},
        'publisher': {'@id': ORG['@id']},
        'mainEntityOfPage': page_url,
        'inLanguage': 'en'
    }
    faq = {
        '@type': 'FAQPage',
        '@id': page_url + '#faq',
        'mainEntity': [{'@type': 'Question', 'name': f['q'],
                        'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}}
                       for f in d['faqs']]
    }
    crumb = {
        '@type': 'BreadcrumbList',
        '@id': page_url + '#breadcrumb',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
            {'@type': 'ListItem', 'position': 2, 'name': "Buyer's Guides", 'item': BASE + 'guides/index.html'},
            {'@type': 'ListItem', 'position': 3, 'name': d['title'], 'item': page_url}
        ]
    }
    return [article, org, faq, crumb]


H2_CONTEXT_DEPENDENT = re.compile(
    r'^where jiasen fits$|^where this |for this category|in this range|^how to read this report',
    re.I)


sys.path.insert(0, os.path.normpath(os.path.join(ROOT, '../seo-keywords')))
try:
    import fix_h2_self_contained as _h2fix
except ImportError:
    _h2fix = None


def normalize_h2(h2, d):
    """Make every H2 standalone-readable (GEO chunking rule): no vague 'Where JIASEN fits',
    no 'this range / this category / Where this X fits' that need surrounding context."""
    if _h2fix is None or not H2_CONTEXT_DEPENDENT.search(h2.strip()):
        return h2
    return _h2fix.fix(h2, d)


def render(d):
    page_url = BASE + 'guides/' + d['slug']
    ld = '\n'.join('<script type="application/ld+json">\n%s\n</script>' %
                   json.dumps(b, ensure_ascii=False, indent=2) for b in build_jsonld(d))
    sections_html = '\n'.join(
        '<section class="gp-sec"><h2>%s</h2>%s</section>' % (html.escape(normalize_h2(s['h2'], d)), rel_all(s['html']))
        for s in d['sections'])
    faq_html = '\n'.join(
        '<details class="gp-faq"><summary>%s</summary><p>%s</p></details>' %
        (html.escape(f['q']), html.escape(f['a'])) for f in d['faqs'])
    related_html = '\n'.join(
        '<a class="gp-related-card" href="%s">%s →</a>' %
        (html.escape(rel_href(x['href'])), html.escape(x['label'])) for x in d['related'])
    mailto = ('mailto:%s?subject=%s&body=%s' % (CONTACT_EMAIL,
              urllib_quote(d['mail_subject']), urllib_quote(d['mail_body']))) if CONTACT_EMAIL else '../index.html#contact'
    mail_gen = mail_link(d['wa_text'])
    # FAQ visible text matches FAQPage JSON-LD word for word (rendered inside details above)
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="keywords" content="%(keywords)s">
<meta name="robots" content="index, follow">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="article">
<meta property="og:url" content="%(url)s">
<meta property="og:locale" content="en_US">
<link rel="canonical" href="%(url)s">
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%%3E%%3Crect width='64' height='64' rx='12' fill='%%230d4a7a'%%3E%%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='%%23fff'%%3EJ%%3C/text%%3E%%3Ccircle cx='50' cy='16' r='6' fill='%%23e8791f'%%3E%%3C/svg%%3E">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
<link rel="stylesheet" href="../guides/guides.css">
%(ld)s
</head>
<body>
<div class="topbar"><div class="container topbar-inner">
  <span class="tb-welcome">Heavy Truck Transmission Parts — Sourced from Shiyan, China</span>
  <div class="tb-links"><a href="%(tel)s">Tel %(tel_display)s</a><span class="tb-sep">|</span><a href="../index.html">Main Catalog</a></div>
</div></div>
<header class="site-header"><div class="container header-inner">
  <a href="../index.html" class="brand"><span class="brand-mark">JIA<span>S</span>EN</span><span class="brand-sub">TRANSMISSION PARTS</span></a>
  <nav class="main-nav"><a href="../index.html">Products</a><a href="../catalog.html">Full Catalog</a><a href="index.html">Buyer's Guides</a><a href="../index.html#contact">Contact</a></nav>
  <div class="header-actions"><a href="%(mailto)s" class="btn btn-wa">Email Inquiry</a></div>
</div></header>

<main class="gp-main">
<div class="container gp-wrap">
  <nav class="gp-crumb" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="index.html">Buyer's Guides</a> / <span>%(cluster)s</span></nav>
  <div class="gp-eyebrow">B2B BUYER'S GUIDE · %(cluster)s</div>
  <h1>%(title)s</h1>

  <div class="gp-quick">
    <strong>Quick answer:</strong> %(quick)s
  </div>

  %(auth)s

  <div class="gp-convert">
    <a href="%(mailto)s" class="btn btn-wa btn-lg">Send Inquiry by Email →</a>
    <a href="%(tel)s" class="btn btn-outline btn-lg">Call %(tel_display)s</a>
    <a href="../catalog.html" class="btn btn-primary btn-lg">View 53-Part Catalog</a>
  </div>

  %(sections)s

  <section class="gp-sec gp-related">
    <h2>Related Buyer Guides &amp; Catalog</h2>
    <div class="gp-related-grid">%(related)s</div>
  </section>

  <section class="gp-sec">
    <h2>Frequently Asked Questions</h2>
    %(faq)s
  </section>

  <section class="gp-sec gp-next">
    <h2>Next Step — Get a Quotation</h2>
    <p>Send us four things and we will reply within 12 hours: <strong>(1) OEM part number</strong>, <strong>(2) quantity</strong>, <strong>(3) destination port</strong>, and <strong>(4) preferred shipping method</strong>. If you are unsure of the part number, send clear photos of the part and the gearbox model instead.</p>
    <div class="gp-convert">
      <a href="%(mailto)s" class="btn btn-wa btn-lg">Send Inquiry by Email →</a>
      <a href="%(tel)s" class="btn btn-outline btn-lg">Call %(tel_display)s</a>
      <a href="../index.html#contact" class="btn btn-primary btn-lg">Open Inquiry Form</a>
    </div>
    <div class="wechat-box" style="margin-top:20px;max-width:none;background:#fff">
      <img src="../assets/wechat-qr.jpg" alt="Scan to add JIASEN on WeChat">
      <div class="wc-txt"><small>WeChat</small><strong>Scan to add us on WeChat</strong><span>Add our WeChat for fast OEM part-number checks and quotations.</span></div>
    </div>
  </section>
</div>
</main>

<footer class="site-footer"><div class="container footer-inner">
  <div class="footer-brand"><span class="brand-mark">JIA<span>S</span>EN</span><p>Reliable heavy truck transmission parts, sourced direct and shipped worldwide.</p></div>
  <div class="footer-col"><h4>Explore</h4><a href="../index.html">All Products</a><a href="../catalog.html">Static Catalog</a><a href="index.html">Buyer's Guides</a><a href="../index.html#contact">Contact</a></div>
  <div class="footer-col"><h4>Contact</h4><a href="mailto:%(email)s">%(email)s</a><a href="%(tel)s">Tel %(tel_display)s</a><span>Zhengzhou Jiasen Auto Parts Co., Ltd.</span></div>
</div><div class="container footer-bottom"><span>© 2026 Zhengzhou Jiasen Auto Parts Co., Ltd. All rights reserved.</span><span>Products &amp; images sourced from partner factory in Shiyan, China.</span></div></footer>
<a href="%(tel)s" class="float-wa" aria-label="Call us">☎</a>
<a href="mailto:%(email)s" class="float-wa float-wx" aria-label="Email us" style="background:var(--primary);box-shadow:0 6px 24px rgba(13,74,122,.35)">✉</a>
</body>
</html>
''' % dict(title=html.escape(d['title']), desc=html.escape(d['desc']),
           keywords=html.escape(d['keywords']), url=page_url, ld=ld,
           id=html.escape(d['id']), cluster=html.escape(d['cluster']),
           quick=d['quick_answer'], auth=AUTH_STRIP, mailto=mailto, mail_gen=mail_gen,
           email=CONTACT_EMAIL, tel=TEL_HREF, tel_display=TEL_DISPLAY,
           sections=sections_html, related=related_html, faq=faq_html)


def register(d):
    """Five registration points, idempotent."""
    url = BASE + 'guides/' + d['slug']
    rel_url = 'guides/' + d['slug']

    # 1) guides/index.html — ensure a guide-card exists (rebuild hub from all page JSONs)
    rebuild_hub()

    # 2) llms.txt — authoritative + alphabetical index entries
    llms_p = os.path.join(ROOT, 'llms.txt')
    s = open(llms_p, encoding='utf-8').read()
    entry = '- [%s](%s)' % (d['title'], url)
    if url not in s:
        marker = '## Authoritative guides & pages\n'
        s = s.replace(marker, marker + entry + '\n', 1)
        idx_marker = '## Guides Index (A–Z)\n'
        if idx_marker not in s:
            s = s.rstrip('\n') + '\n\n' + idx_marker + entry + '\n'
        else:
            s = s.replace(idx_marker, idx_marker + entry + '\n', 1)
        open(llms_p, 'w', encoding='utf-8').write(s)

    # 3) sitemap.xml
    sm_p = os.path.join(ROOT, 'sitemap.xml')
    sm = open(sm_p, encoding='utf-8').read() if os.path.exists(sm_p) else '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n'
    if url not in sm:
        block = '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n' % (url, TODAY)
        sm = sm.replace('</urlset>', block + '</urlset>')
        open(sm_p, 'w', encoding='utf-8').write(sm)

    # 4) indexnow_urllist.json
    in_p = os.path.join(ROOT, 'indexnow_urllist.json')
    urls = json.load(open(in_p, encoding='utf-8')) if os.path.exists(in_p) else []
    if url not in urls:
        urls.append(url)
        json.dump(urls, open(in_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    # 5) internal keyword CSV (kept OUTSIDE the published site directory on purpose)
    csv_p = os.path.join(os.path.dirname(ROOT), 'seo-keywords', 'heavy-truck-parts-keywords.csv')
    lines = open(csv_p, encoding='utf-8').read().splitlines()
    out = []
    for ln in lines:
        if ln.startswith(d['id'] + ','):
            cols = ln.split(',')
            cols[9] = 'published'
            cols[10] = TODAY
            ln = ','.join(cols)
        out.append(ln)
    open(csv_p, 'w', encoding='utf-8').write('\n'.join(out) + '\n')


def rebuild_hub():
    """Rebuild guides/index.html from all published page JSONs (CollectionPage + cards)."""
    items = sorted(glob.glob(os.path.join(PAGES_DIR, '*.json')))
    pages = [json.load(open(f, encoding='utf-8')) for f in items]
    now = TODAY
    list_items = ',\n'.join(
        '    {"@type":"ListItem","position":%d,"name":%s,"url":"%s"}' % (
            i + 1, json.dumps(p['title'], ensure_ascii=False), BASE + 'guides/' + p['slug'])
        for i, p in enumerate(pages))
    cards = '\n'.join(
        '      <a class="guide-card" href="%s"><div class="gc-cat">%s</div><h3>%s</h3><p>%s</p><span class="gc-cta">Read guide →</span></a>' % (
            html.escape(p['slug']), html.escape(p['cluster']), html.escape(p['title']),
            html.escape(p['quick_answer'][:200] + '...'))
        for p in pages)
    hub = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Buyer's Guides | JIASEN Heavy Truck Transmission Parts</title>
<meta name="description" content="B2B buyer's guides for sourcing heavy truck transmission replacement parts from China: OEM part-number verification, quotation checklists, export shipping and supplier comparison.">
<link rel="canonical" href="%(base)sguides/index.html">
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%%3E%%3Crect width='64' height='64' rx='12' fill='%%230d4a7a'%%3E%%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='%%23fff'%%3EJ%%3C/text%%3E%%3Ccircle cx='50' cy='16' r='6' fill='%%23e8791f'%%3E%%3C/svg%%3E">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
<link rel="stylesheet" href="guides.css">
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "name": "Buyer's Guides — JIASEN",
  "url": "%(base)sguides/index.html",
  "dateModified": "%(now)s",
  "mainEntity": {
    "@type": "ItemList",
    "numberOfItems": %(n)d,
    "itemListElement": [
%(list_items)s
    ]
  }
}
</script>
</head>
<body>
<div class="topbar"><div class="container topbar-inner">
  <span class="tb-welcome">Heavy Truck Transmission Parts — Sourced from Shiyan, China</span>
  <div class="tb-links"><a href="%(tel)s">Tel %(tel_display)s</a><span class="tb-sep">|</span><a href="../index.html">Main Catalog</a></div>
</div></div>
<header class="site-header"><div class="container header-inner">
  <a href="../index.html" class="brand"><span class="brand-mark">JIA<span>S</span>EN</span><span class="brand-sub">TRANSMISSION PARTS</span></a>
  <nav class="main-nav"><a href="../index.html">Products</a><a href="../catalog.html">Full Catalog</a><a href="index.html">Buyer's Guides</a><a href="../index.html#contact">Contact</a></nav>
  <div class="header-actions"><a href="%(mailto)s" class="btn btn-wa">Email Inquiry</a></div>
</div></header>
<main class="gp-main"><div class="container gp-wrap">
  <nav class="gp-crumb"><a href="../index.html">Home</a> / <span>Buyer's Guides</span></nav>
  <div class="gp-eyebrow">SOURCING KNOWLEDGE · B2B</div>
  <h1>Buyer's Guides for Heavy Truck Transmission Parts</h1>
  <div class="gp-quick"><strong>Quick answer:</strong> Use these guides to verify OEM part numbers, compare Chinese supplier quotations, and plan export shipping for ZF, Eaton, Volvo and WABCO gearbox parts. JIASEN lists 53 OEM-numbered parts and replies within 12 hours.</div>
  %(auth)s
  <div class="gp-convert"><a href="%(mail_gen)s" class="btn btn-wa btn-lg">Email Inquiry →</a><a href="%(tel)s" class="btn btn-outline btn-lg">Call %(tel_display)s</a><a href="../catalog.html" class="btn btn-primary btn-lg">View 53-Part Catalog</a></div>
  <section class="gp-sec"><h2>All Guides</h2><div class="gp-hub-grid">
%(cards)s
  </div></section>
</div></main>
<footer class="site-footer"><div class="container footer-inner">
  <div class="footer-brand"><span class="brand-mark">JIA<span>S</span>EN</span><p>Reliable heavy truck transmission parts, sourced direct and shipped worldwide.</p></div>
  <div class="footer-col"><h4>Explore</h4><a href="../index.html">All Products</a><a href="../catalog.html">Static Catalog</a><a href="index.html">Buyer's Guides</a><a href="../index.html#contact">Contact</a></div>
  <div class="footer-col"><h4>Contact</h4><a href="mailto:%(email)s">%(email)s</a><a href="%(tel)s">Tel %(tel_display)s</a><span>Zhengzhou Jiasen Auto Parts Co., Ltd.</span></div>
</div><div class="container footer-bottom"><span>© 2026 Zhengzhou Jiasen Auto Parts Co., Ltd. All rights reserved.</span><span>Products &amp; images sourced from partner factory in Shiyan, China.</span></div></footer>
<a href="%(tel)s" class="float-wa" aria-label="Call us">☎</a>
<a href="mailto:%(email)s" class="float-wa float-wx" aria-label="Email us" style="background:var(--primary);box-shadow:0 6px 24px rgba(13,74,122,.35)">✉</a>
</body>
</html>
''' % dict(base=BASE, now=now, n=len(pages), list_items=list_items, cards=cards, auth=AUTH_STRIP,
           mail_gen=mail_link('Hi, I need heavy truck transmission parts. Please send your catalog and quotation.'),
           mailto=mail_link('Hi, I need heavy truck transmission parts. Please send your catalog and quotation.'),
           email=CONTACT_EMAIL, tel=TEL_HREF, tel_display=TEL_DISPLAY)
    open(os.path.join(ROOT, 'guides', 'index.html'), 'w', encoding='utf-8').write(hub)


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(PAGES_DIR, '*.json')))
    all_slugs = set(os.path.basename(f).replace('.json', '.html')
                    for f in glob.glob(os.path.join(PAGES_DIR, '*.json')))
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        wc = validate(d, all_slugs)
        out = os.path.join(ROOT, 'guides', d['slug'])
        open(out, 'w', encoding='utf-8').write(render(d))
        register(d)
        print('OK %s | %s | %d words | %s' % (d['id'], d['slug'], wc, out))


if __name__ == '__main__':
    main()
