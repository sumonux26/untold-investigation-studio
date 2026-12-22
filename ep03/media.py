"""Fetch hand-picked Pixabay media listed in <ep>/media.json: stock videos by id (API) and music / sound effects by CDN path.
Writes out/media/v<id>.mp4, out/media/<name>.mp3 and out/media/credits.json."""
import os, sys, json, time, requests
EP = sys.argv[1]; d = 'out/media'; os.makedirs(d, exist_ok=True)
M = json.load(open(os.path.join(EP, 'media.json'))); key = os.environ.get('PIXABAY_API_KEY', '').strip()
H = {'User-Agent': 'Mozilla/5.0 (untold-investigation-studio)'}
credits = {'videos': {}, 'audio': {}}
for vid in M.get('videos', []):
    r = requests.get('https://pixabay.com/api/videos/', params=dict(key=key, id=vid), timeout=60)
    if r.status_code != 200 or not r.json().get('hits'): print('no video', vid, r.status_code, flush=True); continue
    h = r.json()['hits'][0]; vs = h['videos']
    v = next((vs[k] for k in ('large', 'medium') if (vs.get(k) or {}).get('url') and vs[k]['width'] >= 1900), None) or vs.get('medium')
    data = requests.get(v['url'], timeout=300, headers=H)
    if data.status_code == 200:
        open(os.path.join(d, f'v{vid}.mp4'), 'wb').write(data.content)
        credits['videos'][str(vid)] = dict(page=h['pageURL'], user=h['user'], w=v['width'], dur=h['duration'], tags=h['tags'])
        print('video ok', vid, v['width'], h['duration'], h['tags'], flush=True)
    time.sleep(1)
for name, path in M.get('audio', {}).items():
    url = f'https://cdn.pixabay.com/audio/{path}.mp3'
    r = requests.get(url, timeout=120, headers=H)
    print('audio', name, r.status_code, len(r.content), flush=True)
    if r.status_code == 200 and len(r.content) > 10000:
        open(os.path.join(d, name + '.mp3'), 'wb').write(r.content); credits['audio'][name] = url
json.dump(credits, open(os.path.join(d, 'credits.json'), 'w'), indent=1)
