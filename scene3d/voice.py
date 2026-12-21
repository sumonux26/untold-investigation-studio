"""3D demo narration: one Gemini TTS take (voice Alnilam) -> faster-whisper word times -> one clip per line.
Writes out/v3d_<i>.wav (each line, trimmed) and out/v3d.json. Runs on GitHub Actions."""
import os, re, json, base64, wave, time, difflib
import numpy as np, requests, soundfile as sf

LINES = [
    "Eleven forty-five in the morning. Two men walk into a jewellery store in the heart of the city.",
    "They are not here to browse. They are here for one thing.",
    "Then, in a single second, everything changes.",
    "A hammer comes down. The glass explodes.",
    "Forty seconds later, they are gone. And so is the necklace.",
    "But this was not their first time. And it would not be their last.",
]
STYLE = ("You are a male documentary narrator in a quiet studio, telling a true crime story like a film. Clear, every word easy to understand. "
         "First three paragraphs: soft, low and slow, close to the microphone, building quiet suspense. Fourth paragraph: hard, sharp and "
         "punchy, short pause after each sentence. Fifth paragraph: firm, then calmer. Last paragraph: soft, slow and ominous. "
         "Leave a clear pause between paragraphs.\n\n")
OUT = os.path.abspath('out'); os.makedirs(OUT, exist_ok=True)

def tts(path):
    for k in range(3):
        r = requests.post('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent',
                          headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'].strip()},
                          json={'contents': [{'parts': [{'text': STYLE + '\n\n'.join(LINES)}]}], 'generationConfig': {'responseModalities': ['AUDIO'],
                                'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': os.environ.get('VOICE', 'Alnilam')}}}}}, timeout=300)
        if r.status_code == 200:
            part = r.json()['candidates'][0]['content']['parts'][0]['inlineData']; raw = base64.b64decode(part['data'])
            if raw[:4] == b'RIFF': open(path, 'wb').write(raw)
            else:
                with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            print('tts ok', part.get('mimeType')); return
        print('tts failed', r.status_code, r.text[:300])
        if r.status_code == 429: break
        time.sleep(20)
    raise SystemExit('no voice')

def norm(t): return re.sub(r"[^a-z0-9]", '', t.lower())

def main():
    take = os.path.join(OUT, 'v3d_take.wav'); tts(take)
    from faster_whisper import WhisperModel
    a, sr = sf.read(take); a = a if a.ndim == 1 else a.mean(1)
    a16 = np.interp(np.arange(int(len(a) * 16000 / sr)) * sr / 16000, np.arange(len(a)), a).astype(np.float32)
    segs, _ = WhisperModel('base.en', device='cpu', compute_type='int8').transcribe(a16, word_timestamps=True, language='en')
    hw = [(norm(w.word), w.start, w.end) for sg in segs for w in sg.words]; hw = [x for x in hw if x[0]]
    sw, owner = [], []
    for li, l in enumerate(LINES):
        for t in l.split():
            if norm(t): sw.append(norm(t)); owner.append(li)
    sm = difflib.SequenceMatcher(None, [x[0] for x in hw], sw, autojunk=False)
    span = {}
    for blk in sm.get_matching_blocks():
        for j in range(blk.size):
            li = owner[blk.b + j]; s, e = hw[blk.a + j][1], hw[blk.a + j][2]
            span.setdefault(li, [s, e]); span[li][0] = min(span[li][0], s); span[li][1] = max(span[li][1], e)
    print('matched', sum(b.size for b in sm.get_matching_blocks()), 'of', len(sw))
    info = []
    for li in range(len(LINES)):
        s, e = span[li]; s = max(0, s - 0.08); e = e + 0.12
        seg = a[int(s * sr):int(e * sr)]; p = os.path.join(OUT, f'v3d_{li}.wav'); sf.write(p, seg, sr)
        info.append({'i': li, 'start': s, 'end': e, 'dur': e - s, 'text': LINES[li]})
    json.dump({'sr': sr, 'lines': info}, open(os.path.join(OUT, 'v3d.json'), 'w'), indent=1); print(json.dumps(info, indent=1))

if __name__ == '__main__': main()
