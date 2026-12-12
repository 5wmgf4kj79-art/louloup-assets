"""ZIP de livraison au PC d'Ivan : 1 ZIP « vidéos longues » + 1 ZIP « Shorts » (Ivan, 12 déc.).

Lit <dossier>/TEXTES_YOUTUBE.md (sections « ## NN · Jx (jour date) — fichier.mp4 ») et
<dossier>/*.mp4 / *.jpg (noms 01→15 dans l'ordre de publication), puis écrit 2 ZIP :
  <sortie>/Louloup_<theme>_1_videos_longues.zip  →  « Louloup <thème>/1 Vidéos longues/01_jeudi_17_dec_Chanson_seule.mp4 » …
  <sortie>/Louloup_<theme>_2_shorts.zip          →  « Louloup <thème>/2 Shorts/01_jeudi_17_dec_Short_quiz_elephant_guepard.mp4 » …
Chaque ZIP a son 00_TEXTES_YOUTUBE.txt (UTF-8 avec BOM, fins de ligne Windows) avec les nouveaux noms.

Usage : python3 zip_longues_shorts.py <dossier 2_videos_pretes> "<Thème affiché>" <slug> <dossier de sortie>
   ex. : python3 zip_longues_shorts.py ~/louloup-videos/super-heros/2_videos_pretes "super-héros" super-heros /tmp/zip
"""
import os, re, sys, unicodedata, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heures_textes import heures

ARTICLES = {"le", "la", "les", "l", "et", "du", "de", "des", "d"}

def ascii_slug(txt):
    t = unicodedata.normalize("NFD", txt)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    mots = re.findall(r"[A-Za-z0-9]+", t.replace("'", " ").replace("’", " "))
    return mots

def main(dossier, theme, slug, sortie):
    md = open(os.path.join(dossier, "TEXTES_YOUTUBE.md"), encoding="utf-8").read()
    H = heures(md)
    parts = re.split(r"(?m)^(?=## \d\d · )", md)
    secs = parts[1:]
    fin = ""
    m = re.search(r"(?m)^Pour chaque vidéo.*$", secs[-1])
    if m:
        fin = m.group(0); secs[-1] = secs[-1][:m.start()]
    longues, shorts = [], []
    for s in secs:
        h = re.match(r"## (\d\d) · J\d \(([^)]*)\)(?: · \d+ h)? — (\S+)\.mp4[^\n]*\n", s)
        num, date, fichier = h.group(1), h.group(2), h.group(3)
        corps = s[h.end():].rstrip("\n") + "\n"
        titre = re.search(r"Titre\n```\n(.*)\n```", corps).group(1)
        d = "_".join(ascii_slug(date)).lower()            # « jeudi 17 déc. » → jeudi_17_dec
        base = re.sub(r"^\d\d_J\d_", "", fichier)        # Chanson_seule, Short_quiz_1 …
        if "Short" in base:
            if "differences" in base:
                suffixe = base                            # Short_differences_1
                suffixe = suffixe.replace("Short_differences", "Short_3_differences")
            else:
                genre = "quiz" if "quiz" in base else "ombres"
                apres = re.split(r"[^\w\s'’-]+\s*", titre)[-1]   # texte après l'emoji
                mots = [w.lower() for w in ascii_slug(apres) if w.lower() not in ARTICLES]
                suffixe = f"Short_{genre}_" + "_".join(mots)
            shorts.append((fichier, d, suffixe, f"{date} à {H[fichier]} h", corps))
        else:
            longues.append((fichier, d, base, f"{date} à {H[fichier]} h", corps))
    os.makedirs(sortie, exist_ok=True)
    for rang, (liste, sous, nom_zip, quoi) in enumerate([(longues, "1 Vidéos longues", "1_videos_longues", "vidéos longues"),
                                                          (shorts, "2 Shorts", "2_shorts", "Shorts")], 1):
        racine = f"Louloup {theme}/{sous}/"
        lignes = [f"# Textes YouTube — {theme} — {quoi}", "",
                  f"{len(liste)} {quoi}, dans l'ordre de publication. Chaque vidéo a sa miniature du même nom (.jpg) juste à côté."
                  + (" Vidéo longue à 9 h." if quoi != "Shorts" else " Heures : un seul Short dans la journée à 13 h ; 2 Shorts à 12 h et 16 h ; 3 Shorts à 9 h, 12 h et 16 h."), ""]
        chemin_zip = os.path.join(sortie, f"Louloup_{slug}_{nom_zip}.zip")
        with zipfile.ZipFile(chemin_zip, "w") as z:
            for k, (fichier, d, suffixe, date, corps) in enumerate(liste, 1):
                nouveau = f"{k:02d}_{d}_{suffixe}"
                for ext in (".mp4", ".jpg"):
                    z.write(os.path.join(dossier, fichier + ext), racine + nouveau + ext, compress_type=zipfile.ZIP_STORED)
                lignes += [f"## {k:02d} · {date} — {nouveau}.mp4", corps]
                print(f"{quoi:15s} {fichier:28s} → {nouveau}")
            if fin:
                lignes.append(fin)
            txt = "\r\n".join("\n".join(lignes).split("\n")) + "\r\n"
            z.writestr(racine + "00_TEXTES_YOUTUBE.txt", "﻿" + txt, compress_type=zipfile.ZIP_DEFLATED)
        print(chemin_zip, round(os.path.getsize(chemin_zip) / 2**20, 1), "Mio")

if __name__ == "__main__":
    main(*sys.argv[1:5])
