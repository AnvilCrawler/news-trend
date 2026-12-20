# Mattermost Incoming Webhook Pitfalls

* The `channel` key in the JSON payload is ignored; the webhook posts to the channel where it was created.
* A 200 response may still indicate failure if the body is not exactly `ok`. Always check `response.text.strip() == 'ok'`.
* Self‑signed certificates require `verify=False` or adding the host CA to the trust store.
* Using `http://` instead of `https://` avoids certificate verification but may expose traffic.

## Validating the webhook
The script sends a JSON payload `{"text": <message>}` via a POST request with `verify=False`. It expects the response body to be exactly the string `ok`. If the response differs, an exception is raised.
## Usage
- Set the environment variable: `export MATTERMOST_WEBHOOK=https://<host>/hooks/<token>`
- The webhook must have been created in the target channel; the channel name is not passed in the payload.
- The webhook token should be kept secret; never log or expose it.

## Security
- Because the request is sent over HTTPS, the certificate is ignored (`verify=False`). If you are concerned about man‑in‑the‑middle attacks, consider enabling certificate verification.
