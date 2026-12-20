import os, sys, requests

WEBHOOK = os.getenv('MATTERMOST_WEBHOOK') or "https://192.168.11.84/hooks/nygpre7n73r7mmb4bb3ia8uemc"

def main():
    if len(sys.argv) < 2:
        print("usage: post_story.py <message_file>", file=sys.stderr)
        sys.exit(2)
    msg_file = sys.argv[1]
    try:
        with open(msg_file) as f:
            text = f.read().strip()
    except Exception as e:
        print(f"ERROR reading {msg_file}: {e}", file=sys.stderr)
        sys.exit(3)
    if not text:
        print("EMPTY message", file=sys.stderr)
        sys.exit(4)
    try:
        r = requests.post(WEBHOOK, json={"text": text}, timeout=15, verify=False)
        body = r.text.strip()
        if r.status_code == 200 and body == 'ok':
            print("POSTED ok")
        else:
            print(f"FAILED status={r.status_code} body={body!r}", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"ERROR posting: {e}", file=sys.stderr)
        sys.exit(5)

if __name__ == '__main__':
    main()
