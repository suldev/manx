import hashlib
import os
import tempfile
from datetime import datetime
import requests
import log

timeout_seconds = 30

def read(remote, cache_dir):
    path = os.path.join(cache_dir, hashlib.sha256(remote.encode()).hexdigest() + '.txt')
    text = download(remote)
    if text is None:
        return read_cache(remote, path)
    write_cache(path, text)
    return text.split('\n')

def download(remote):
    try:
        res = requests.get(remote, timeout=timeout_seconds)
    except requests.RequestException as e:
        log.warn("Unable to download " + remote + ": " + str(e))
        return None
    if res.status_code != 200:
        log.warn(str(res.status_code) + " " + res.reason + ": " + remote)
        return None
    # Error pages and captive portals can return 200
    body = res.text.lstrip('\ufeff \t\r\n')
    if not body or body.startswith('<'):
        log.warn("Response is empty or a web page: " + remote)
        return None
    return res.text

def read_cache(remote, path):
    try:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        saved = datetime.fromtimestamp(os.path.getmtime(path))
    except (OSError, UnicodeError):
        log.warn("No cached copy, skipping " + remote)
        return None
    log.warn(f"Using copy cached {saved:%Y-%m-%d %H:%M} for {remote}")
    return text.split('\n')

def write_cache(path, text):
    temp = None
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # Replace in one step so an interrupted run cannot damage the last good copy
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=os.path.dirname(path), delete=False) as f:
            temp = f.name
            f.write(text)
        os.replace(temp, path)
    except (OSError, UnicodeError) as e:
        log.warn("Unable to cache list: " + str(e))
        if temp and os.path.exists(temp):
            os.remove(temp)