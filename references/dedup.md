# Deduplication

The skill keeps a local JSON file `posted_articles.json` that maps article URLs to the publication timestamp. When the skill starts it loads this file. After a successful Mattermost post, the article URL is added to this map and the file is written immediately. This guarantees that if the same article appears in multiple categories, it will be posted only once, the first time its topic is processed. Subsequent topics skip the article because its URL is already in the map.

The file is never read concurrently: the main script runs topics sequentially, so no race condition can occur. If a topic fails to post, the URL is *not* written, allowing the article to be retried in the next run.

If you need to reset the deduplication state, delete `posted_articles.json` or edit its contents to remove unwanted URLs.
