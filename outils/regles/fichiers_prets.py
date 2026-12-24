#!/usr/bin/env python3
"""Le prochain thème est-il prêt à produire ? Lecture seule, instantané.

  python3 outils/regles/fichiers_prets.py [theme]
Répond PRET ou PAS PRET (code 0 / 1) et la liste de ce qui manque.
"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]

def prochain():
    for l in (R / "STATUT.md").read_text().split("\n"):
        c = [x.strip() for x in l.split("|")]
        if len(c) > 7 and re.fullmatch(r"[a-z][a-z0-9-]+", c[1]) and "TERMINÉ" not in l: return c[1]

def en_cours(t):
    return any(re.match(rf"\|\s*{re.escape(t)}\s*\|", l) and "EN COURS" in l for l in (R / "STATUT.md").read_text().split("\n"))

t = sys.argv[1] if len(sys.argv) > 1 else prochain()
if not t: print("PAS PRET : aucun thème à produire"); sys.exit(1)
if en_cours(t): print(f"PAS PRET : {t}, production déjà EN COURS dans une autre conversation (STATUT.md), ne pas la lancer 2 fois"); sys.exit(1)
d = R / "comptines" / t; depot = d / "depot"; manque = []
if not (d / "theme.json").exists(): manque.append("kit (theme.json)"); P = []
else: P = json.loads((d / "theme.json").read_text())["personnages"]
for f in ["louloup.png", *[p + ".png" for p in P], "decor_chanson.png", "chanson.mp3", "voix_off.mp3"]:
    if not (depot / f).exists() or (depot / f).stat().st_size < 1000: manque.append(f)
print(f"{'PAS PRET' if manque else 'PRET'} : {t}" + (f"\nManque : {', '.join(manque)}" if manque else ""))
sys.exit(1 if manque else 0)
