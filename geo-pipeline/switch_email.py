#!/usr/bin/env python3
"""One-shot, idempotent switch of the contact email across site + content pipeline.

Run ONLY AFTER the new company mailbox is live and confirmed able to receive mail:
    python3 geo-pipeline/switch_email.py sales@hnautoparts.com
Dry run (no writes):
    python3 geo-pipeline/switch_email.py sales@hnautoparts.com --dry-run
"""
import os
import re
import sys
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.dirname(ROOT)
OLD_EMAIL = 'kckczh@gmail.com'
NEW_EMAIL = sys.argv[1].strip().lower() if len(sys.argv) > 1 else 'sales@hnautoparts.com'
DRY = '--dry-run' in sys.argv

if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', NEW_EMAIL):
    raise SystemExit('Invalid email: %s' % NEW_EMAIL)
if NEW_EMAIL == OLD_EMAIL:
    raise SystemExit('New email equals old email; nothing to do.')

# File sets: generated sources, static files, rendered output, and the content pipeline.
SITE_DIRS = [ROOT, os.path.join(ROOT, 'guides'), os.path.join(ROOT, 'geo-pipeline', 'pages')]
PIPELINE_DIR = os.path.join(WORKSPACE, 'seo-keywords')
EXTS = ('.html', '.txt', '.xml', '.json', '.js', '.py', '.csv')
SKIP_NAMES = {'switch_email.py', 'switch_domain.py'}

targets = []
for base in SITE_DIRS + [PIPELINE_DIR]:
    for dp, dn, fn in os.walk(base):
        dn[:] = [d for d in dn if d not in ('.git', '__pycache__', '.playwright-cli', 'node_modules')]
        for f in fn:
            if f in SKIP_NAMES or not f.endswith(EXTS):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            if OLD_EMAIL in s or 'Temporary contact email' in s or 'personal Gmail of kun cheng zhou' in s \
                    or '(temporary contact address' in s:
                targets.append(p)

print('Targets containing old email / temp note: %d' % len(targets))
for p in targets:
    print('  ', os.path.relpath(p, WORKSPACE))

if DRY:
    print('\n[DRY RUN] no files written.')
    raise SystemExit(0)

for p in targets:
    s = open(p, encoding='utf-8').read()
    s = s.replace(OLD_EMAIL, NEW_EMAIL)
    s = s.replace('# Temporary contact email provided by the company (personal Gmail of kun cheng zhou).',
                  '# Official company contact email.')
    s = s.replace(' (temporary contact address, personal Gmail of kun cheng zhou)', '')
    s = s.replace(' (temporary contact address)', '')
    open(p, 'w', encoding='utf-8').write(s)

# Re-render all generated pages so source constants and rendered HTML stay in sync.
for cmd in [
    ['python3', 'geo-pipeline/patch_home.py'],
    ['python3', 'geo-pipeline/render_catalog.py'],
]:
    subprocess.run(cmd, cwd=ROOT, check=True)

# Re-render every published page JSON + hub.
sys.path.insert(0, os.path.join(ROOT, 'geo-pipeline'))
import render_buyer_page as r  # noqa: E402
import glob  # noqa: E402
import json  # noqa: E402

files = sorted(glob.glob(os.path.join(ROOT, 'geo-pipeline', 'pages', '*.json')))
slugs = set(os.path.basename(f)[:-5] + '.html' for f in files)
for f in files:
    d = json.load(open(f, encoding='utf-8'))
    r.validate(d, slugs)
    open(os.path.join(ROOT, 'guides', d['slug']), 'w', encoding='utf-8').write(r.render(d))
r.rebuild_hub()
print('\nRe-rendered %d pages + hub + catalog + home.' % len(files))

# Validate zero old email across both trees, JSON-LD validity, no broken local hrefs.
issues = []
for base in SITE_DIRS + [PIPELINE_DIR]:
    for dp, dn, fn in os.walk(base):
        dn[:] = [d for d in dn if d not in ('.git', '__pycache__', '.playwright-cli', 'node_modules')]
        for f in fn:
            if f in SKIP_NAMES or not f.endswith(EXTS):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            if OLD_EMAIL in s:
                issues.append('OLD EMAIL in %s' % os.path.relpath(p, WORKSPACE))
            if f.endswith('.html'):
                base_dir = os.path.dirname(p)
                for href in re.findall(r'href="([^"]+)"', s):
                    if href.startswith(('http', 'mailto:', 'tel:', 'data:', '#')):
                        continue
                    t = href.split('#')[0]
                    if t and not os.path.exists(os.path.normpath(os.path.join(base_dir, t))):
                        issues.append('BROKEN %s -> %s' % (os.path.relpath(p, WORKSPACE), href))
                for b in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', s):
                    try:
                        json.loads(b)
                    except Exception as e:
                        issues.append('JSON-LD %s: %s' % (os.path.relpath(p, WORKSPACE), e))

print('NEW EMAIL:', NEW_EMAIL)
print('issues:', len(issues))
for i in issues:
    print('  ', i)
if issues:
    raise SystemExit(1)
print('OK - ready to commit & push, then re-push IndexNow.')
