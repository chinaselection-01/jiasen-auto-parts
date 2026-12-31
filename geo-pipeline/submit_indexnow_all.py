#!/usr/bin/env python3
"""Push sitemap URLs of all owned sites to IndexNow (Bing / Yandex / Seznam / Naver)."""
import glob
import json
import os
import re
import urllib.request

WB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SITES = {
    'hnautoparts.com': '2026-12-01-11-24-08/heavy-truck-parts-site',
    'stwadd.com': '2026-07-24-11-47-23/stwadd-fullsite',
    'chinahotelsupplier.com': '2026-12-24-13-43-47/eclean-site',
    'ssmug.com': '2026-10-17-20-16-17/ssmug-site',
    'china-time-honored-brand.com': '2026-08-15-05-55-39/china-time-honored-brand/dist',
    'sourcing.stwadd.com': '2026-10-18-04-45-29/sourcing-stwadd',
    'india-selection.com': '2026-09-29-15-48-04/india-selection-dist',
    'ezogear.com': '2026-10-18-04-45-29/ezogear',
}
ENDPOINT = 'https://api.indexnow.org/indexnow'


def main():
    for dom, rel in SITES.items():
        d = os.path.join(WB, rel)
        keys = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(d, '[0-9a-f]*.txt'))
                if re.fullmatch(r'[0-9a-f]{32}\.txt', os.path.basename(p))]
        if not keys:
            print(dom, 'NO KEY'); continue
        key = keys[0]
        urls = set()
        for f in glob.glob(os.path.join(d, 'sitemap*.xml')):
            urls.update(re.findall(r'<loc>(.*?)</loc>',
                                   open(f, encoding='utf-8', errors='ignore').read()))
        urls = sorted(u for u in urls if '/404' not in u and u.startswith('https://'))
        payload = json.dumps({
            'host': dom, 'key': key,
            'keyLocation': 'https://%s/%s.txt' % (dom, key),
            'urlList': urls[:10000],
        }).encode('utf-8')
        req = urllib.request.Request(ENDPOINT, data=payload,
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print('%-32s %d URLs -> HTTP %d' % (dom, min(len(urls), 10000), r.status))
        except Exception as e:
            print('%-32s %d URLs -> ERROR %s' % (dom, len(urls), e))


if __name__ == '__main__':
    main()
