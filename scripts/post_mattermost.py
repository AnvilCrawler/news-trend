import os, sys, json, requests

def post(message):
    webhook = os.getenv('MATTERMOST_WEBHOOK')
    if not webhook:
        raise ValueError('MATTERMOST_WEBHOOK not set')
    payload = {"text": message}
    r = requests.post(webhook, json=payload, timeout=10, verify=False)
    r.raise_for_status()
    if r.text.strip() != 'ok':
        raise RuntimeError(f"Unexpected response: {r.text}")
    return True

if __name__ == '__main__':
    raw = sys.stdin.read()
    post(raw)
