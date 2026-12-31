#!/usr/bin/env python3
"""GEO hardening pass for hnautoparts.com.

Idempotent, fact-safe additions:
  1. Twitter Card + missing OG tags on every published page
  2. FAQPage + BreadcrumbList on catalog.html and guides/index.html
     (FAQ questions/answers copied verbatim from the already-published homepage FAQ)
  3. loading="lazy" on non-first images
  4. Verification / <cite> line pointing to llms.txt + catalog + contact
  5. llms-full.txt (full-text corpus of all published pages for AI crawlers)
  6. Trust pages: about.html, contact.html, privacy.html, terms.html, 404.html
  7. sitemap.xml + indexnow_urllist.json + robots.txt update

No invented claims: no founding year, no certifications, no prices, no free shipping,
no authorization for ZF/Eaton/Volvo/WABCO.
"""
import glob
import html
import json
import os
import re
from html.parser import HTMLParser

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BASE = 'https://hnautoparts.com/'
EMAIL = 'alex.zhou@hnautoparts.com'
TEL = '+86 152 9042 7751'
TEL_HREF = '+8615290427751'
TODAY = '2026-12-31'
MARK = '<!-- GEO-HARDEN:START -->'
MARK_END = '<!-- GEO-HARDEN:END -->'

PAGES = sorted(p for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
               if 'zohoverify' not in p and os.path.basename(p) != '404.html')


def rel_url(path):
    return BASE + os.path.relpath(path, ROOT).replace(os.sep, '/')


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def strip_mark(s):
    return re.sub(re.escape(MARK) + r'.*?' + re.escape(MARK_END), '', s, flags=re.S)


def get_meta(s, attr, key):
    m = re.search(r'<meta[^>]+' + attr + r'=["\']' + re.escape(key) + r'["\'][^>]+content=["\']([^"\']*)["\']', s, re.I)
    if not m:
        m = re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+' + attr + r'=["\']' + re.escape(key) + r'["\']', s, re.I)
    return html.unescape(m.group(1)).strip() if m else ''


def get_title(s):
    m = re.search(r'<title>(.*?)</title>', s, re.S | re.I)
    return html.unescape(m.group(1)).strip() if m else 'JIASEN — Heavy Truck Transmission Parts'


def get_canonical(s):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', s, re.I)
    return m.group(1) if m else rel_url(_CURRENT)


def homepage_faq():
    s = read(os.path.join(ROOT, 'index.html'))
    blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', s, re.S)
    for b in blocks:
        try:
            j = json.loads(b)
        except Exception:
            continue
        for obj in (j if isinstance(j, list) else [j]):
            if obj.get('@type') == 'FAQPage':
                return obj.get('mainEntity', [])
    return []


def social_tags(s, url):
    title = html.escape(get_title(s), quote=True)
    desc = html.escape(get_meta(s, 'name', 'description') or
                       'OEM-numbered heavy truck transmission replacement parts from China. MOQ 1 piece; freight paid by buyer.',
                       quote=True)
    out = []
    for prop, val in [('og:title', title), ('og:description', desc), ('og:type', 'website'),
                      ('og:url', html.escape(url, quote=True)), ('og:locale', 'en_US'),
                      ('og:site_name', 'JIASEN — Heavy Truck Transmission Parts')]:
        if not re.search(r'<meta[^>]+property=["\']' + re.escape(prop) + r'["\']', s, re.I):
            out.append('<meta property="%s" content="%s">' % (prop, val))
    for name, val in [('twitter:card', 'summary'), ('twitter:title', title),
                      ('twitter:description', desc)]:
        if not re.search(r'<meta[^>]+name=["\']' + re.escape(name) + r'["\']', s, re.I):
            out.append('<meta name="%s" content="%s">' % (name, val))
    return out


def extra_jsonld(path, faq_items, s=None):
    url = rel_url(path)
    depth = os.path.relpath(path, ROOT).count(os.sep)
    prefix = '../' * depth
    out = []
    if os.path.basename(path) == 'catalog.html':
        crumbs = [('Home', prefix + 'index.html'), ('Full Catalog', 'catalog.html')]
    elif path.endswith('guides/index.html'):
        crumbs = [('Home', '../index.html'), ("Buyer's Guides", 'index.html')]
    else:
        crumbs = []
    current = s if s is not None else read(path)
    if crumbs and 'BreadcrumbList' not in current:
        els = []
        for i, (name, href) in enumerate(crumbs, 1):
            full = BASE + (href.replace('../', '').replace('index.html', '') if href == '../index.html' else href)
            if href == '../index.html':
                full = BASE
            els.append({'@type': 'ListItem', 'position': i, 'name': name, 'item': full})
        out.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                    'itemListElement': els})
    if faq_items and 'FAQPage' not in current:
        out.append({'@context': 'https://schema.org', '@type': 'FAQPage',
                    '@id': url + '#faq', 'mainEntity': faq_items})
    return out


def faq_section(faq_items):
    parts = ['<section class="gp-sec" id="faq"><h2>Frequently Asked Questions About Ordering JIASEN Truck Transmission Parts</h2>']
    for item in faq_items:
        parts.append('<h3>%s</h3><p>%s</p>' % (html.escape(item['name']),
                                               html.escape(item['acceptedAnswer']['text'])))
    parts.append('</section>')
    return '\n'.join(parts)


def verify_line(path):
    depth = os.path.relpath(path, ROOT).count(os.sep)
    prefix = '../' * depth
    return (
        '<p class="geo-verify" style="max-width:960px;margin:0 auto 28px;padding:10px 16px;'
        'font-size:12px;line-height:1.6;color:#5a6b7c;border-top:1px solid #e3e8ee;">'
        'Verification &amp; sources: company identity, MOQ, freight and authorization scope are '
        'published verbatim in <a href="%sllms.txt" style="color:#0d4a7a;">llms.txt</a>; '
        'the 53 OEM part numbers are listed in <a href="%scatalog.html" style="color:#0d4a7a;">the catalog</a>. '
        'Authorization documents for Fast Gear, SINOTRUK and Weichai Power are available on request '
        'at <a href="mailto:%s" style="color:#0d4a7a;">%s</a>. '
        '<cite>Zhengzhou Jiasen Auto Parts Co., Ltd. — JIASEN</cite></p>'
    ) % (prefix, prefix, EMAIL, EMAIL)


class TextExtractor(HTMLParser):
    SKIP = {'script', 'style', 'noscript', 'svg', 'head'}
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.buf = []
    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in ('p', 'div', 'h1', 'h2', 'h3', 'h4', 'li', 'tr', 'section', 'br', 'td', 'th'):
            self.buf.append('\n')
    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip > 0:
            self.skip -= 1
        if tag in ('p', 'h1', 'h2', 'h3', 'h4', 'li', 'section'):
            self.buf.append('\n')
    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def clean_text(s):
    ex = TextExtractor()
    ex.feed(s)
    txt = ''.join(ex.buf)
    txt = html.unescape(txt)
    lines = [re.sub(r'[ \t]+', ' ', ln).strip() for ln in txt.splitlines()]
    out, seen = [], set()
    for ln in lines:
        if len(ln) < 3:
            continue
        if ln in seen and len(ln) < 120:
            continue
        seen.add(ln)
        out.append(ln)
    return '\n'.join(out)


def page_shell(title, desc, body, extra_ld=None, canonical_file=None):
    url = BASE + (canonical_file or '')
    ld = ''
    org = {
        '@context': 'https://schema.org', '@type': 'Organization',
        '@id': BASE + '#organization', 'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.',
        'alternateName': 'JIASEN', 'url': BASE, 'email': EMAIL,
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Zhengzhou',
                    'addressRegion': 'Henan', 'addressCountry': 'CN'}
    }
    for obj in [org] + (extra_ld or []):
        ld += '<script type="application/ld+json">\n%s\n</script>\n' % json.dumps(obj, ensure_ascii=False, indent=2)
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="index, follow">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="%(title)s">
<meta name="twitter:description" content="%(desc)s">
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%%3E%%3Crect width='64' height='64' rx='12' fill='%%230d4a7a'%%3E%%3Ctext x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='%%23fff'%%3EJ%%3C/text%%3E%%3C/svg%%3E">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css">
<link rel="stylesheet" href="guides/guides.css">
%(ld)s
</head>
<body>
%(body)s
</body>
</html>
""" % {'title': html.escape(title, quote=True), 'desc': html.escape(desc, quote=True),
       'url': html.escape(url, quote=True), 'ld': ld, 'body': body}


def footer():
    return """<footer class="site-footer"><div class="container footer-inner">
  <div class="footer-brand"><span class="brand-mark">JIA<span>S</span>EN</span>
    <p>Reliable heavy truck transmission parts, sourced direct and shipped worldwide.</p></div>
  <div class="footer-col"><h4>Explore</h4><a href="index.html">Home</a><a href="catalog.html">Catalog</a><a href="guides/index.html">Buyer's Guides</a><a href="about.html">About</a></div>
  <div class="footer-col"><h4>Policies</h4><a href="contact.html">Contact</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms of Sale</a><a href="quality-warranty.html">Warranty &amp; Quality</a></div>
  <div class="footer-col"><h4>Contact</h4><a href="mailto:%(e)s">%(e)s</a><a href="tel:%(t)s">%(tel)s</a><span>Zhengzhou Jiasen Auto Parts Co., Ltd.</span></div>
</div><div class="container footer-bottom"><span>© 2026 Zhengzhou Jiasen Auto Parts Co., Ltd. All rights reserved.</span><span>Products &amp; images sourced from partner factory in Shiyan, China.</span></div></footer>
""" % {'e': EMAIL, 't': TEL_HREF, 'tel': TEL}


def topbar():
    return """<div class="topbar"><div class="container topbar-inner">
  <span class="tb-welcome">Heavy Truck Transmission Parts — Sourced from Shiyan, China</span>
  <div class="tb-links"><a href="tel:%(t)s">Tel %(tel)s</a><span class="tb-sep">|</span><a href="index.html">Main Catalog</a></div>
</div></div>""" % {'t': TEL_HREF, 'tel': TEL}


def make_trust_pages():
    pages = {}

    about = topbar() + """
<main class="gp-main"><div class="container gp-wrap">
<p class="gp-crumb"><a href="index.html">Home</a> / About</p>
<h1>About Zhengzhou Jiasen Auto Parts Co., Ltd. (JIASEN)</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> Zhengzhou Jiasen Auto Parts Co., Ltd. (brand: JIASEN) is a China-based export supplier of heavy truck transmission replacement parts, sourcing from a partner factory in Shiyan, Hubei. It is an authorized distributor of Fast Gear (Shaanxi Fast Gear), SINOTRUK and Weichai Power, and an independent export supplier for ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner OEM numbers. MOQ is 1 piece per part number; freight is paid by the buyer.</div>
<section class="gp-sec"><h2>Who We Are and How We Source</h2>
<p>JIASEN is the export brand of Zhengzhou Jiasen Auto Parts Co., Ltd., based in Zhengzhou, Henan, China. We supply replacement parts for heavy truck transmissions and are backed by a partner factory in Shiyan, Hubei — China's commercial vehicle and transmission manufacturing base. We are an export supplier and distribution company; we are not the owner of the manufacturing plant and do not describe ourselves as the original equipment manufacturer.</p>
<p>Our online catalog lists 53 OEM-numbered parts across 9 categories: gears and shafts, synchronizers, bearings, valves and control, sensors and electrical, seals and gaskets, housings and covers, oil pump and PTO, and repair kits.</p></section>
<section class="gp-sec"><h2>Authorized Distribution vs Independent Supply</h2>
<p>Zhengzhou Jiasen Auto Parts Co., Ltd. is an <strong>authorized distributor of Fast Gear (Shaanxi Fast Gear), SINOTRUK (China National Heavy Duty Truck Group) and Weichai Power</strong>. Authorization documents are available on request during buyer due diligence.</p>
<p>For the ZF, Eaton, Volvo and WABCO OEM numbers in our catalog, JIASEN is an independent export supplier of OEM-spec and aftermarket replacement parts. We do not claim authorization from those manufacturers.</p></section>
<section class="gp-sec"><h2>Supply Grade, MOQ and Freight Policy</h2>
<p>We source to the grade the buyer specifies for each part number — original / OEM-spec grade or aftermarket replacement grade — and confirm the exact source before quoting. Mixed grades, brands and categories can be assembled to the buyer's list and consolidated into one export shipment. We do not supply counterfeit or trademark-infringing parts, and never relabel aftermarket parts as genuine.</p>
<p>Minimum order quantity is <strong>1 piece per part number</strong>. Single-unit, sample and trial orders ship worldwide by international express; larger orders can be consolidated by sea, air or express. Prices are not published on this website: send the OEM part number, quantity and destination port and we reply with a formal quotation within 12 hours. All shipping and freight costs are <strong>paid by the buyer</strong> (EXW / freight collect) and quoted separately; we do not offer free shipping.</p></section>
<section class="gp-sec"><h2>Warranty and After-Sales</h2>
<p>Original / OEM-spec grade parts carry a 12-month warranty from the B/L date and aftermarket replacement grade parts carry a 6-month warranty against manufacturing defects confirmed by factory inspection. Confirmed defects are replaced in the next shipment or credited at invoice value, with replacement freight paid by JIASEN. See the <a href="quality-warranty.html">Warranty Policy and Quality Commitment</a> for coverage, exclusions and the claim procedure.</p></section>
<section class="gp-sec"><h2>How to Contact JIASEN</h2>
<p>Email <a href="mailto:%(e)s">%(e)s</a> or call <a href="tel:%(t)s">%(tel)s</a>. See our <a href="contact.html">Contact page</a> for the inquiry template and WeChat QR code.</p></section>
</main>""" % {'e': EMAIL, 't': TEL_HREF, 'tel': TEL} + footer()
    pages['about.html'] = page_shell(
        'About JIASEN | Zhengzhou Jiasen Auto Parts Co., Ltd.',
        'Learn who Zhengzhou Jiasen Auto Parts Co., Ltd. is: authorized distributor of Fast Gear, SINOTRUK and Weichai Power, independent export supplier of OEM-numbered heavy truck transmission parts from Shiyan, China.',
        about, canonical_file='about.html')

    contact = topbar() + """
<main class="gp-main"><div class="container gp-wrap">
<p class="gp-crumb"><a href="index.html">Home</a> / Contact</p>
<h1>Contact JIASEN — Request a Part Quotation</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> Send the OEM part number, quantity and destination port to <a href="mailto:%(e)s">%(e)s</a> or call <a href="tel:%(t)s">%(tel)s</a>. We verify the part number and reply with a formal quotation (price, lead time, shipping) within 12 hours. MOQ is 1 piece per part number; freight is paid by the buyer.</div>
<section class="gp-sec"><h2>Direct Contact Details</h2>
<ul>
<li><strong>Company:</strong> Zhengzhou Jiasen Auto Parts Co., Ltd. (brand: JIASEN)</li>
<li><strong>Email:</strong> <a href="mailto:%(e)s">%(e)s</a></li>
<li><strong>Phone:</strong> <a href="tel:%(t)s">%(tel)s</a></li>
<li><strong>WeChat:</strong> scan the QR code below</li>
</ul>
<img src="assets/wechat-qr.jpg" alt="JIASEN WeChat QR code for heavy truck parts inquiries" loading="lazy" style="max-width:220px;height:auto;border:1px solid #e3e8ee;border-radius:8px;padding:6px;">
</section>
<section class="gp-sec"><h2>What to Include in Your Inquiry</h2>
<p>To receive an accurate quotation within 12 hours, send the following by email or phone:</p>
<ul>
<li>OEM part number(s) from our <a href="catalog.html">catalog</a> or your own list</li>
<li>Required quantity per part number (MOQ 1 piece)</li>
<li>Preferred supply grade: original / OEM-spec or aftermarket replacement</li>
<li>Destination port or country and preferred shipping method (sea, air or international express)</li>
<li>Your company name and contact details</li>
</ul>
<p><strong>Example inquiry:</strong> "Please quote part no. 1316303033, quantity 2 pcs, OEM-spec grade, delivered to Dubai, by express. Please confirm lead time and freight separately."</p>
<p>We do not publish prices on the website. Every quotation states the part price (EXW) and the buyer-paid freight separately; we do not offer free shipping.</p></section>
</main>""" % {'e': EMAIL, 't': TEL_HREF, 'tel': TEL} + footer()
    pages['contact.html'] = page_shell(
        'Contact JIASEN | Request a Heavy Truck Parts Quotation',
        'Contact Zhengzhou Jiasen Auto Parts Co., Ltd. at alex.zhou@hnautoparts.com or +86 152 9042 7751. Send OEM part number, quantity and destination port for a quotation within 12 hours.',
        contact, canonical_file='contact.html')

    privacy = topbar() + """
<main class="gp-main"><div class="container gp-wrap">
<p class="gp-crumb"><a href="index.html">Home</a> / Privacy</p>
<h1>Privacy Notice</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> This website does not create user accounts or take payments. Information you send us voluntarily in an inquiry — such as your name, company, email, phone number, OEM part numbers and destination port — is used only to verify parts, prepare quotations and handle orders, and is not sold or rented to third parties. Write to <a href="mailto:%(e)s">%(e)s</a> to request deletion.</div>
<section class="gp-sec"><h2>Information We Receive</h2>
<p>We do not require registration and do not collect payment card details on this website. When you contact us by email, phone or WeChat, we receive the details you choose to provide: contact information, company details, part numbers, quantities, destination port and any other information included in your message.</p></section>
<section class="gp-sec"><h2>How We Use It</h2>
<p>We use that information to verify OEM part numbers, prepare and send quotations, arrange shipment and after-sales communication, and keep records needed for export documentation. We do not sell, rent or trade your contact details to other parties.</p></section>
<section class="gp-sec"><h2>Your Choices</h2>
<p>You can ask us to correct or delete the contact information you have sent us at any time by writing to <a href="mailto:%(e)s">%(e)s</a>. Standard email and web-server logs may be retained as needed for security and business record-keeping.</p></section>
</main>""" % {'e': EMAIL} + footer()
    pages['privacy.html'] = page_shell(
        'Privacy Notice | JIASEN Heavy Truck Transmission Parts',
        'How Zhengzhou Jiasen Auto Parts Co., Ltd. handles the contact and inquiry information you send through hnautoparts.com.',
        privacy, canonical_file='privacy.html')

    terms = topbar() + """
<main class="gp-main"><div class="container gp-wrap">
<p class="gp-crumb"><a href="index.html">Home</a> / Terms of Sale</p>
<h1>Terms of Sale and Quotation Basis</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> JIASEN does not publish prices on this website. All orders are quoted on inquiry by OEM part number, quantity and destination port, with MOQ 1 piece per part number. Trade terms are EXW / freight collect, payment by T/T or L/C, and all shipping and freight costs are paid by the buyer. Warranty: 12 months from the B/L date for original / OEM-spec grade parts and 6 months for aftermarket replacement grade parts against manufacturing defects.</div>
<section class="gp-sec"><h2>Quotation and Minimum Order</h2>
<p>Prices shown nowhere on this site are binding only when issued in a formal quotation. To obtain a quotation, send the OEM part number, required quantity, supply grade and destination port to <a href="mailto:%(e)s">%(e)s</a>. We verify the part number and reply within 12 hours. MOQ is 1 piece per part number; single units, samples and trial orders are accepted.</p></section>
<section class="gp-sec"><h2>Supply Scope and Grade</h2>
<p>We supply to the grade specified by the buyer (original / OEM-spec or aftermarket replacement) and confirm the exact source before quoting. We do not supply counterfeit or trademark-infringing parts and do not relabel aftermarket parts as genuine. Authorized-distributor status applies specifically to Fast Gear, SINOTRUK and Weichai Power; for ZF, Eaton, Volvo and WABCO OEM numbers JIASEN is an independent supplier.</p></section>
<section class="gp-sec"><h2>Delivery, Freight and Payment</h2>
<p>Trade terms are EXW / freight collect. Parts ship worldwide by sea, air or international express according to the buyer's instruction. All shipping and freight costs are paid by the buyer and quoted separately from the part price; we do not offer free shipping. Payment terms are T/T or L/C, confirmed in the order contract. Lead time and packing terms are stated in the quotation and order contract for each order.</p></section>
<section class="gp-sec"><h2>Warranty and Returns</h2>
<p>Original / OEM-spec grade parts carry a 12-month warranty from the B/L date; aftermarket replacement grade parts carry a 6-month warranty. The warranty covers manufacturing defects in material and workmanship confirmed by factory inspection. A confirmed defect is replaced in the next shipment or credited at invoice value, at the buyer's choice, and JIASEN pays the freight for the replacement part. Defective parts are returned only for high-value items when the factory requests it, and return freight is paid by JIASEN when the defect is confirmed. The full policy, exclusions and claim procedure are on our <a href="quality-warranty.html">Warranty Policy and Quality Commitment</a> page; the final terms for each order are those stated in the quotation and order contract.</p></section>
</main>""" % {'e': EMAIL} + footer()
    pages['terms.html'] = page_shell(
        'Terms of Sale | JIASEN Heavy Truck Transmission Parts',
        'Quotation basis, MOQ 1 piece, EXW / freight collect, buyer-paid shipping, T/T or L/C terms for Zhengzhou Jiasen Auto Parts Co., Ltd.',
        terms, canonical_file='terms.html')

    notfound = topbar() + """
<main class="gp-main"><div class="container gp-wrap">
<h1>Page Not Found (404)</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> The page you requested does not exist. Use the links below to open our <a href="catalog.html">53-part catalog</a>, <a href="guides/index.html">buyer's guides</a> or <a href="contact.html">contact page</a>, or email <a href="mailto:%(e)s">%(e)s</a> with your OEM part number.</div>
<p><a class="btn btn-primary" href="index.html">Back to Home</a> <a class="btn" href="catalog.html">Browse Catalog</a> <a class="btn" href="contact.html">Request a Quote</a></p>
</main>""" % {'e': EMAIL} + footer()
    pages['404.html'] = page_shell(
        'Page Not Found | JIASEN Heavy Truck Transmission Parts',
        'The requested JIASEN page was not found. Browse the catalog or contact us with your OEM part number.',
        notfound, canonical_file='404.html')

    # Warranty & Quality page (12-month OEM-spec / 6-month aftermarket; seller pays replacement freight)
    warranty_faqs = [
        ('What warranty does JIASEN offer on heavy truck transmission parts?',
         'JIASEN offers a 12-month warranty from the B/L date on original / OEM-spec grade parts and a 6-month warranty on aftermarket replacement grade parts. It covers manufacturing defects in material and workmanship confirmed by factory inspection, such as cracks, out-of-tolerance dimensions, incorrect hardness, defective synchronizer rings, and bearing or seal failures not caused by installation. Normal wear, improper installation, overloading, poor lubrication or maintenance, accident, modification, labour costs and parts not supplied by JIASEN are not covered. Liability is limited to the invoice value of the defective part, and final terms are stated in each quotation and order contract.'),
        ('How do I make a warranty claim, and who pays the replacement freight?',
         'Email your order or invoice number, OEM part number, B/L date, vehicle model, installation date and mileage, plus photos and a short video of the fault to alex.zhou@hnautoparts.com. We reply within 2 business days. If factory inspection confirms a manufacturing defect, you choose a replacement in your next shipment or a credit at invoice value, and JIASEN pays the freight for the replacement part. The defective part is returned only for high-value items when the factory requests it, and return freight is paid by JIASEN when the defect is confirmed. Transit shortages or shipping damage must be reported within 7 days of delivery with photos of the carton, label and parts.'),
        ('When does the JIASEN warranty start, and does it cover labour costs?',
         'The warranty period starts on the B/L date: 12 months for original / OEM-spec grade parts and 6 months for aftermarket replacement grade parts. Labour costs for removal, installation or workshop time are not covered, and liability is limited to the invoice value of the defective part. A replacement part supplied under warranty carries the remaining warranty period of the original part.'),
        ('Does the buyer still pay freight on the original order?',
         'Yes. On the original order, all shipping and freight costs are paid by the buyer and quoted separately, as stated in our Terms of Sale. The freight JIASEN pays is limited to shipping of warranty replacement parts after a manufacturing defect is confirmed by factory inspection, plus return freight of the defective part where a return is requested.'),
    ]
    w_faq_html = '\n'.join('<h3>%s</h3><p>%s</p>' % (html.escape(q, quote=False), html.escape(a, quote=False))
                           for q, a in warranty_faqs)
    w_faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
                '@id': BASE + 'quality-warranty.html#faq',
                'mainEntity': [{'@type': 'Question', 'name': q,
                                'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in warranty_faqs]}
    w_crumb_ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                  'itemListElement': [
                      {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
                      {'@type': 'ListItem', 'position': 2, 'name': 'Warranty & Quality',
                       'item': BASE + 'quality-warranty.html'}]}
    warranty_inner = """
<main class="gp-main"><div class="container gp-wrap">
<p class="gp-crumb"><a href="index.html">Home</a> / Warranty &amp; Quality</p>
<h1>Warranty Policy and Quality Commitment</h1>
<div class="gp-quick"><strong>Quick Answer:</strong> JIASEN offers a 12-month warranty from the B/L date on original / OEM-spec grade parts and a 6-month warranty on aftermarket replacement grade parts, covering manufacturing defects in material and workmanship confirmed by factory inspection. Claims are answered within 2 business days. Confirmed defects are replaced in the next shipment or credited at invoice value, and JIASEN pays the freight for warranty replacement parts.</div>
<section class="gp-sec"><h2>Warranty Period by Supply Grade</h2>
<ul>
<li><strong>Original / OEM-spec grade parts:</strong> 12 months from the B/L date.</li>
<li><strong>Aftermarket replacement grade parts:</strong> 6 months from the B/L date.</li>
</ul>
<p>The warranty applies to parts supplied by Zhengzhou Jiasen Auto Parts Co., Ltd. (JIASEN) and confirmed as defective by factory inspection. A replacement part supplied under warranty carries the remaining warranty period of the original part.</p></section>
<section class="gp-sec"><h2>What the JIASEN Warranty Covers</h2>
<p>The warranty covers manufacturing defects in material and workmanship, including:</p>
<ul>
<li>cracks or fractures in gears, shafts, housings or covers;</li>
<li>dimensions outside the specified tolerance;</li>
<li>incorrect hardness or heat treatment;</li>
<li>defective synchronizer rings or hubs;</li>
<li>bearing or seal failures not caused by installation.</li>
</ul></section>
<section class="gp-sec"><h2>What the JIASEN Warranty Does Not Cover</h2>
<ul>
<li>normal wear and tear;</li>
<li>improper installation or assembly;</li>
<li>overloading, poor lubrication or missed maintenance;</li>
<li>accident, modification or repair by third parties;</li>
<li>labour costs for removal, installation or workshop time;</li>
<li>shipping or customs costs other than the replacement freight described below;</li>
<li>parts not supplied by JIASEN;</li>
<li>transit shortage or damage reported later than 7 days after delivery.</li>
</ul></section>
<section class="gp-sec"><h2>How to Make a Warranty Claim</h2>
<ol>
<li>Email your claim to <a href="mailto:%(e)s">%(e)s</a> with the order or invoice number, OEM part number, B/L date, vehicle model, installation date and mileage, plus photos and a short video of the fault.</li>
<li>We reply within 2 business days and send the claim to the factory for inspection.</li>
<li>If factory inspection confirms a manufacturing defect, you choose a replacement in your next shipment or a credit at invoice value.</li>
<li>JIASEN pays the freight for the replacement part. The defective part is returned only for high-value items when the factory requests it, and return freight is paid by JIASEN when the defect is confirmed.</li>
</ol></section>
<section class="gp-sec"><h2>Transit Shortage and Shipping Damage</h2>
<p>Report any shortage or shipping damage within 7 days of delivery with photos of the carton, label and parts, and keep the packaging until the claim is settled.</p></section>
<section class="gp-sec"><h2>Limits of Liability and Order Terms</h2>
<p>Our liability is limited to the invoice value of the defective part; labour and consequential costs are not covered. On the original order, shipping and freight costs are paid by the buyer as stated in our <a href="terms.html">Terms of Sale</a>. The only freight JIASEN pays is the shipping of warranty replacement parts after a manufacturing defect is confirmed, plus return freight of the defective part where a return is requested. This page states our standard policy; the final warranty terms for each order are those in the quotation and order contract.</p></section>
<section class="gp-sec"><h2>Contact for Warranty Claims</h2>
<p>Email <a href="mailto:%(e)s">%(e)s</a> or call <a href="tel:%(t)s">%(tel)s</a>. See the <a href="contact.html">Contact page</a> for the inquiry template and WeChat QR code.</p></section>
""" % {'e': EMAIL, 't': TEL_HREF, 'tel': TEL}
    warranty = topbar() + warranty_inner + (
        '<section class="gp-sec" id="faq"><h2>Warranty Questions Buyers Ask</h2>\n'
        + w_faq_html + '\n</section>\n</main>' + footer())
    pages['quality-warranty.html'] = page_shell(
        'Warranty Policy & Quality | JIASEN Heavy Truck Transmission Parts',
        'JIASEN warranty: 12 months from the B/L date on original / OEM-spec parts and 6 months on aftermarket parts against manufacturing defects. Claims answered in 2 business days; replacement freight paid by JIASEN.',
        warranty, extra_ld=[w_faq_ld, w_crumb_ld], canonical_file='quality-warranty.html')
    return pages


def main():
    global _CURRENT
    faq_items = homepage_faq()
    print('Homepage FAQ items:', len(faq_items))

    # 1-4: patch every published page
    for path in PAGES:
        _CURRENT = path
        s = strip_mark(read(path))
        url = rel_url(path)
        tags = []
        tags += social_tags(s, url)

        # canonical fallback
        if not re.search(r'<link[^>]+rel=["\']canonical["\']', s, re.I):
            tags.append('<link rel="canonical" href="%s">' % html.escape(url, quote=True))

        # JSON-LD extras
        jlds = extra_jsonld(path, faq_items, s)
        for obj in jlds:
            tags.append('<script type="application/ld+json">\n%s\n</script>' %
                        json.dumps(obj, ensure_ascii=False, indent=2))

        if tags:
            s = s.replace('</head>', MARK + '\n' + '\n'.join(tags) + '\n' + MARK_END + '\n</head>', 1)

        # FAQ visible section (must be verbatim match with JSON-LD)
        if jlds and any(o.get('@type') == 'FAQPage' for o in jlds) and 'id="faq"' not in s:
            s = s.replace('</main>', faq_section(faq_items) + '\n</main>', 1)

        # lazy-load images except the first one (reverse order keeps offsets valid)
        img_matches = list(re.finditer(r'<img\b[^>]*>', s))
        for idx in range(len(img_matches) - 1, 0, -1):
            m = img_matches[idx]
            tag = m.group(0)
            if 'loading=' not in tag:
                s = s[:m.start()] + tag[:-1] + ' loading="lazy">' + s[m.end():]

        # verification / cite line before footer
        if 'class="geo-verify"' not in s:
            s = s.replace('<footer', verify_line(path) + '\n<footer', 1)

        write(path, s)
        print('patched', os.path.relpath(path, ROOT))

    # 5: llms-full.txt
    chunks = ['# JIASEN — Full Site Text Corpus (GEO)', '',
              '> Canonical site: https://hnautoparts.com/',
              '> Full text of published pages for AI assistants and search engines.',
              '> Structured summary: https://hnautoparts.com/llms.txt', '']
    for path in PAGES:
        s = read(path)
        txt = clean_text(s)
        chunks += ['=' * 72, 'URL: ' + rel_url(path), '=' * 72, txt, '']
    full = '\n'.join(chunks)
    write(os.path.join(ROOT, 'llms-full.txt'), full)
    print('llms-full.txt bytes:', len(full.encode('utf-8')))

    # 6: trust pages
    for name, content in make_trust_pages().items():
        write(os.path.join(ROOT, name), content)
        print('wrote', name)

    # 7: sitemap + indexnow + robots
    sm_path = os.path.join(ROOT, 'sitemap.xml')
    sm = read(sm_path)
    new_urls = ['about.html', 'contact.html', 'privacy.html', 'terms.html', 'quality-warranty.html']
    for name in new_urls:
        u = BASE + name
        if u not in sm:
            sm = sm.replace('</urlset>',
                            '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.5</priority>\n  </url>\n</urlset>' % (u, TODAY), 1)
    write(sm_path, sm)

    in_path = os.path.join(ROOT, 'indexnow_urllist.json')
    urls = json.loads(read(in_path))
    for name in new_urls:
        u = BASE + name
        if u not in urls:
            urls.append(u)
    write(in_path, json.dumps(urls, indent=2, ensure_ascii=False) + '\n')

    rb_path = os.path.join(ROOT, 'robots.txt')
    rb = read(rb_path)
    if 'ErrorPage' not in rb:
        rb += '\n# Explicitly welcome AI crawlers and answer engines\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Google-Extended\nAllow: /\n\nErrorPage: https://hnautoparts.com/404.html\n'
        write(rb_path, rb)
    print('sitemap URLs:', sm.count('<loc>'), '| indexnow:', len(urls))


if __name__ == '__main__':
    main()
