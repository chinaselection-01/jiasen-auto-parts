#!/usr/bin/env python3
"""Inject GEO/SEO structure into home index.html (idempotent).

- Head meta + 4 JSON-LD blocks (Organization, WebSite, FAQPage, BreadcrumbList)
- Quick answer at top of Hero + conversion buttons right after
- Internal links to catalog.html, guides/index.html, KW-001 landing page
- 5 FAQs whose visible text is generated from the SAME data as FAQPage JSON-LD
"""
import json, os, html, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://hnautoparts.com/'
TEL_DISPLAY = '+86 152 9042 7751'
TEL_HREF = 'tel:+8615290427751'
CONTACT_EMAIL = 'alex.zhou@hnautoparts.com'
QUICK = ('Zhengzhou Jiasen Auto Parts Co., Ltd. (brand JIASEN) is an authorized distributor of '
         'Fast Gear (Shaanxi Fast Gear), SINOTRUK (China National Heavy Duty Truck Group) and Weichai '
         'Power, and a China-based export supplier of OEM-numbered heavy truck transmission replacement '
         'parts, sourcing through a partner factory in Shiyan, Hubei. The catalog lists 53 parts across '
         '9 categories and 7 brands including ZF, Eaton, Volvo and WABCO. MOQ is 1 piece per part number '
         '— single-unit, sample and trial orders ship worldwide by express. Shipping and freight costs '
         'are borne by the buyer and quoted separately. Send your OEM part number, quantity and '
         'destination port for a quotation.')

FAQS = [
    ('What is your minimum order quantity (MOQ)? Can I order just one piece?',
     'Yes. MOQ is 1 piece per part number. You can order a single part for a sample, a trial order or an urgent repair, and we ship it worldwide by international express. There is no minimum container or bulk quantity — larger wholesale and workshop orders can combine multiple part numbers into one consolidated shipment by sea, air or express. Prices are quoted on inquiry based on the exact OEM part number, quantity and destination port; shipping and freight are paid by the buyer and quoted separately.'),
    ('Who pays the shipping or freight cost?',
     'The buyer pays all shipping and freight costs. We quote parts EXW / freight collect, and freight by sea, air or international express is quoted separately according to the destination port and shipment size — it is not included in the part price, and we do not offer free shipping or free express delivery. This applies to single-piece sample and trial orders as well as consolidated wholesale orders.'),
    ('Are you an authorized distributor for Chinese heavy truck brands?',
     'Yes. Zhengzhou Jiasen Auto Parts Co., Ltd. is an authorized distributor of Fast Gear (Shaanxi Fast Gear), SINOTRUK (China National Heavy Duty Truck Group) and Weichai Power. We can provide authorization documentation on request during buyer due diligence. For ZF, Eaton, Volvo and WABCO gearbox numbers we are an independent export supplier of OEM-spec and aftermarket replacement parts, and we do not claim authorization from those manufacturers.'),
    ('What heavy truck transmission parts does JIASEN supply?',
     'JIASEN lists 53 OEM-numbered replacement parts across 9 categories: gears and shafts, synchronizers, bearings, valves and control, sensors and electrical, seals and gaskets, housings and covers, oil pump and PTO, and repair kits. Brands covered include ZF, Eaton, Volvo, WABCO, Dongfeng, Voith and Winner.'),
    ('Is Zhengzhou Jiasen Auto Parts the original manufacturer?',
     'No. Zhengzhou Jiasen Auto Parts Co., Ltd. is an independent export supplier based in Zhengzhou, Henan, China. Parts are sourced through a partner factory in Shiyan, Hubei. We do not describe ourselves as the original equipment manufacturer.'),
    ('Do you show prices on the website?',
     'No. We do not publish prices online because the exact cost depends on the OEM part number, order quantity and destination port. Send those details through the inquiry form or by email and we reply with a formal quotation within 12 hours.'),
    ('How do I get an accurate quotation?',
     'Send the OEM part number printed on the part or gearbox housing, the quantity you need, and your destination port. If the number is not legible, send clear photos of the part and the gearbox model. We verify the part number before quoting and reply within 12 hours.'),
    ('Can I combine different brands and part categories in one order?',
     'Yes. Orders can combine items across all 9 categories and 7 brands, and we consolidate them into a single shipment by sea, air or express. Payment terms are T/T or L/C, with commercial invoice, packing list and transport document provided.'),
    ('Can you supply genuine / OEM-spec parts and aftermarket parts, and mix them in one order?',
     'Yes. For each part number we source to the grade you specify — original / OEM-spec grade or aftermarket replacement grade — and confirm the exact source before quoting. We do not supply counterfeit or trademark-infringing parts, and we never relabel aftermarket parts as genuine. Different grades, brands and categories can be combined and consolidated into one export shipment.'),
    ('What warranty does JIASEN offer on heavy truck transmission parts?',
     'JIASEN offers a 12-month warranty from the B/L date on original / OEM-spec grade parts and a 6-month warranty on aftermarket replacement grade parts. It covers manufacturing defects in material and workmanship confirmed by factory inspection, such as cracks, out-of-tolerance dimensions, incorrect hardness, defective synchronizer rings, and bearing or seal failures not caused by installation. Normal wear, improper installation, overloading, poor lubrication or maintenance, accident, modification, labour costs and parts not supplied by JIASEN are not covered. Liability is limited to the invoice value of the defective part, and final terms are stated in each quotation and order contract.'),
    ('How do I make a warranty claim, and who pays the replacement freight?',
     'Email your order or invoice number, OEM part number, B/L date, vehicle model, installation date and mileage, plus photos and a short video of the fault to alex.zhou@hnautoparts.com. We reply within 2 business days. If factory inspection confirms a manufacturing defect, you choose a replacement in your next shipment or a credit at invoice value, and JIASEN pays the freight for the replacement part. The defective part is returned only for high-value items when the factory requests it, and return freight is paid by JIASEN when the defect is confirmed. Transit shortages or shipping damage must be reported within 7 days of delivery with photos of the carton, label and parts.')
]

ORG = {
    '@type': 'Organization', '@id': BASE + '#organization',
    'name': 'Zhengzhou Jiasen Auto Parts Co., Ltd.', 'alternateName': 'JIASEN', 'url': BASE,
    'description': 'Authorized distributor of Fast Gear, SINOTRUK and Weichai Power; export supplier of heavy truck transmission replacement parts, sourcing from a partner factory in Shiyan, Hubei, China.',
    'email': 'alex.zhou@hnautoparts.com',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Zhengzhou',
                'addressRegion': 'Henan', 'addressCountry': 'CN'}
}
WEBSITE = {
    '@type': 'WebSite', '@id': BASE + '#website', 'name': 'JIASEN — Heavy Truck Transmission Parts',
    'url': BASE, 'publisher': {'@id': BASE + '#organization'}, 'inLanguage': 'en',
    'potentialAction': {'@type': 'SearchAction',
                        'target': BASE + '?q={search_term_string}',
                        'query-input': 'required name=search_term_string'}
}
FAQ_LD = {'@type': 'FAQPage', '@id': BASE + '#faq',
          'mainEntity': [{'@type': 'Question', 'name': q,
                          'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]}
CRUMB = {'@type': 'BreadcrumbList', '@id': BASE + '#breadcrumb',
         'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE}]}
LD = '\n'.join('<script type="application/ld+json">\n%s\n</script>' %
               json.dumps(b, ensure_ascii=False, indent=2)
               for b in [ORG, WEBSITE, FAQ_LD, CRUMB])

p = os.path.join(ROOT, 'index.html')
s = open(p, encoding='utf-8').read()

# Strip any previous injected blocks for idempotency
s = re.sub(r'<!-- GEO:START -->[\s\S]*?<!-- GEO:END -->\n?', '', s)
s = re.sub(r'<!-- GEO-FAQ:START -->[\s\S]*?<!-- GEO-FAQ:END -->\n?', '', s)
s = re.sub(r'<!-- GEO-NAV:START -->[\s\S]*?<!-- GEO-NAV:END -->', '', s)
s = re.sub(r'<!-- GEO-FOOT:START -->[\s\S]*?<!-- GEO-FOOT:END -->', '', s)
# Remove previously injected links/buttons so re-running stays idempotent
s = s.replace('      <a href="catalog.html">Full Catalog</a>\n      <a href="guides/index.html">Buyer\'s Guides</a>\n', '')
s = s.replace('<a href="catalog.html">Static Catalog</a><a href="guides/index.html">Buyer\'s Guides</a>', '')
s = s.replace('<a href="' + TEL_HREF + '" class="btn btn-wa btn-lg">Call ' + TEL_DISPLAY + '</a>\n', '')
s = s.replace('<a href="tel:+8615290427751" class="btn btn-wa btn-lg" target="_blank" rel="noopener">Call ' + TEL_DISPLAY + '</a>\n', '')
s = s.replace('<a href="https://wa.me/8615290427751?text=Hi, I need heavy truck transmission parts. Please send your catalog and quotation." class="btn btn-wa btn-lg" target="_blank" rel="noopener">WhatsApp ' + TEL_DISPLAY + '</a>\n', '')

# 1) Head meta + 4 JSON-LD
head_add = '''<!-- GEO:START -->
<meta name="keywords" content="heavy truck transmission parts supplier, ZF gearbox spare parts, Eaton transmission parts, OEM number parts, synchronizer, valve block, China exporter">
<meta name="robots" content="index, follow">
<meta property="og:url" content="''' + BASE + '''">
<meta property="og:locale" content="en_US">
<link rel="stylesheet" href="guides/guides.css">
''' + LD + '''
<!-- GEO:END -->
'''
s = s.replace('<link rel="stylesheet" href="styles.css">\n',
              '<link rel="stylesheet" href="styles.css">\n' + head_add, 1)

# 2) Quick answer + conversion right after hero badge
quick_block = '''      <!-- GEO-NAV:START -->
      <div class="hero-quick"><strong>Quick answer:</strong> ''' + html.escape(QUICK) + '''</div>
      <!-- GEO-NAV:END -->
'''
s = s.replace('<div class="hero-badge">',
              quick_block + '      <div class="hero-badge">', 1)
s = s.replace('<a href="#contact" class="btn btn-ghost btn-lg">Request a Quote</a>',
              '<a href="#contact" class="btn btn-ghost btn-lg">Request a Quote</a>\n        <a href="' + TEL_HREF +
              '" class="btn btn-wa btn-lg">Call ' + TEL_DISPLAY + '</a>', 1)
# nav links
s = s.replace('<a href="#products">Products</a>\n      <a href="#categories">Categories</a>',
              '<a href="#products">Products</a>\n      <a href="catalog.html">Full Catalog</a>\n      <a href="guides/index.html">Buyer\'s Guides</a>\n      <a href="#categories">Categories</a>', 1)
# footer links
s = s.replace('<a href="#products">All Products</a><a href="#categories">Categories</a>',
              '<a href="#products">All Products</a><a href="catalog.html">Static Catalog</a><a href="guides/index.html">Buyer\'s Guides</a><a href="#categories">Categories</a>', 1)

# 3) FAQ + related guides section before contact
faq_html = '\n'.join('<details class="gp-faq"><summary>%s</summary><p>%s</p></details>' %
                     (html.escape(q), html.escape(a)) for q, a in FAQS)
faq_block = '''<!-- GEO-FAQ:START -->
<!-- ============ FAQ & BUYER GUIDES ============ -->
<section class="faq-section" id="faq">
  <div class="container">
    <div class="section-head center"><div><h2>Frequently Asked Questions</h2><p>Straight answers before you send an inquiry</p></div></div>
    <div class="faq-box">
''' + faq_html + '''
    </div>
  </div>
</section>

<section class="guides-section">
  <div class="container">
    <div class="section-head center"><div><h2>Buyer's Guides &amp; Full Catalog</h2><p>OEM part numbers, quotation checklists and export basics</p></div></div>
    <div class="gp-related-grid" style="max-width:960px;margin:0 auto">
      <a class="guide-card" href="guides/zf-transmission-parts-supplier.html"><div class="gc-cat">ZF PARTS · P0 GUIDE</div><h3>ZF Transmission Parts Supplier in China</h3><p>41 ZF-numbered parts, how to verify an OEM part number, and what a complete quotation should include.</p><span class="gc-cta">Read guide →</span></a>
      <a class="guide-card" href="catalog.html"><div class="gc-cat">STATIC OEM CATALOG</div><h3>All 53 OEM-Numbered Parts</h3><p>Complete part-number table across 9 categories and 7 brands, with one-click email inquiry per part.</p><span class="gc-cta">View catalog →</span></a>
      <a class="guide-card" href="guides/index.html"><div class="gc-cat">BUYER'S GUIDES HUB</div><h3>All Sourcing Guides</h3><p>Practical B2B guides for verifying part numbers, comparing quotes and shipping transmission parts.</p><span class="gc-cta">Browse guides →</span></a>
    </div>
  </div>
</section>
<!-- GEO-FAQ:END -->

'''
s = s.replace('<!-- ============ CONTACT / INQUIRY ============ -->',
              faq_block + '<!-- ============ CONTACT / INQUIRY ============ -->', 1)

# Normalize whitespace left by repeated injections (makes this script idempotent)
s = re.sub(r'(?m)^[ \t]+$', '', s)
s = re.sub(r'\n{4,}', '\n\n\n', s)
s = re.sub(r'[ \t]+</div>', '</div>', s)

open(p, 'w', encoding='utf-8').write(s)
print('patched index.html:', len(s), 'bytes,', len(FAQS), 'FAQs')
