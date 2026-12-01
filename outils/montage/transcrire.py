"""Transcription mot à mot (faster-whisper small). Usage : python transcrire.py audio.mp3 sortie.json
Sortie : liste de segments {'s','e','t','w':[[début, fin, mot], ...]} (même format que comptines/espace/reference/)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)   # passer un tableau numpy : le chargement par fichier plante avec PyAV
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = m.transcribe(audio, language='fr', word_timestamps=True, vad_filter=False)
res = [{'s': s.start, 'e': s.end, 't': s.text.strip(), 'w': [[w.start, w.end, w.word] for w in s.words]} for s in segs]
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=0)
for r in res: print(f"{r['s']:.2f}-{r['e']:.2f} {r['t']}")
