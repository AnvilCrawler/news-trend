# Mattermost Webhook Validation

The skill posts messages via a Mattermost incoming‑webhook. The webhook expects a JSON payload with a single key `text`. The HTTP response must be 200 OK and the body must literally be the string `ok` (no whitespace). The script checks `r.text.strip() == 'ok'`. Any other response (including an empty body or an HTML error page) is treated as a failure and the article is not marked as posted.

If you receive a 200 but the body is not `ok`, confirm that you are using the correct webhook URL. The Mattermost UI can sometimes generate a new hook or an error page if the URL is malformed.
