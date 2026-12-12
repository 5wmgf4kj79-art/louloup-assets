import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]; prompt = sys.argv[3] if len(sys.argv) > 3 else None
raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2)
segs, _ = m.transcribe(a, language='fr', word_timestamps=True, initial_prompt=prompt, vad_filter=False)
res = []
for s in segs:
    res.append(dict(start=s.start, end=s.end, text=s.text, words=[dict(w=w.word, s=round(w.start, 2), e=round(w.end, 2)) for w in s.words]))
    print(f'{s.start:7.2f} {s.end:7.2f} {s.text}', flush=True)
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
