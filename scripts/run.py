#!/usr/bin/env python3
import importlib.util as _iu
import json
import os
import sys

from concurrent.futures import ThreadPoolExecutor, as_completed

import datetime
import requests

POSTED_LIST_PATH = os.path.join(os.path.dirname(__file__), 'posted_articles.json')
WEBHOOK_URL = os.getenv('MATTERMOST_WEBHOOK', 'https://192.168.11.84/hooks/rassdaru6if1tf8h5conh9nytr')


def fetch_news():
    mod_path = os.path.join(os.path.dirname(__file__), 'fetch_news.py')
    spec = _iu.spec_from_file_location('news_trend_fetch', mod_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'could not load {mod_path}')
    mod = _iu.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:   # noqa: BLE001
        raise RuntimeError(f'fetch_news failed: {e}') from e
    result = getattr(mod, 'main', lambda: None)()
    return result if isinstance(result, dict) else {}

# Load and save posted list

def load_posted():
    if os.path.exists(POSTED_LIST_PATH):
        with open(POSTED_LIST_PATH) as f:
            return json.load(f)
    return {}

def save_posted(d):
    tmp = POSTED_LIST_PATH + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(d, f, indent=2)
    os.replace(tmp, POSTED_LIST_PATH)

# Post to Mattermost

def post_to_mm(text):
    payload = {"text": text}
    r = requests.post(WEBHOOK_URL, json=payload, timeout=10, verify=False)
    r.raise_for_status()
    if r.text.strip() != 'ok':
        raise RuntimeError(f'Unexpected Mattermost response: {r.text}')

def build_topic_message(topic, articles):
    lines = [f"*{topic}*"]
    for art in articles:
        title = art.get('title', '')
        url = art.get('url', '')
        source = art.get('source', '')
        pub = art.get('pubdate', '')
        # img = art.get('image')
        thumb = ""
        lines.append(f"• *{title}*\n  Source: {source}\n  Published: {pub}{thumb}\n  {url}")
    return "\n".join(lines)

def post_topic(webhook_url, topic, articles):
    text = build_topic_message(topic, articles)
    try:
        post_to_mm(text)
        print(f'Posted batch for *{topic}* ({len(articles)} article(s))')
        return True
    except Exception as e:   # noqa: BLE001
        print(f'Failed to post batch for *{topic}*: {e}', file=sys.stderr)
        return False

# Main logic

def main():
    news = fetch_news()
    print('Fetched news areas:', len(news))
    posted = load_posted()
    now = datetime.datetime.utcnow()
    # Purge old entries
    threshold = now - datetime.timedelta(days=30)
    posted = {u: d for u, d in posted.items() if datetime.datetime.fromisoformat(d).replace(tzinfo=None) >= threshold}

    new_by_area = {}
    for area, stories in news.items():
        batch = [s for s in stories if s.get('url') not in posted]
        if batch:
            new_by_area[area] = batch

    print('New articles by topic:', {k: len(v) for k, v in sorted(new_by_area.items())})

    delivered_topics = set()
    failed_topics = []
    if new_by_area:
        for area, arts in new_by_area.items():
            success = post_topic(WEBHOOK_URL, area, arts)
            if success:
                for art in arts:
                    url = art.get('url')
                    if url:
                        posted[url] = art.get('pubdate')
                save_posted(posted)
            else:
                print(f"Skipping update of posted list for failed topic *{area}*")

    # Print summary of delivered topics
    print(f'Delivered {sum(len(new_by_area[a]) for a in new_by_area)} article(s) across {len(new_by_area)} topic(s)')


if __name__ == "__main__":
    main()
