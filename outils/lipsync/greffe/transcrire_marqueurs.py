"""Transcription mot à mot avec les VRAIES paroles en invite (section par section), sur la voix seule ET la chanson,
puis marqueurs de phrases. Sortie : mots_v2.json (format transcription_chanson_voix) + marqueurs.json"""
import numpy as np, subprocess, json, sys
from faster_whisper import WhisperModel
VOC = '/home/user/sep/955717e8/chanson/vocals.wav'; MIX = '/home/user/work_mer/chanson.mp3'
def lire(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
par = open('/home/user/louloup-assets/comptines/sous-la-mer/paroles.txt').read()
SECT = [(0.0, 21.0, "Glouglou, glouglou, ici Loulou ! Mets ton masque… 3, 2, 1… plongeon ! Nage, nage avec Loulou, le plongeur gentil et tout doux ! Les bulles dansent, la mer est belle, sous la mer, on nage avec les poissons arc-en-ciel !"),
        (19.0, 47.0, "Le poisson-clown est joyeux, il joue dans les coraux, blop blop blop, il fait des bulles dans l'eau ! La pieuvre est très habile, elle a huit grands bras, sploutch sploutch sploutch, elle jongle, regarde-la ! La baleine est géante, elle chante tout là-bas, sa chanson arrive jusqu'à toi ! Le crabe est rigolo, il marche de côté, clic clac clic, il pince pour jouer !"),
        (45.5, 58.8, "Nage, nage avec Loulou, le plongeur gentil et tout doux ! Les bulles dansent, la mer est belle, sous la mer, on nage avec les poissons arc-en-ciel !"),
        (57.0, 84.5, "La tortue est tranquille, elle nage doucement, flip flop flip, elle prend tout son temps ! La méduse est toute molle, elle danse en flottant, bloub bloub bloub, elle brille en dansant ! L'étoile de mer est câline, elle dort sur un rocher, elle fait une petite sieste d'été ! Le dauphin est joueur, il saute dans les vagues, hi hi hi, il rit et fait des blagues !"),
        (83.0, 96.5, "Tout le monde compte : 5, 4, 3, 2, 1 ! Tout le monde nage, comme un poisson ! Tout le monde fait des bulles, blop blop blop ! Et maintenant… on chante !"),
        (95.0, 113.0, "Nage, nage avec Loulou, le plongeur gentil et tout doux ! Maintenant, petit malin, réponds aux questions de Loulou, à la fin !")]
m = WhisperModel('small', device='cpu', compute_type='int8')
res = {}
for nom, p in [('voix', VOC), ('mix', MIX)]:
    a = lire(p); mots = []
    for k, (t0, t1, P) in enumerate(SECT):
        seg, _ = m.transcribe(a[int(t0 * 16000):int(t1 * 16000)], language='fr', word_timestamps=True, initial_prompt=P, vad_filter=False)
        lo = t0 + (0 if k == 0 else 1.0); hi = t1 - (0 if k == len(SECT) - 1 else 1.0)
        for s in seg:
            for w in s.words:
                c = t0 + (w.start + w.end) / 2
                if lo <= c < hi and w.word.strip() not in ('!', '…'): mots.append([round(t0 + w.start, 2), round(t0 + w.end, 2), w.word])
    res[nom] = mots
json.dump(res, open('/home/user/work_mer/ls/mots_bruts.json', 'w'), ensure_ascii=False)
for nom in res: print(nom, len(res[nom]))
