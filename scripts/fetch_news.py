import json
import os
import re

from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

# Load config.json relative to this script
CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config.json')
CACHE_PATH = os.path.join(os.path.dirname(__file__), 'feeds_cache.json')

try:
    with open(CONFIG_PATH) as f:
        cfg = json.load(f)
except Exception:
    cfg = None

# Default feeds if config missing
DEFAULT_FEEDS = {
    "Technology & AI": [
        "https://www.wired.com/feed/tag/ai/latest/rss",
        "https://www.nytimes.com/services/xml/rss/nyt/Technology.xml",
        "https://feeds.bbci.co.uk/news/technology/rss.xml",
        "https://techcrunch.com/feed/",
        "https://www.theverge.com/rss/index.xml"
    ],
    "Politics": [
        "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml",
        "https://feeds.politico.com/politico/print/rss.xml",
        "https://feeds.bbci.co.uk/news/politics/rss.xml"
    ],
    "Economics": [
        "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml",
        "https://feeds.bbci.co.uk/news/business/rss.xml",
        "https://www.cnbc.com/id/10072736/device/rss/rss.html"
    ],
    "World News": [
        "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
        "https://feeds.bbci.co.uk/news/world/rss.xml",
        "https://www.aljazeera.com/xml/rss/all.xml"
    ],
    "General": [
        "https://rss.cnn.com/rss/cnn_topstories.rss",
        "https://feeds.nbcnews.com/nbcnews/main?format=xml",
        "https://www.reuters.com/tools/rss",
        "https://www.newsweek.com/rss",
        "https://news.google.com/rss"
    ]
}


def load_feeds():
    if cfg and isinstance(cfg, dict) and 'areas' in cfg:
        areas = cfg['areas']
        feeds = {}
        for a in areas:
            name = a.get('name')
            feeds_list = a.get('feeds', [])
            if name:
                feeds[name] = feeds_list
        return feeds
    return DEFAULT_FEEDS


# ---------- per-RSS-feed cache (conditional GET) ----------
_cache = {}

def _load_cache():
    global _cache
    try:
        with open(CACHE_PATH) as f:
            _cache = json.load(f)
    except Exception:
        _cache = {}
    return _cache

_load_cache()


def fetch_feed_items(url, area=None):
    """Fetch one RSS feed.

    Honors a cached ETag / Last-Modified so unchanged feeds are skipped
    entirely (server returns 304). Returns the item list, or None when there is
    nothing new to report this run.
    """
    cache = _cache
    entry = cache.get(url) or {}
    headers = {}
    etag = entry.get('etag')
    lm = entry.get('last_modified')
    if etag:
        headers['If-None-Match'] = etag
    if lm:
        headers['If-Modified-Since'] = lm

    try:
        r = requests.get(url, timeout=10, headers=headers)
        if r.status_code == 304:
            return None   # unchanged since last run — skip parsing entirely
        r.raise_for_status()
        updated = {}
        etag_r = r.headers.get('ETag')
        lm_r = r.headers.get('Last-Modified')
        if etag_r:
            updated['etag'] = etag_r
        if lm_r:
            updated['last_modified'] = lm_r
        cache[url] = updated   # distinct keys; GIL makes concurrent updates safe here
    except Exception:
        return None

    try:
        root = ET.fromstring(r.content)
    except Exception:
        return []

    channel = root.find('channel')
    if channel is not None and channel.find('title') is not None:
        source = channel.find('title').text
    else:
        source = area or url   # original fell back to the area label

    items = []
    for itm in root.findall('.//item'):
        title_el = itm.find('title')
        link_el = itm.find('link')
        date_el = itm.find('pubDate')
        if title_el is None or link_el is None:
            continue
        pubdate = None
        if date_el is not None and date_el.text:
            try:
                pubdate = parsedate_to_datetime(date_el.text)
            except Exception:
                pass
        # Prefer an RSS enclosure as the preview thumbnail.
        thumb = None
        for enc in itm.findall('enclosure'):
            if (enc.get('type') or '').lower().startswith('image/'):
                thumb = enc.get('url')
                break

        items.append({
            'title': title_el.text or '',
            'url': link_el.text or '',
            'source': source,
            'pubdate': pubdate.isoformat() if pubdate else None,
            'image': thumb,
        })
    return items


_IMAGE_RE = re.compile(
    r'<meta[^>]+property=["\']og:image["\'][^>]*content\s*=\s*"([^"]+)"', re.I)

def _normalize_url(url):
    try:
        p = urllib.parse.urlparse(url)
        return urllib.parse.urlunparse((p.scheme, p.netloc, p.path, '', '', ''))
    except Exception:
        return url


def _fetch_image(link):
    """Scrape an article page for its Open Graph preview image."""
    try:
        r = requests.get(link, timeout=8)
        if r.status_code != 200 or not getattr(r, 'text', None):
            return None
        html = r.text
        m = _IMAGE_RE.search(html) or re.compile(
            r'<meta[^>]+name=["\']og:image["\'][^>]*content\s*=\s*"([^"]+)"', re.I).search(html)
        if m:
            return m.group(1)
    except Exception:   # noqa: BLE001
        pass
    return None

def _enrich_images(stories):
    """Fill missing 'image' fields by scraping article pages concurrently."""
    # Only enqueue stories that lack an image field.
    pending = [(i, s['url']) for i, s in enumerate(stories) if not s.get('image')]
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(_fetch_image, url): idx for idx, url in pending}
        for f in as_completed(futs):
            try: stories[futs[f]]['image'] = f.result()
            except Exception:   # noqa: BLE001
                pass


def main():
    feeds = load_feeds()
    stories_per_area = cfg.get('stories_per_area', 5) if cfg else 5

    # Fetch every feed concurrently (network I/O bound).
    results_by_area = {area: [] for area in feeds}
    pairs = [(a, f) for a, flist in feeds.items() for f in flist]

    with ThreadPoolExecutor(max_workers=8) as ex:
        fut_to_pair = {}
        for pair in pairs:
            fut = ex.submit(fetch_feed_items, pair[1], pair[0])
            fut_to_pair[fut] = pair
        for fut in as_completed(fut_to_pair):
            area, url = fut_to_pair[fut]
            try:
                items = fut.result()
            except Exception:
                items = None
            if items is not None:   # skip 304 / error (nothing new to report)
                results_by_area[area].extend(items)

    # Persist ETag/Last-Modified cache so the next run skips unchanged feeds.
    try:
        with open(CACHE_PATH, 'w') as f:
            json.dump(_cache, f)
    except Exception:
        pass

    output = {}
    global_seen = set()
    for area in feeds:   # preserve config order
        all_items = results_by_area[area]
        seen = set()
        unique = []
        for it in all_items:
            norm_url = _normalize_url(it['url'])
            if norm_url in seen:
                continue
            seen.add(norm_url)
            unique.append(it)
        unique.sort(key=lambda x: x['pubdate'] or '', reverse=True)
        area_stories = unique[:stories_per_area]
        # Dedup globally: skip URLs already seen in earlier topics
        filtered = []
        for s in area_stories:
            norm_url = _normalize_url(s['url'])
            if norm_url not in global_seen:
                filtered.append(s)
                global_seen.add(norm_url)
        _enrich_images(filtered)   # thumbnails for this run's stories (best effort, concurrent)
        output[area] = filtered


    print(json.dumps(output, ensure_ascii=False))
    return output


if __name__ == '__main__':
    main()
