# RSS Feed Selection Guidelines

- Pick feeds that are well‑maintained and provide recent content (updated at least daily).
- Prefer public RSS feeds that do not require authentication or API keys.
- Avoid feeds that redirect to HTML pages; the parser expects XML.
- If a feed contains too many items, limit the fetch to the first 20 entries to keep the JSON small.
- Use feeds from major news outlets (NYTimes, BBC, Politico, TechCrunch, TheVerge, AlJazeera) to ensure coverage across the requested categories.

These guidelines were derived from the live news‑trend run on 2026‑11‑11 and help avoid malformed RSS or authentication failures.

### Default Feed List
The following feeds are hard‑coded in `scripts/fetch_news.py` for each category.
- **politics**
  - https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml
  - https://feeds.politico.com/politico/print/rss.xml
  - https://feeds.bbci.co.uk/news/politics/rss.xml
- **economics**
  - https://rss.nytimes.com/services/xml/rss/nyt/Business.xml
  - https://feeds.bbci.co.uk/news/business/rss.xml
  - https://www.cnbc.com/id/10072736/device/rss/rss.html
- **health & fitness**
  - https://rss.nytimes.com/services/xml/rss/nyt/Health.xml
  - https://feeds.bbci.co.uk/news/health/rss.xml
  - https://www.webmd.com/rss.xml
- **world news**
  - https://rss.nytimes.com/services/xml/rss/nyt/World.xml
  - https://feeds.bbci.co.uk/news/world/rss.xml
  - https://www.aljazeera.com/xml/rss/all.xml
- **technology**
  - https://techcrunch.com/feed/
  - https://feeds.bbci.co.uk/news/technology/rss.xml
  - https://www.theverge.com/rss/index.xml
- **general** (added by user)
  - https://rss.cnn.com/rss/cnn_topstories.rss
  - https://feeds.nbcnews.com/nbcnews/main?format=xml
  - https://www.reuters.com/tools/rss
  - https://www.newsweek.com/rss
