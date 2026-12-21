"""Fetch the pictures and stock video an episode needs. Runs on GitHub Actions.
python ep01/assets.py ep01 pics     -> out/pics/<id>.jpg  (AI stills, image.pollinations.ai, anonymous)
python ep01/assets.py ep01 stock    -> out/stock/<id>.mp4 (Pixabay, needs PIXABAY_API_KEY)
<id> = short hash of the prompt / query, so the editor finds the same files."""
import os, sys, time, json, hashlib, urllib.parse, importlib.util, random
import requests

EP, WHAT = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('script', os.path.join(EP, 'script.py')); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
def hid(t): return hashlib.sha1(t.encode()).hexdigest()[:10]
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

def all_shots():
    for b in S.BEATS:
        for s in b['shots']: yield s

def pics():
    d = 'out/pics'; os.makedirs(d, exist_ok=True)
    want = {}
    for s in all_shots():
        if s['k'] in ('img', 'aiv'): want[hid(s['p'])] = s['p']
        if s['k'] == 'stock' and s.get('alt'): want[hid(s['alt'])] = s['alt']   # fallback still if no stock clip fits
    log('pictures wanted', len(want))
    for n, (k, p) in enumerate(want.items()):
        out = os.path.join(d, k + '.jpg')
        if os.path.exists(out): continue
        prompt = p + ', ' + S.STYLE
        for t in range(6):
            url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt) + f'?width=1920&height=1088&nologo=true&seed={random.randint(1, 10**6)}'
            try:
                r = requests.get(url, timeout=240)
                if r.status_code == 200 and r.headers.get('content-type', '').startswith('image') and len(r.content) > 30000:
                    open(out, 'wb').write(r.content); log(n, 'ok', k, len(r.content)); break
                log(n, 'retry', r.status_code)
            except Exception as e: log(n, 'err', str(e)[:80])
            time.sleep(20)
        time.sleep(15)

def stock():
    d = 'out/stock'; os.makedirs(d, exist_ok=True); key = os.environ.get('PIXABAY_API_KEY', '').strip()
    if not key: log('no PIXABAY_API_KEY'); return
    credits = {}
    for s in all_shots():
        if s['k'] != 'stock': continue
        k = hid(s['q']); out = os.path.join(d, k + '.mp4')
        if os.path.exists(out): continue
        r = requests.get('https://pixabay.com/api/videos/', params=dict(key=key, q=s['q'], per_page=20, safesearch='true', video_type='film'), timeout=60)
        if r.status_code != 200: log('pixabay', r.status_code, s['q']); continue
        best = None
        for h in r.json().get('hits', []):
            m = h['videos'].get('medium') or {}; v = m if m.get('width', 0) >= 1900 else (h['videos'].get('large') if (h['videos'].get('large') or {}).get('url') else m)
            if not v or v['width'] < 1900 or h['duration'] < 6: continue
            score = h.get('downloads', 0) + 50 * h.get('likes', 0)
            if not best or score > best[0]: best = (score, v, h)
        if not best: log('no stock for', s['q']); continue
        _, v, h = best
        vid = requests.get(v['url'], timeout=300)
        if vid.status_code == 200: open(out, 'wb').write(vid.content); credits[k] = dict(q=s['q'], page=h['pageURL'], user=h['user']); log('stock ok', s['q'], v['width'], h['duration'])
        time.sleep(1.5)
    json.dump(credits, open(os.path.join(d, 'credits.json'), 'w'), indent=1)

if __name__ == '__main__':
    {'pics': pics, 'stock': stock}[WHAT]()
