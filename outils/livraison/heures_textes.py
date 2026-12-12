"""Heures de publication (Ivan, 12 déc.) écrites dans TEXTES_YOUTUBE.md.

Règle : vidéo longue toujours 9 h ; un seul Short dans la journée → 13 h ;
2 Shorts → 12 h et 16 h ; 3 Shorts → 9 h, 12 h et 16 h.
Titre de section obtenu : « ## 01 · J1 (jeudi 17 déc.) · 9 h — 01_J1_Chanson_seule.mp4 ».

Usage : python3 heures_textes.py <dossier contenant TEXTES_YOUTUBE.md>
"""
import os, re, sys

TETE = re.compile(r"(?m)^## (\d\d) · (J\d) \(([^)]*)\)(?: · \d+ h)? — (\S+)\.mp4")
HEURES_SHORTS = {1: [13], 2: [12, 16], 3: [9, 12, 16]}

def heures(md):
    """{nom du fichier: heure} d'après les titres de section du .md."""
    jours = {}
    for m in TETE.finditer(md):
        jours.setdefault(m.group(2), []).append(m.group(4))
    h = {}
    for j, fichiers in jours.items():
        shorts = [f for f in fichiers if "Short" in f]
        for f in fichiers:
            if "Short" not in f:
                h[f] = 9
        if len(shorts) > 3 or (len(shorts) == 3 and len(shorts) != len(fichiers)):
            raise SystemExit(f"{j} : {fichiers} → pas de règle d'heure, demander à Ivan")
        for f, hh in zip(shorts, HEURES_SHORTS[len(shorts)]):
            h[f] = hh
    return h

def ecrire(dossier):
    p = os.path.join(dossier, "TEXTES_YOUTUBE.md")
    md = open(p, encoding="utf-8").read()
    h = heures(md)
    md = TETE.sub(lambda m: f"## {m.group(1)} · {m.group(2)} ({m.group(3)}) · {h[m.group(4)]} h — {m.group(4)}.mp4", md)
    md = re.sub(r" Shorts à 9 h\.", " Heures : vidéo longue à 9 h ; un seul Short dans la journée à 13 h ; 2 Shorts à 12 h et 16 h ; 3 Shorts à 9 h, 12 h et 16 h.", md)
    open(p, "w", encoding="utf-8").write(md)
    for m in TETE.finditer(md):
        print(m.group(0))

if __name__ == "__main__":
    ecrire(sys.argv[1])
