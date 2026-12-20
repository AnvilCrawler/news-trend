import os, requests

def post_to_mattermost(text):
    url=os.getenv('MATTERMOST_WEBHOOK')
    if not url:
        raise RuntimeError('MATTERMOST_WEBHOOK env not set')
    payload={'text':text}
    r=requests.post(url,json=payload,verify=False,timeout=10)
    r.raise_for_status()
    if r.text.strip()!= 'ok':
        raise RuntimeError(f'Mattermost returned non-ok: {r.text}')
