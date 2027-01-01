"""Narration for an episode: Gemini TTS (voice Alnilam) in chunks -> faster-whisper word times -> one clip per beat.
Usage: python ep01/voice.py ep01      (on GitHub Actions; needs GEMINI_API_KEY)
Writes out/voice/b###.wav + out/voice/beats.json. Chunks already made are reused from the release (saves free quota)."""
import os, sys, re, json, base64, wave, time, difflib, importlib.util, tarfile, io
import numpy as np, requests, soundfile as sf

EP = sys.argv[1] if len(sys.argv) > 1 else 'ep04x'
spec = importlib.util.spec_from_file_location('script', os.path.join(EP, 'script.py')); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
REPO = os.environ.get('GITHUB_REPOSITORY', 'sumonux26/untold-investigation-studio')
OUT = os.path.abspath('out/voice'); os.makedirs(OUT, exist_ok=True)
VOICE = os.environ.get('VOICE', 'Alnilam'); MODEL = os.environ.get('TTS_MODEL', 'gemini-3.8-flash-tts')

BASE = ("You are a male documentary narrator recording a serious documentary about the rivalry between two superpowers, in a quiet studio, telling the story like a film. "
        "Speak clearly so every word is easy to understand, at an unhurried storytelling pace. Natural and human, never like an advert, never like a news reader. "
        "Each short sentence lands on its own, with a small pause after it. ")
MOODS = [  # cold open, then each chapter in order
    "Low, tense and close to the microphone, like the first minute of a thriller. 'it is illegal to sell it to China.' is slow and firm. 'So follow this one chip.' is quiet and inviting. 'Out of the factory.' and 'Onto a ship.' are short and clipped. 'and decide who wins the A.I. race.' builds and ends strong. Then a beat of silence. 'Power. Minds. Metals. Money.' are four separate words, each with its own weight. The last sentence is slow and heavy.",
    "Calm, curious storytelling, explaining simply, like to a smart friend. 'Not limits.' then 'Bans.' are slow and firm with a pause between them. 'East. To America.' is quiet and certain.",
    "Confident and brisk, like reading a scoreboard. The money figures are read clearly, with a little awe. The final question is slower, with real doubt.",
    "Quiet and intrigued. 'Electricity.' stands alone after a pause. 'But here is the awkward part.' has a hint of dry irony. 'Chips like ours.' is quiet.",
    "Thoughtful and a little surprised, like sharing a finding most people have not heard. 'People do.' is quiet. 'Forty-one percent. Against thirty-four.' is slow and clear. 'Free to download. Free to change.' is light and quick. The last two sentences are balanced against each other, slow, like a verdict.",
    "Serious, building tension. Numbers are read clearly and slowly. 'Rare earths.' and 'A truce.' are quiet.",
    "Steady and weighty, like a banker telling the truth. 'Money.' stands alone after a pause. The tariff numbers are read slowly. 'And China?' is a quiet question. 'Factories cannot be built in one.' is slow and final.",
    "Low and careful, honest about what is known. 'Ready does not mean go.' is slow and deliberate. 'Up twenty-two percent.' is flat and heavy.",
    "Measured, like laying two plans side by side on a table. 'China wrote it down.' is short and firm. 'It is in its spending.' is quiet. The three short lines after it are clipped, like items on a list. The last sentence is slow and ominous.",
    "Grave and steady, like setting pieces on a board. 'Not a plan.' then 'A collision.' are slow and quiet, with a pause between them.",
    "Calm, warm and practical, like good advice from a friend. 'One.', 'Two.' and 'Three.' are each followed by a clear pause.",
    "Reflective, then soft and ominous at the very end. 'And our chip?' is a quiet question. 'This is Untold.' is quiet and slow.",
]
PART = []
_p = 0
for _b in S.BEATS:
    if _b.get('ch'): _p += 1
    PART.append(_p)
def mood_for(i): return MOODS[min(PART[i], len(MOODS) - 1)]

def chunks(maxw=300):
    out, cur, w = [], [], 0
    for i, b in enumerate(S.BEATS):
        if not b['say']: continue
        n = len(b['say'].split())
        if cur and (w + n > maxw or (b.get('ch') and w > 120) or PART[i] != PART[cur[0]] and w > 200): out.append(cur); cur, w = [], 0
        cur.append(i); w += n
    if cur: out.append(cur)
    return out

def tts(text, path):
    for k in range(4):
        r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                          headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'].strip()},
                          json={'contents': [{'parts': [{'text': text}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
                                'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': VOICE}}}}}, timeout=600)
        if r.status_code == 200:
            part = r.json()['candidates'][0]['content']['parts'][0]['inlineData']; raw = base64.b64decode(part['data'])
            if raw[:4] == b'RIFF': open(path, 'wb').write(raw)
            else:
                with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            return True
        print('tts failed', r.status_code, r.text[:400], flush=True)
        if r.status_code in (400, 401, 403): raise SystemExit('tts: key or request problem')
        time.sleep(40 if r.status_code == 429 else 15)
    return False

def norm(t): return re.sub(r"[^a-z0-9]", '', t.lower().replace('\u2019', "'"))
NUMW = {}

def main():
    cache = {}
    r = requests.get(f'https://github.com/{REPO}/releases/download/{EP}/voice_chunks.tar', timeout=120)
    if r.status_code == 200 and not os.environ.get('NEW_VOICE'):
        with tarfile.open(fileobj=io.BytesIO(r.content)) as t: t.extractall(OUT)
    from faster_whisper import WhisperModel
    wm = WhisperModel('base.en', device='cpu', compute_type='int8')
    info, made = {}, 0
    for ci, ids in enumerate(chunks()):
        key = '|'.join(S.BEATS[i]['say'] for i in ids)
        cp = os.path.join(OUT, f'chunk{ci:02d}.wav'); hp = cp + '.txt'
        if not (os.path.exists(cp) and os.path.exists(hp) and open(hp).read() == key):
            parts = sorted(set(PART[i] for i in ids)); md = ' Then: '.join(MOODS[min(p, len(MOODS) - 1)] for p in parts)
            text = BASE + md + " Those were director's notes: never read them aloud. Read aloud only the script below, word for word, starting from its first word.\n\nSCRIPT:\n\n" + "\n\n".join(S.BEATS[i]['say'] for i in ids)
            if made: time.sleep(25)
            print('chunk', ci, len(key.split()), 'words', flush=True)
            if not tts(text, cp): raise SystemExit('tts quota or error, stopping; finished chunks are kept')
            open(hp, 'w').write(key); made += 1
        a, sr = sf.read(cp); a = a if a.ndim == 1 else a.mean(1)
        a16 = np.interp(np.arange(int(len(a) * 16000 / sr)) * sr / 16000, np.arange(len(a)), a).astype(np.float32)
        segs, _ = wm.transcribe(a16, word_timestamps=True, language='en')
        hw = [(norm(w.word), w.start, w.end) for sg in segs for w in sg.words]; hw = [x for x in hw if x[0]]
        sw, owner = [], []
        for i in ids:
            for t in S.BEATS[i]['say'].split():
                if norm(t): sw.append(norm(t)); owner.append(i)
        sm = difflib.SequenceMatcher(None, [x[0] for x in hw], sw, autojunk=False)
        span = {}
        for blk in sm.get_matching_blocks():
            for j in range(blk.size):
                i = owner[blk.b + j]; s, e = hw[blk.a + j][1], hw[blk.a + j][2]
                sp = span.setdefault(i, [s, e]); sp[0] = min(sp[0], s); sp[1] = max(sp[1], e)
        print('chunk', ci, 'matched', sum(b.size for b in sm.get_matching_blocks()), 'of', len(sw), flush=True)
        # beats whisper missed: place them in the gap between their neighbours
        for k, i in enumerate(ids):
            if i not in span:
                prev = max([span[j][1] for j in ids[:k] if j in span] or [0]); nxt = min([span[j][0] for j in ids[k + 1:] if j in span] or [len(a) / sr])
                span[i] = [prev + 0.05, max(prev + 0.3, nxt - 0.05)]; print('  guessed beat', i)
        # cut between beats at the quietest moment between one beat's last word and the next beat's first word
        hop = int(0.01 * sr); env = np.sqrt(np.convolve(a ** 2, np.ones(hop * 3) / (hop * 3), 'same'))[::hop]
        def quiet(lo, hi):
            lo, hi = max(0.0, lo), min(len(a) / sr, hi)
            if hi <= lo + 0.02: return (lo + hi) / 2
            i0, i1 = int(lo * 100), max(int(lo * 100) + 1, int(hi * 100)); j = int(np.argmin(env[i0:i1])); return (i0 + j) / 100
        cuts = [quiet(span[ids[0]][0] - 0.6, span[ids[0]][0] - 0.02)]
        for k in range(len(ids) - 1):
            e0, s1 = span[ids[k]][1], span[ids[k + 1]][0]
            cuts.append(quiet(min(e0, s1) - 0.05, max(e0, s1) + 0.15))
        cuts.append(quiet(span[ids[-1]][1] + 0.05, span[ids[-1]][1] + 0.9))
        for k, i in enumerate(ids):
            s, e = cuts[k], cuts[k + 1]
            seg = a[int(s * sr):int(e * sr)]
            f = np.minimum(1, np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (0.012 * sr)); seg = seg * f
            sf.write(os.path.join(OUT, f'b{i:03d}.wav'), seg, sr)
            info[i] = dict(dur=len(seg) / sr, chunk=ci, words=[span[i][0] - s, span[i][1] - s])
    json.dump({'sr': 24000, 'beats': info}, open(os.path.join(OUT, 'beats.json'), 'w'), indent=1)
    print('total speech', round(sum(v['dur'] for v in info.values()) / 60, 2), 'min')

if __name__ == '__main__': main()
