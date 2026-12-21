"""Untold Investigation demo: Gemini voice (Alnilam) + realistic pictures / stock video + documentary overlays.
Runs on GitHub Actions. Env: GEMINI_API_KEY (needed), PEXELS_API_KEY (optional), GITHUB_REPOSITORY."""
import os, sys, io, json, math, time, random, subprocess, urllib.parse, wave
import numpy as np, requests, soundfile as sf
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS, STYLE

W, H, FPS = 1920, 1080, 30
OUT = os.path.abspath('out'); os.makedirs(OUT, exist_ok=True)
REPO = os.environ.get('GITHUB_REPOSITORY', 'sumonux26/untold-investigation-studio')
VOICE = os.environ.get('VOICE', 'Alnilam')
TITLE_GAP = 4.6
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def run(cmd): subprocess.run(cmd, check=True)

# ------------------------------------------------------------------ voice
PROMPT = ("Narrate this as an experienced male documentary narrator recording in a professional studio. Speak clearly and "
          "articulate every single word, so each word and sentence is easy to understand. Steady, unhurried pace, about 150 words "
          "per minute. Natural, warm and human, a little suspense, never exaggerated. Leave a pause of about one second between "
          "paragraphs.\n\n")
def voice():
    p = os.path.join(OUT, 'voice.wav')
    if os.environ.get('LOCAL') and os.path.exists(p): return p
    r = requests.get(f'https://github.com/{REPO}/releases/download/demo/voice.wav', timeout=60)   # reuse an earlier take: saves quota
    if r.status_code == 200 and len(r.content) > 100000 and not os.environ.get('NEW_VOICE'):
        open(p, 'wb').write(r.content); log('voice: reused from release'); return p
    text = PROMPT + '\n\n'.join(s['say'] for s in SHOTS if s['say'])
    for k in range(3):
        r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent',
                          headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'].strip()},
                          json={'contents': [{'parts': [{'text': text}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
                                'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': VOICE}}}}}, timeout=300)
        if r.status_code == 200:
            part = r.json()['candidates'][0]['content']['parts'][0]['inlineData']
            import base64; raw = base64.b64decode(part['data'])
            if raw[:4] == b'RIFF': open(p, 'wb').write(raw)
            else:
                with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            log('voice: new take', part.get('mimeType')); return p
        log('tts failed', r.status_code, r.text[:300])
        if r.status_code == 429: break
        time.sleep(20)
    raise SystemExit('no voice')

def split_whisper(path):
    """word times from faster-whisper, matched to the script words -> (start, end) per spoken line"""
    import re, difflib
    from faster_whisper import WhisperModel
    m = WhisperModel('base.en', device='cpu', compute_type='int8')
    a, sr0 = sf.read(path); a = a if a.ndim == 1 else a.mean(1)
    a16 = np.interp(np.arange(int(len(a) * 16000 / sr0)) * sr0 / 16000, np.arange(len(a)), a).astype(np.float32)
    segs, _ = m.transcribe(a16, word_timestamps=True, language='en')
    hw = [(re.sub(r"[^a-z0-9]", '', w.word.lower()), w.start, w.end) for sg in segs for w in sg.words]
    hw = [x for x in hw if x[0]]
    lines = [s['say'] for s in SHOTS if s['say']]
    sw, owner = [], []
    for li, l in enumerate(lines):
        for t in l.split():
            t = re.sub(r"[^a-z0-9]", '', t.lower())
            if t: sw.append(t); owner.append(li)
    sm = difflib.SequenceMatcher(None, sw, [x[0] for x in hw], autojunk=False)
    m2h = {}
    for a_, b_, size in sm.get_matching_blocks():
        for k in range(size): m2h[a_ + k] = b_ + k
    first = {}; last = {}
    for k, li in enumerate(owner):
        if k in m2h:
            first.setdefault(li, hw[m2h[k]][1]); last[li] = hw[m2h[k]][2]
    out = []
    for li in range(len(lines)):
        st = first.get(li); en = last.get(li)
        if st is None: st = out[-1][1] if out else 0.0
        if en is None: en = st + 2.0
        out.append((st, en))
    for li in range(1, len(out)):   # keep them in order
        if out[li][0] < out[li - 1][1]: out[li] = (out[li - 1][1], max(out[li][1], out[li - 1][1] + 0.5))
    log('lines (whisper):', [round(b - a_, 1) for a_, b in out], 'matched', len(m2h), 'of', len(sw))
    return out

def split(path, n):
    """the n-1 longest pauses become the line boundaries -> [(start, end)] per spoken line"""
    a, sr = sf.read(path); a = a if a.ndim == 1 else a.mean(1)
    hop = int(sr * 0.02); e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    on = e > max(e.max() * 0.03, 1e-4); idx = np.where(on)[0]; t0, t1 = idx[0] * 0.02, (idx[-1] + 1) * 0.02
    gaps = []; i = 0
    while i < len(on):
        if not on[i]:
            j = i
            while j < len(on) and not on[j]: j += 1
            if i > 0 and j < len(on): gaps.append((j - i, i * 0.02, j * 0.02))
            i = j
        else: i += 1
    words = [len(s['say'].split()) for s in SHOTS if s['say']]; exp = np.cumsum(words)[:-1] / sum(words) * (t1 - t0) + t0
    # pick n-1 pauses in order: long pauses near where each line should end (dynamic programming)
    G = [((b - a_) / 2 + a_, (b - a_)) for _l, a_, b in gaps]; m, K = len(G), n - 1
    NEG = -1e18; best = np.full((K, m), NEG); back = np.zeros((K, m), int)
    sc = lambda k, j: 6.0 * G[j][1] - ((G[j][0] - exp[k]) / 4.0) ** 2
    for j in range(m): best[0, j] = sc(0, j)
    for k in range(1, K):
        run_best, run_arg = NEG, -1
        for j in range(m):
            if j - 1 >= 0 and best[k - 1, j - 1] > run_best: run_best, run_arg = best[k - 1, j - 1], j - 1
            if run_arg >= 0: best[k, j] = run_best + sc(k, j); back[k, j] = run_arg
    j = int(np.argmax(best[K - 1])); pick = [j]
    for k in range(K - 1, 0, -1): j = back[k, j]; pick.append(j)
    cuts = [gaps[j] for j in reversed(pick)]
    segs = []; s = t0
    for g in cuts: segs.append((s, g[1])); s = g[2]
    segs.append((s, t1)); log('lines:', [round(b - a_, 1) for a_, b in segs]); return segs, sr

# ------------------------------------------------------------------ pictures / footage
LAST_PIC = 0.0
def picture(i, prompt):
    p = os.path.join(OUT, f'pic{i:02d}.jpg')
    if os.path.exists(p): return p
    if os.environ.get('LOCAL'): return None
    url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(prompt + ', ' + STYLE) + f'?width=1920&height=1080&nologo=true&seed={1000 + i}'
    global LAST_PIC
    for k in range(7):
        wait = 18 - (time.time() - LAST_PIC)
        if wait > 0: time.sleep(wait)
        LAST_PIC = time.time()
        try:
            r = requests.get(url, timeout=180)
            if r.status_code == 200 and r.headers.get('content-type', '').startswith('image') and len(r.content) > 20000:
                open(p, 'wb').write(r.content); return p
            log('picture', i, r.status_code)
        except Exception as e: log('picture', i, str(e)[:120])
        time.sleep(20 + 10 * k)
    return None

def stock(i, q, need):
    key = os.environ.get('PEXELS_API_KEY', '').strip()
    if not key or not q: return None
    try:
        r = requests.get('https://api.pexels.com/videos/search', headers={'Authorization': key}, params={'query': q, 'orientation': 'landscape', 'size': 'medium', 'per_page': 8}, timeout=60).json()
        for v in r.get('videos', []):
            if v.get('duration', 0) < min(need, 8): continue
            fs = sorted([f for f in v['video_files'] if f.get('width') and 1280 <= f['width'] <= 2560 and f.get('file_type') == 'video/mp4'], key=lambda f: -f['width'])
            if not fs: continue
            p = os.path.join(OUT, f'clip{i:02d}.mp4'); open(p, 'wb').write(requests.get(fs[0]['link'], timeout=180).content); return p
    except Exception as e: log('stock', i, str(e)[:120])
    return None

# ------------------------------------------------------------------ drawing
GOLD, RED, PAPER, INK = (0.95, 0.74, 0.32), (0.86, 0.16, 0.14), (0.93, 0.9, 0.82), (0.08, 0.08, 0.09)
def font(c, name, size): c.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if name == 'Inter' else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def text(c, s, x, y, size, col, a=1.0, name='Inter', anchor='c', track=0):
    font(c, name, size); ws = [c.text_extents(ch)[4] + track for ch in s]; tw = sum(ws) - track
    xx = x - tw / 2 if anchor == 'c' else x; c.set_source_rgba(*col, a)
    for ch, w in zip(s, ws): c.move_to(xx, y); c.show_text(ch); xx += w
    return tw
def overlay_png(i, over):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    kind = over[0]
    if kind == 'tag':
        g = cairo.LinearGradient(0, 0, 700, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(g); c.rectangle(0, 70, 900, 150); c.fill()
        c.rectangle(80, 98, 6, 92); c.set_source_rgba(*RED, 1); c.fill()
        text(c, over[1], 108, 140, 44, (1, 1, 1), 1, 'DejaVu Sans Mono', 'l', 2); text(c, over[2], 110, 182, 28, (0.8, 0.8, 0.82), 1, 'DejaVu Sans Mono', 'l', 2)
    elif kind == 'label':
        font(c, 'Anton', 64); w = c.text_extents(over[1])[4]; x, y = 90, H - 150
        c.rectangle(x - 22, y - 66, w + 44, 86); c.set_source_rgba(0, 0, 0, 0.88); c.fill()
        c.rectangle(x - 22, y + 20, w + 44, 6); c.set_source_rgba(*RED, 1); c.fill()
        c.move_to(x, y); c.set_source_rgb(1, 1, 1); c.show_text(over[1])
    elif kind == 'quote':
        c.set_source_rgba(0, 0, 0, 0.55); c.paint()
        text(c, over[1], W / 2, H / 2 + 40, 150, PAPER, 1, 'Anton', 'c', 4)
        text(c, over[2], W / 2, H / 2 + 120, 30, (0.75, 0.76, 0.8), 1, 'Inter', 'c', 5)
    elif kind == 'file':
        c.save(); c.translate(W - 760, 170); c.rotate(-0.025)
        c.rectangle(14, 16, 620, 430); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
        c.rectangle(0, -40, 220, 50); c.set_source_rgb(0.6, 0.48, 0.3); c.fill(); c.rectangle(0, 0, 620, 430); c.set_source_rgb(0.68, 0.55, 0.36); c.fill()
        c.rectangle(30, 30, 560, 370); c.set_source_rgb(*PAPER); c.fill()
        text(c, 'CASE FILE', 60, 90, 26, RED, 1, 'Inter', 'l', 6)
        for k, (a_, b_) in enumerate(over[1]):
            text(c, a_ + ':', 60, 170 + k * 70, 24, (0.4, 0.38, 0.35), 1, 'DejaVu Sans Mono', 'l'); text(c, b_, 230, 170 + k * 70, 30, INK, 1, 'DejaVu Sans Mono', 'l')
        c.restore()
    p = os.path.join(OUT, f'ov{i:02d}.png'); s.write_to_png(p); return p

def anim_shot(i, kind, dur, path):
    """chart and title shots are drawn frame by frame"""
    n = int(dur * FPS); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-vf', 'noise=alls=6:allf=t+u,vignette=PI/5', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    r = np.random.default_rng(9); mk = np.cumsum(r.normal(-0.8, 11, 200)); mk[130:] += np.linspace(0, 200, 70)
    for f in range(n):
        t = f / FPS; u = min(1, t / max(1, dur - 1.0))
        g = cairo.RadialGradient(W / 2, H / 2, 100, W / 2, H / 2, 1300); g.add_color_stop_rgb(0, 0.07, 0.075, 0.09); g.add_color_stop_rgb(1, 0.015, 0.016, 0.02); c.set_source(g); c.paint()
        if kind == 'chart':
            for gy in range(250, 900, 80): c.move_to(160, gy); c.line_to(1760, gy); c.set_source_rgba(1, 1, 1, 0.05); c.set_line_width(2); c.stroke()
            m = max(2, int(200 * u))
            c.move_to(160, 640 + mk[0])
            for k in range(1, m): c.line_to(160 + k * 8, 640 + mk[k])
            c.set_source_rgba(0.8, 0.3, 0.3, 0.9); c.set_line_width(5); c.stroke()
            c.move_to(160, 820)
            for k in range(1, m): c.line_to(160 + k * 8, 820 - k * 2.6)
            c.set_source_rgba(*GOLD, 1); c.set_line_width(8); c.stroke()
            text(c, 'THE MARKET', 160, 200, 34, (0.85, 0.35, 0.35), min(1, t * 2), 'Inter', 'l', 3)
            text(c, 'MADOFF: ~1% A MONTH, EVERY MONTH', 160, 250, 34, GOLD, min(1, max(0, t - 1) * 2), 'Inter', 'l', 3)
            if t > dur * 0.55: text(c, 'TOO SMOOTH TO BE REAL', W / 2, 980, 60, (1, 1, 1), min(1, (t - dur * 0.55) * 2), 'Anton', 'c', 3)
        else:
            k = min(1, t / 1.2); w = 760 * k
            c.move_to(W / 2 - w / 2, 600); c.line_to(W / 2 + w / 2, 600); c.set_source_rgba(*GOLD, 1); c.set_line_width(3); c.stroke()
            text(c, 'UNTOLD INVESTIGATION', W / 2, 360, 30, (0.75, 0.76, 0.8), min(1, t * 2), 'Inter', 'c', 14)
            text(c, 'THE MAN WHO', W / 2, 450, 72, PAPER, min(1, max(0, t - 0.4) * 2), 'Anton', 'c', 10)
            text(c, 'NEVER LOST MONEY', W / 2, 565, 120, PAPER, min(1, max(0, t - 0.7) * 2), 'Anton', 'c', 6)
            text(c, 'THE $65 BILLION LIE OF BERNIE MADOFF', W / 2, 670, 32, GOLD, min(1, max(0, t - 1.3) * 2), 'Inter', 'c', 6)
        a = min(1, t / 0.35, (dur - t) / 0.35)
        if a < 1: c.set_source_rgba(0, 0, 0, 1 - max(0, a)); c.paint()
        s.flush(); ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); assert ff.wait() == 0

GRADE = 'eq=contrast=1.07:saturation=0.8:brightness=-0.02,colorbalance=bs=0.05:bm=0.02:rh=0.03,noise=alls=7:allf=t+u,vignette=PI/5'
def photo_shot(i, img, ov, dur, path):
    n = int(dur * FPS) + 1; mode = i % 4
    z = {0: f"1.06+0.10*on/{n}", 1: f"1.16-0.10*on/{n}", 2: "1.12", 3: "1.12"}[mode]   # never below 1.06: hides the corner mark
    x = {2: f"(iw-iw/zoom)*on/{n}", 3: f"(iw-iw/zoom)*(1-on/{n})"}.get(mode, "iw/2-(iw/zoom/2)")
    vf = f"[0]scale=3840:2160,zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{GRADE}[v]"
    ins = ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', img]
    if ov: ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', ov]; vf += f";[1]format=rgba,fade=in:st=0.5:d=0.4:alpha=1[o];[v][o]overlay[w]"
    last = '[w]' if ov else '[v]'
    vf += f";{last}fade=in:d=0.3,fade=out:st={max(0, dur - 0.3):.3f}:d=0.3,format=yuv420p[out]"
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', vf, '-map', '[out]', '-t', f'{dur:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', str(FPS), path])
def clip_shot(i, clip, ov, dur, path):
    vf = f"[0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts=1.15*PTS,fps={FPS},{GRADE}[v]"
    ins = ['-stream_loop', '-1', '-i', clip]
    if ov: ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', ov]; vf += f";[1]format=rgba,fade=in:st=0.5:d=0.4:alpha=1[o];[v][o]overlay[w]"
    last = '[w]' if ov else '[v]'
    vf += f";{last}fade=in:d=0.3,fade=out:st={max(0, dur - 0.3):.3f}:d=0.3,format=yuv420p[out]"
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', vf, '-map', '[out]', '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', str(FPS), path])

# ------------------------------------------------------------------ sound
def music(T, sr=48000):
    """a quiet dark bed: slow minor chords on soft pads, a low pulse, a few far-away piano notes"""
    n = int(T * sr); x = np.arange(n) / sr; out = np.zeros(n, np.float32)
    chords = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (98.0, 123.47, 146.83), (82.41, 103.83, 123.47)]
    bar = 8.0
    for b in range(int(T / bar) + 1):
        t0 = b * bar; i0, i1 = int(t0 * sr), min(n, int((t0 + bar + 2) * sr))
        if i0 >= n: break
        tt = x[i0:i1] - t0; env = np.minimum(1, tt / 2.5) * np.exp(-np.maximum(0, tt - bar) * 1.5)
        for f in chords[b % 4]:
            out[i0:i1] += (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.003 * tt) + 0.2 * np.sin(2 * np.pi * f * 0.5 * tt)) * env * 0.12
        for k, f in enumerate((chords[b % 4][2] * 4, chords[b % 4][1] * 4)):
            j0 = int((t0 + 1.5 + k * 3.2) * sr); m = min(n - j0, int(3 * sr))
            if m > 0: tk = np.arange(m) / sr; out[j0:j0 + m] += np.sin(2 * np.pi * f * tk) * np.exp(-tk * 2.2) * 0.05
    pulse = np.sin(2 * np.pi * 45 * x) * np.exp(-((x % 2.0) * 7)) * 0.15
    out = out + pulse.astype(np.float32)
    k = int(sr * 0.0015); ker = np.ones(k) / k; out = np.convolve(out, ker, 'same').astype(np.float32)   # soften
    return out / (np.max(np.abs(out)) + 1e-9)

def main():
    r = requests.get(f'https://github.com/{REPO}/releases/download/demo/pics.tar', timeout=120)
    if r.status_code == 200 and len(r.content) > 10000 and not os.environ.get('NEW_PICS'):
        import tarfile; tarfile.open(fileobj=io.BytesIO(r.content)).extractall(OUT); log('pictures: reused', len([f for f in os.listdir(OUT) if f.startswith('pic')]))
    vp = voice()
    spoken = [s for s in SHOTS if s['say']]
    try: segs = split_whisper(vp); vsr = sf.info(vp).samplerate
    except Exception as e:
        log('whisper failed, using pauses:', str(e)[:200]); segs, vsr = split(vp, len(spoken))
    a, _ = sf.read(vp); a = a if a.ndim == 1 else a.mean(1)
    # the take may start with the narrator reading the style note: start at the first script word, stop after the last
    v_off = max(0.0, segs[0][0] - 0.35); v_end = min(len(a) / vsr, segs[-1][1] + 1.0)
    a = a[int(v_off * vsr):int(v_end * vsr)]; segs = [(x - v_off, y - v_off) for x, y in segs]
    log('voice trimmed: start', round(v_off, 1), 's, length', round(len(a) / vsr, 1), 's')
    # timeline: each spoken line keeps its natural place; the title card adds a gap after its line
    lead = 0.6
    ti = next(k for k, s in enumerate(SHOTS) if s.get('title')); gap_after = sum(1 for s in SHOTS[:ti] if s['say']) - 1
    j = 0; offs = 0.0; place = []
    for k, s in enumerate(SHOTS):
        if s.get('title'): place.append(('title', None)); continue
        place.append(('line', j)); j += 1
    starts = [segs[0][0]] + [segs[m][0] - 0.25 for m in range(1, len(segs))]
    ends = starts[1:] + [segs[-1][1] + 1.2]
    # voice track with the gap inserted
    T_voice = len(a) / vsr; cut = ends[gap_after]
    total = lead + T_voice + TITLE_GAP + 1.0
    sr = 48000; vo = np.zeros(int(total * sr) + 1, np.float32)
    a48 = np.interp(np.arange(int(len(a) * sr / vsr)) * vsr / sr, np.arange(len(a)), a).astype(np.float32)
    c48 = int(cut * sr); vo[int(lead * sr):int(lead * sr) + c48] += a48[:c48]
    rest = a48[c48:]; p0 = int((lead + cut + TITLE_GAP) * sr); vo[p0:p0 + len(rest)] += rest[:len(vo) - p0]
    shots = []
    for k, (kind, m) in enumerate(place):
        if kind == 'title': shots.append((k, lead + cut, TITLE_GAP)); continue
        s0, e0 = starts[m], ends[m]; sh = (TITLE_GAP if m > gap_after else 0.0) + lead
        st = (0.0 if m == 0 else s0 + sh); en = e0 + sh
        shots.append((k, st, en - st))
    for k, s in enumerate(SHOTS):
        if s.get('pic') and not (s.get('stock') and os.environ.get('PEXELS_API_KEY')): log('picture', k, 'ok' if picture(k, s['pic']) else 'MISSING')
    import tarfile
    with tarfile.open(os.path.join(OUT, 'pics.tar'), 'w') as tf:
        for f in sorted(os.listdir(OUT)):
            if f.startswith('pic') and f.endswith('.jpg'): tf.add(os.path.join(OUT, f), arcname=f)
    files = []
    for k, st, dur in shots:
        s = SHOTS[k]; path = os.path.join(OUT, f'shot{k:02d}.mp4'); over = s.get('over')
        if over and over[0] in ('chart', 'title'): anim_shot(k, over[0], dur, path)
        else:
            ov = overlay_png(k, over) if over else None
            clip = stock(k, s.get('stock'), dur)
            if clip: clip_shot(k, clip, ov, dur, path)
            else:
                img = picture(k, s['pic'])
                if not img: raise SystemExit(f'no picture for shot {k}')
                photo_shot(k, img, ov, dur, path)
        files.append(path); log('shot', k, round(dur, 1), 'stock' if s.get('stock') and os.path.exists(os.path.join(OUT, f'clip{k:02d}.mp4')) else 'pic')
    lst = os.path.join(OUT, 'list.txt'); open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(OUT, 'video.mp4')])
    T = sum(d for _, _, d in shots)
    mus = music(T + 1, sr)[:len(vo)]; mus = np.pad(mus, (0, max(0, len(vo) - len(mus))))
    env = np.convolve((np.abs(vo) > 0.02).astype(np.float32), np.ones(int(sr * 0.4)) / (sr * 0.4), 'same')
    bed = mus * (0.16 - 0.09 * np.clip(env * 3, 0, 1))
    sf.write(os.path.join(OUT, 'vo.wav'), vo, sr); sf.write(os.path.join(OUT, 'bed.wav'), bed.astype(np.float32), sr)
    run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'vo.wav'), '-i', os.path.join(OUT, 'bed.wav'), '-filter_complex',
         '[0]highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,equalizer=f=3500:t=q:w=1:g=2[v];[v][1]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9[a]',
         '-map', '[a]', '-ar', '48000', os.path.join(OUT, 'mix.wav')])
    run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'video.mp4'), '-i', os.path.join(OUT, 'mix.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-shortest', '-movflags', '+faststart', os.path.join(OUT, 'untold_demo.mp4')])
    log('done', round(T, 1), 's')

if __name__ == '__main__':
    main()
