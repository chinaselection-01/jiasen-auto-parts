#!/usr/bin/env python3
"""One-shot, idempotent switch from github.io project path to a custom apex domain.

Run only AFTER the domain is registered, DNS points to GitHub Pages,
and the custom-domain mailbox is live:
    python3 geo-pipeline/switch_domain.py
"""
import os
import re
import json
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_BASE = 'https://chinaselection-01.github.io/jiasen-auto-parts/'
OLD_EMAIL = 'kckczh@gmail.com'
# Default target; override from CLI: python3 geo-pipeline/switch_domain.py <domain>
DOMAIN = sys.argv[1].strip().lower() if len(sys.argv) > 1 else 'hnautoparts.com'
NEW_BASE = 'https://' + DOMAIN + '/'
NEW_EMAIL = 'sales@' + DOMAIN

# 1) Parameter sources: generator scripts
for fn in ['patch_home.py', 'render_buyer_page.py', 'render_catalog.py']:
    p = os.path.join(ROOT, 'geo-pipeline', fn)
    s = open(p, encoding='utf-8').read()
    s = s.replace(OLD_BASE, NEW_BASE).replace(OLD_EMAIL, NEW_EMAIL)
    s = s.replace("CONTACT_EMAIL = None", "CONTACT_EMAIL = '%s'" % NEW_EMAIL)
    s = s.replace('# Temporary contact email provided by the company (personal Gmail of kun cheng zhou).',
                  '# Official company contact email.')
    open(p, 'w', encoding='utf-8').write(s)

# 2) Static files that carry absolute URLs / email outside generated HTML
for fn in ['index.html', 'app.js', 'llms.txt', 'robots.txt', 'indexnow_urllist.json', 'sitemap.xml']:
    p = os.path.join(ROOT, fn)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    s = s.replace(OLD_BASE, NEW_BASE).replace(OLD_EMAIL, NEW_EMAIL)
    s = s.replace(' (temporary contact address, personal Gmail of kun cheng zhou)', '')
    s = s.replace(' (temporary contact address)', '')
    s = s.replace('# Temporary contact email provided by the company (personal Gmail of kun cheng zhou).',
                  '# Official company contact email.')
    s = s.replace("'email': '%s'" % OLD_EMAIL, "'email': '%s'" % NEW_EMAIL)
    open(p, 'w', encoding='utf-8').write(s)

# 3) CNAME file for GitHub Pages apex domain
open(os.path.join(ROOT, 'CNAME'), 'w', encoding='utf-8').write(DOMAIN + '\n')

# 4) Re-render all generated pages
for cmd in [
    ['python3', 'geo-pipeline/render_catalog.py'],
    ['python3', 'geo-pipeline/render_buyer_page.py'],
    ['python3', 'geo-pipeline/patch_home.py'],
]:
    subprocess.run(cmd, cwd=ROOT, check=True)

# 5) Validate: no old strings, no broken local hrefs, all JSON-LD parse
issues = []
for dp, dn, fn in os.walk(ROOT):
    if any(x in dp for x in ['.git', '.playwright-cli', '__pycache__']):
        continue
    for f in fn:
        if f == 'switch_domain.py':
            continue  # holds OLD_BASE / OLD_EMAIL constants by design
        if f.endswith(('.html', '.txt', '.xml', '.json', '.js', '.py', '.css')) or f == 'CNAME':
            p = os.path.join(dp, f)
            s = open(p, encoding='utf-8').read()
            if OLD_BASE in s or OLD_EMAIL in s:
                issues.append('OLD VALUE in %s' % p)
            if f.endswith('.html'):
                for href in re.findall(r'href="([^"]+)"', s):
                    if href.startswith(('http', 'mailto:', 'tel:', 'data:', '#')):
                        continue
                    t = href.split('#')[0]
                    if t and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), t))):
                        issues.append('BROKEN %s -> %s' % (p, href))
                for b in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', s):
                    try:
                        json.loads(b)
                    except Exception as e:
                        issues.append('JSON-LD %s: %s' % (p, e))
print('CNAME:', open(os.path.join(ROOT, 'CNAME')).read().strip())
print('NEW_BASE:', NEW_BASE, '| NEW_EMAIL:', NEW_EMAIL)
print('issues:', len(issues))
for i in issues:
    print('  ', i)
if issues:
    raise SystemExit(1)
print('OK - ready to commit & push')
