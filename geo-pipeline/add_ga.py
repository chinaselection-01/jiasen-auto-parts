#!/usr/bin/env python3
"""Inject GA4 gtag snippet into static HTML sites (idempotent).

Usage:
  python3 add_ga.py --dir <site-dir> --id G-XXXXXXXXXX [--dry]
"""
import argparse
import glob
import os
import re

MARK = '<!-- GA4-STATIC -->'
END = '<!-- /GA4-STATIC -->'


def snippet(gid):
    return (
        MARK + '\n'
        '<script async src="https://www.googletagmanager.com/gtag/js?id=' + gid + '"></script>\n'
        '<script>\n'
        '  window.dataLayer = window.dataLayer || [];\n'
        '  function gtag(){dataLayer.push(arguments);}\n'
        "  gtag('js', new Date());\n"
        "  gtag('config', '" + gid + "');\n"
        '</script>\n'
        + END
    )


def skip(path):
    p = path.replace(os.sep, '/')
    return any(x in p for x in ('/zohoverify/', '/verifyforzoho', '/.git/', '/node_modules/'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--id', required=True)
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    gid = args.id.strip()
    if not re.fullmatch(r'G-[A-Z0-9]{6,}', gid):
        raise SystemExit('Invalid GA4 Measurement ID: ' + gid)

    htmls = sorted(glob.glob(os.path.join(args.dir, '**', '*.html'), recursive=True))
    changed = skipped = already = 0
    for p in htmls:
        if skip(p):
            skipped += 1
            continue
        s = open(p, encoding='utf-8', errors='ignore').read()
        if 'googletagmanager.com/gtag/js' in s or 'gtag(' in s:
            already += 1
            continue
        if MARK in s:
            s = re.sub(re.escape(MARK) + r'.*?' + re.escape(END), '', s, flags=re.S)
        head_end = re.search(r'</head\s*>', s, re.I)
        if not head_end:
            skipped += 1
            continue
        new = s[:head_end.start()] + snippet(gid) + '\n' + s[head_end.start():]
        if not args.dry:
            open(p, 'w', encoding='utf-8').write(new)
        changed += 1
    print('dir=%s | html=%d | inserted=%d | already=%d | skipped=%d%s'
          % (args.dir, len(htmls), changed, already, skipped, ' (dry)' if args.dry else ''))


if __name__ == '__main__':
    main()
