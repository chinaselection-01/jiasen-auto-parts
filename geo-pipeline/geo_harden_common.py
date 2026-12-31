#!/usr/bin/env python3
"""Reusable, fact-safe GEO meta hardener for static HTML sites.

Usage:
  python3 geo_harden_common.py --dir <published-dir> --base https://example.com/ [--llms-full] [--max-full 2000000]

What it adds (idempotent, head-only, never invents facts):
  - canonical (only when missing, derived from file path)
  - og:title / og:description / og:type / og:url / og:locale / og:site_name (only missing ones)
  - twitter:card / twitter:title / twitter:description / twitter:image (if og:image exists)
  - optional llms-full.txt (full-text corpus; capped by --max-full so huge sites stay sane)
"""
import argparse
import glob
import html
import os
import re
from html.parser import HTMLParser

MARK = '<!-- GEO-HARDEN:START -->'
MARK_END = '<!-- GEO-HARDEN:END -->'


def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()


def write(p, s):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def strip_mark(s):
    return re.sub(re.escape(MARK) + r'.*?' + re.escape(MARK_END), '', s, flags=re.S)


def get_title(s):
    m = re.search(r'<title[^>]*>(.*?)</title>', s, re.S | re.I)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''


def get_meta(s, attr, key):
    m = re.search(r'<meta[^>]+' + attr + r'=["\']' + re.escape(key) + r'["\'][^>]*>', s, re.I)
    if not m:
        return ''
    tag = m.group(0)
    c = re.search(r'content=["\']([^"\']*)["\']', tag, re.I)
    return html.unescape(c.group(1)).strip() if c else ''


def url_for(path, root, base):
    rel = os.path.relpath(path, root).replace(os.sep, '/')
    if rel == 'index.html':
        return base
    if rel.endswith('/index.html'):
        return base + rel[:-len('index.html')]
    return base + rel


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
    txt = html.unescape(''.join(ex.buf))
    lines = [re.sub(r'[ \t]+', ' ', ln).strip() for ln in txt.splitlines()]
    out, seen = [], set()
    for ln in lines:
        if len(ln) < 3 or (ln in seen and len(ln) < 120):
            continue
        seen.add(ln)
        out.append(ln)
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--base', required=True)
    ap.add_argument('--llms-full', action='store_true')
    ap.add_argument('--max-full', type=int, default=2000000)
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    base = args.base if args.base.endswith('/') else args.base + '/'
    site_name = get_title(read(os.path.join(root, 'index.html'))) if os.path.exists(os.path.join(root, 'index.html')) else ''
    site_name = site_name.split('|')[0].split('—')[0].split('-')[0].strip() or 'Site'

    htmls = sorted((p for p in glob.glob(os.path.join(root, '**', '*.html'), recursive=True)
                    if '/404/' not in p and not p.endswith('/404.html')),
                   key=lambda p: (os.path.dirname(p) != root, p))
    stat = dict(n=0, canon=0, og=0, tw=0, skipped=0)
    corpus = ['# %s — Full Site Text Corpus (GEO)' % site_name, '',
              '> Canonical site: %s' % base,
              '> Structured summary: %sllms.txt' % base, '']
    corpus_bytes = len('\n'.join(corpus).encode('utf-8'))
    corpus_pages = 0

    for p in htmls:
        raw = read(p)
        if len(raw) < 500 or '<html' not in raw.lower():
            stat['skipped'] += 1
            continue
        s = strip_mark(raw)
        url = url_for(p, root, base)
        title = get_title(s)
        desc = get_meta(s, 'name', 'description') or get_meta(s, 'property', 'og:description')
        if not title:
            stat['skipped'] += 1
            continue
        tags = []
        if not re.search(r'<link[^>]+rel=["\']canonical["\']', s, re.I):
            tags.append('<link rel="canonical" href="%s">' % html.escape(url, quote=True))
            stat['canon'] += 1
        lm = re.search(r'<html[^>]+lang=["\']([^"\']+)["\']', s, re.I)
        lang = lm.group(1).lower() if lm else 'en'
        locales = {'zh-cn': 'zh_CN', 'zh-tw': 'zh_TW', 'en': 'en_US', 'ar': 'ar_AE',
                   'es': 'es_ES', 'fr': 'fr_FR', 'de': 'de_DE', 'pt': 'pt_BR',
                   'ru': 'ru_RU', 'ja': 'ja_JP', 'ko': 'ko_KR', 'pl': 'pl_PL',
                   'it': 'it_IT', 'tr': 'tr_TR', 'nl': 'nl_NL', 'vi': 'vi_VN',
                   'id': 'id_ID', 'hi': 'hi_IN'}
        locale = locales.get(lang, lang.replace('-', '_'))
        og_pairs = [('og:title', html.escape(title, quote=True)),
                    ('og:description', html.escape(desc or title, quote=True)),
                    ('og:type', 'website'), ('og:url', html.escape(url, quote=True)),
                    ('og:locale', locale), ('og:site_name', html.escape(site_name, quote=True))]
        for prop, val in og_pairs:
            if not re.search(r'<meta[^>]+property=["\']' + re.escape(prop) + r'["\']', s, re.I):
                tags.append('<meta property="%s" content="%s">' % (prop, val))
                stat['og'] += 1
        tw_pairs = [('twitter:card', 'summary'), ('twitter:title', html.escape(title, quote=True)),
                    ('twitter:description', html.escape(desc or title, quote=True))]
        og_img = get_meta(s, 'property', 'og:image')
        if og_img:
            tw_pairs.append(('twitter:image', html.escape(og_img, quote=True)))
        for name, val in tw_pairs:
            if not re.search(r'<meta[^>]+name=["\']' + re.escape(name) + r'["\']', s, re.I):
                tags.append('<meta name="%s" content="%s">' % (name, val))
                stat['tw'] += 1

        if tags:
            block = MARK + '\n' + '\n'.join(tags) + '\n' + MARK_END
            if re.search(r'</head\s*>', s, re.I):
                s = re.sub(r'</head\s*>', block + '\n</head>', s, count=1, flags=re.I)
            else:
                s = s.replace('<body', block + '\n<body', 1)
            write(p, s)
        stat['n'] += 1

        if args.llms_full and corpus_bytes < args.max_full:
            txt = clean_text(raw)
            chunk = '=' * 72 + '\nURL: ' + url + '\n' + '=' * 72 + '\n' + txt + '\n'
            cb = len(chunk.encode('utf-8'))
            if corpus_bytes + cb <= args.max_full:
                corpus.append(chunk)
                corpus_bytes += cb
                corpus_pages += 1

    if args.llms_full:
        corpus.append('\n<!-- Corpus capped at %d pages / %d bytes; see sitemap.xml for full URL list. -->\n'
                      % (corpus_pages, corpus_bytes))
        out = os.path.join(root, 'llms-full.txt')
        write(out, '\n'.join(corpus))
        print('llms-full.txt: %d pages, %d bytes' % (corpus_pages, os.path.getsize(out)))

    print('扫描 %d 页 (跳过 %d) | 新增 canonical %d, OG %d, Twitter %d'
          % (stat['n'], stat['skipped'], stat['canon'], stat['og'], stat['tw']))


if __name__ == '__main__':
    main()
