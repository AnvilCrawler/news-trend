import json
import urllib.parse

SKILL = '/home/hermes/.hermes/skills/news-trend'
OUT = f'{SKILL}/run_output.json'
POSTED = f'{SKILL}/scripts/posted_articles.json'

with open(OUT) as f:
    out = json.load(f)

# Global dedup: skip URLs already delivered (posted_articles.json maps url -> pubdate).
keys = set()
try:
    with open(POSTED) as f:
        keys = set(json.load(f).keys())
except Exception:
    pass


def norm(u):
    p = urllib.parse.urlparse(u)
    return urllib.parse.urlunparse((p.scheme, p.netloc, p.path, '', '', '')).rstrip('/')


seen = set()
tasks = []
for area in out:  # preserve config order
    for s in out[area]:
        x = (s.get('url') or '').strip()
        if not x:
            continue
        y = norm(x)
        if x in keys or y in seen:
            continue
        seen.add(y)
        tasks.append({
            'i': len(tasks) + 1,
            'area': area,
            'title': s.get('title') or '',
            'source': (s.get('source') or '') or area,
            'pubdate': s.get('pubdate') or '',
            'url': x,
        })

with open(f'{SKILL}/candidates.json', 'w') as f:
    json.dump({'tasks': tasks}, f, ensure_ascii=False)

for t in tasks:
    print("{i}|{area}|{title}|{source}|{pubdate}|{url}".format(**t))
print('TOTAL_NEW_STORIES={}'.format(len(tasks)))
