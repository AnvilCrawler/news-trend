---
name: news-trend
description: "Collects and summarizes news, posts to Mattermost."
version: 1.0.2
author: Hermes Agent
license: MIT
category: research
tags: news, mattermost, cron
related_skills: portfolio_updates
---

## When to Use

Use this skill when you want a daily, deterministic feed of summarized news stories posted to a Mattermost channel. The cron job `news-trend-8am-ET` (expr `0 5 * * *`, America/Los_Angeles) triggers the skill automatically. Note: config.json currently defines 4 categories (politics, economics, world news, technology); health & fitness was dropped.

# News‑Trend Agent

This skill fetches the top 5 news stories from each category defined in config.json (currently: politics, economics, world news, technology). It then delegates a separate sub‑agent to each story to:

- read the article
- produce a 3–5 sentence summary
- post the summary to the configured Mattermost channel

## Run (deterministic)

The skill is invoked by the Hermes scheduler via its cron job entry. No explicit script is required; the scheduler runs the skill and follows the procedure below.

### Important: delegate_task is a directly‑listed tool

Pitfall: Do not invoke `delegate_task` via `tool_call`. It is a direct tool and must be called as a top‑level tool. Wrapping it in `tool_call` results in an error and no sub‑agents are spawned.

When invoking the sub‑agent workflow, call the `delegate_task` tool directly; do **not** wrap it in a `tool_call` invocation. The tool returns a status string per task, and the caller is responsible for collecting the results.

## Procedure

1. Run the deterministic pipeline directly: `cd /home/hermes/.hermes/skills/news-trend && ./venv/bin/python scripts/run.py`. Pitfall: `hermes run` is NOT a real hermes subcommand (verified v0.23.5) — the old instruction was wrong. The batched pipeline needs no delegate_task, so the venv interpreter is correct; in unattended cron runs, `execute_code` and `python3 -c` are blocked by approvals, so run the script file with the venv interpreter instead.
2. Load the configuration from `config.json` (defines the categories and RSS feeds). The file no longer contains ticker symbols.
3. Execute `scripts/fetch_news.py` using the verified virtual‑env interpreter: `./venv/bin/python scripts/fetch_news.py`. The script outputs a JSON object mapping each category to a list of up to 5 story objects (`title`, `url`, `source`, `pubdate`).
4. Run `scripts/format_report.py` to convert the JSON output from `fetch_news.py` into a human‑readable markdown summary.\n   For each story, create a sub‑agent task. The task prompt instructs the sub‑agent to:\n   * Use `web_extract` to fetch the article content.\n   * Write a markdown summary message to a temporary file in the skill workspace. The format should be:\n     ```markdown\n     ### <Category> — <Title>\n     _Source: <Source>_\n\n     <3–5 sentence summary>\n\n     [Read more](<URL>)\n     ```\n   * Run the helper script `scripts/post_story.py` with the path to the summary file. The script POSTs the message to the Mattermost webhook and validates that the response body is exactly `ok`.\n   * Return a brief status string (e.g., `POSTED ok` or `FAILED`).\n5. Use the `delegate_task` tool to spawn these sub‑agents in waves of up to 10 concurrent tasks (the default `delegation.max_concurrent_children` limit). Collect the status results.
6. After all waves complete, aggregate the results and log the number of successful posts.

## Dependencies

- `web_extract` tool for article retrieval.
- `terminal` tool for invoking helper scripts.
- `delegate_task` tool for spawning sub‑agents.
- The virtual‑env interpreter at `./venv/bin/python`.
- `ruamel.yaml` must be installed in the Hermes runtime (used by the config parser). If missing, the skill will fail with `ModuleNotFoundError: No module named 'ruamel'`.

## Interpreter

The skill must be invoked by the Hermes scheduler or `hermes run`. Use the virtual‑env interpreter at `./venv/bin/python`. Do **not** run the script with `python3` or `python` directly; the Hermes runtime registers `delegate_task` and provides environment variables needed for the workflow. Running outside Hermes will fail due to missing tool registrations.
- Fallback: if `hermes run` fails because `hermes_tools` or `ruamel` cannot be imported, run `scripts/fetch_news.py` and `scripts/post_story.py` directly with `python3` and post the stories manually.

## Configuration

- `config.json` defines the categories and their RSS feed URLs.
- `MATTERMOST_WEBHOOK` environment variable or the hard‑coded webhook URL in `scripts/post_story.py`.

## Notes

- The skill must be invoked by Hermes scheduler or hermes CLI to ensure the correct interpreter and environment. Direct execution bypasses the tool registration and will error.
- All network calls are wrapped with timeouts; failed fetches are skipped, and failed posts are reported.
- `scripts/fetch_news.py` now fetches all RSS feeds concurrently (ThreadPoolExecutor) and caches each feed's ETag / Last-Modified in `scripts/feeds_cache.json`, so subsequent runs skip unchanged feeds entirely via conditional GET. Delete the cache file to force a full refetch.
- Delivery posts each topic's new articles as one batched Mattermost message; topics are posted concurrently with ThreadPoolExecutor. Only successfully-delivered URLs are marked posted so a failed batch retries next run.
- The cron job entry for this skill is `news-trend-daily`, which runs the skill according to the schedule defined in the workspace cron configuration.

## References\n\n- `references/dedup.md` – explains how the skill prevents duplicate posts by updating `posted_articles.json` immediately after a successful post.\n- `references/webhook_validation.md` – describes the Mattermost webhook response validation (must be exactly "ok" on HTTP 200).

- Active dedup state is `scripts/posted_articles.json` (run.py's POSTED_LIST_PATH); the root-level `posted_articles.json` is a stale leftover — verify against the scripts/ copy.
- `references/ruamel.yaml.md` – ensures the `ruamel.yaml` dependency is installed.
