#!/usr/bin/env python3
"""Repère les règles et mots périmés (audit du 24 déc. 2026). Ne modifie rien.

  python3 outils/regles/verifier_regles.py            règles + tous les kits à venir
  python3 outils/regles/verifier_regles.py meteo      règles + un seul kit
  python3 outils/regles/verifier_regles.py --ignores  montre aussi les phrases ignorées (pour contrôler le script)
  python3 outils/regles/verifier_regles.py --textes TEXTES_YOUTUBE.md     hashtags et textes d'une semaine

Code de sortie : 0 = rien à corriger, 1 = au moins un problème.
Pas lus : l'historique (LECONS.md, historique/, journal de MEMOIRE.md) et les semaines TERMINÉES.
Limite : une phrase qui INTERDIT (« jamais », « aucun »…) est ignorée. Le script cherche des mots connus,
il ne comprend pas le sens : une contradiction écrite avec d'autres mots lui échappe.
"""
import difflib, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
INTERDIT = re.compile(r"\b(jamais|aucune?|plus de|plus aucune?|pas de|sans|ni|interdite?s?|refusée?s?|au lieu|remplace|dépassée?s?|ancienn?e?s?|devient)\b", re.I)

# (motif, explication) cherchés dans les fichiers de règles
REGLES = [
    (r"\b3\s*[,\-…]\s*2\s*[,\-…]\s*1\b|5\s*[,\-]\s*4\s*[,\-]\s*3", "compte à rebours dans la chanson (règle 9)"),
    (r"\bonomatop|\bcris?\b|bruitages?\b|vrais? bruits?|haut-parleur", "cri ou bruit (règle 10)"),
    (r"qui fait (« ?|…)|comment est ?…", "ancienne question de quiz (règle 25)"),
    (r"\b(11|onze) (vidéos|publications|miniatures)|3 vidéos \+ 8 Shorts|les 11 soient", "15 publications (règle 1)"),
    (r"défilé", "défilé des 8 : remplacé par la danse (règle 22)"),
    (r"livre quand même|livrer quand même", "vidéo avec défaut bloquée (règle 5)"),
    (r"(\ble|du) lundi,? (préparer|rappel)|\(lundi\)|contrôle du (soir|vendredi)|rappel du lundi", "rappel supprimé"),
    (r"pas besoin d'Ivan", "2 essais puis prévenir Ivan (règle 5)"),
    (r"maison qui fait du bruit", "« La maison rigolote »"),
    (r"(relis|lis)[^.\n]{0,12}`?LECONS\.md", "les règles sont dans REGLES.md"),
    (r"2 Shorts du même jour ?= ?couleurs", "toutes les miniatures du jour (règle 31)"),
    (r"danse[^.\n|]{0,40}(là où|quand) la synchro est faible", "Louloup ne danse pas pendant la voix (règle 15)"),
    (r"zoom ?×1,8", "gros zoom (règle 18)"),
]
ONOMATOPEES = r"\b(plic|ploc|fiou+|grr+|zip zip|badaboum|chh+|tadaa+|crunch|splotch|hmm+|blop|ding ?!|pff+|dring|vrr+|pfui+|glou glou|griii+nc|tut tut|zzz+|miam miam|roaa+r|miaou|ouaf|boing|zoum|couic|chut chut)"
KIT = [
    (r"3\s*,\s*2\s*,\s*1|5\s*,\s*4\s*,\s*3\s*,\s*2", "compte à rebours (règle 9)"),
    (ONOMATOPEES, "cri ou bruit (règle 10)"),
    (r"comment est |qui fait «|que fait ", "ancienne question de quiz (règle 25)"),
    (r"grand tes oreilles", "« Ouvre grand tes yeux »"),
    (r"dernière question|et la dernière|alors maintenant", "Short pas indépendant (règle 27)"),
    (r"holding a|holding an", "objet tenu en main (règle 19)"),
    (r"maison qui fait du bruit", "« La maison rigolote »"),
    (r"le soir même", "contrôle du soir supprimé"),
    (r"upload/main", "Ivan envoie dans la conversation (règle 3)"),
    (r"louloup", None),  # traité à part : « Louloup » dans un texte chanté ou dit
]
HASHTAGS = ["quisecache", "3differences", "louloup", "shorts", "comptine", "comptines", "pourenfants", "enfants", "maternelle",
            "quiz", "quizenfants", "jeu", "jeuenfants", "jeupourenfants", "chansonpourenfants", "chanson", "noel", "nouvelan", "montagne", "meteo", "cuisine",
            "maison", "sousLamer".lower(), "superheros", "eveil", "apprendre", "jeux", "ombres", "devinette", "bonneannee"]
pb = []
IGNORES = []

def note(f, n, quoi, txt=""):
    pb.append(f"  {Path(f)}:{n}  {quoi}" + (f"\n      > {txt.strip()[:130]}" if txt else ""))

def regles():
    fs = [R / f for f in ("CLAUDE.md", "MEMOIRE.md", "REGLES.md", "STATUT.md", "THEMES.md", "outils/TECHNIQUE.md")]
    fs += sorted((R / ".claude/skills").glob("*/SKILL.md"))
    for f in fs:
        if not f.exists():
            note(f.relative_to(R), 0, "fichier manquant"); continue
        for n, l in enumerate(f.read_text().split("\n"), 1):
            if f.name == "MEMOIRE.md" and l.startswith("## 3. JOURNAL"): break
            for m, quoi in REGLES:
                for x in re.finditer(m, l, re.I):
                    # la phrase autour du mot : si elle interdit, c'est normal
                    a = max(l.rfind(". ", 0, x.start()), l.rfind(" ; ", 0, x.start()), l.rfind("| ", 0, x.start()), 0)
                    b = l.find(". ", x.end()); b = len(l) if b < 0 else b
                    if INTERDIT.search(l[a:b]):
                        IGNORES.append(f"  {f.relative_to(R)}:{n}  {l[max(0, x.start() - 60):x.end() + 50].strip()}")
                    else:
                        note(f.relative_to(R), n, quoi, l[max(0, x.start() - 50):x.end() + 60]); break
        if f.name == "SKILL.md" and "REGLES.md" not in f.read_text():
            note(f.relative_to(R), 1, "ne renvoie pas à REGLES.md")

def blocs(txt):
    """(ligne, texte) de chaque ligne située dans un bloc à copier."""
    dans = False
    for n, l in enumerate(txt.split("\n"), 1):
        if l.startswith("```"): dans = not dans; continue
        yield n, l, dans

def kit(t):
    d = R / "comptines" / t
    if not (d / "kit.md").exists():
        print(f"— Kit {t} : pas encore écrit"); return False
    sec = ""
    for n, l, dans in blocs((d / "kit.md").read_text()):
        if l.startswith("## "): sec = l.lower()
        for m, quoi in KIT:
            if quoi is None:
                if dans and re.match(r"^[^A-Za-z]*louloup", l, re.I) is None and re.search(r"\bLouloup\b", l) and \
                   ("voix off" in sec) : note(f"comptines/{t}/kit.md", n, "écrire « Loulou » (règle 14)", l)
                continue
            if re.search(m, l, re.I) and (dans or not INTERDIT.search(l)): note(f"comptines/{t}/kit.md", n, quoi, l)
    pf = d / "paroles.txt"
    if pf.exists():
        for n, l in enumerate(pf.read_text().split("\n"), 1):
            for m, quoi in KIT[:2]:
                if re.search(m, l, re.I): note(f"comptines/{t}/paroles.txt", n, quoi, l)
            if "Louloup" in l: note(f"comptines/{t}/paroles.txt", n, "écrire « Loulou » (règle 14)", l)
    j = json.loads((d / "theme.json").read_text()); f = f"comptines/{t}/theme.json"
    P, X = j.get("personnages", []), j.get("extras", {})
    if len(P) != 8: note(f, 1, f"{len(P)} personnages au lieu de 8")
    for suf, quoi in (("_b", "2e action (règle 21)"), ("_danse", "danse (règle 22)")):
        manque = [p for p in P if p + suf not in X]
        if manque: note(f, 1, f"{quoi} manquante pour {len(manque)} personnage(s)")
    for nom, act in [*j.get("actions", {}).items(), *((k, v[1]) for k, v in X.items())]:
        if not re.search(r"mouth closed", act, re.I): note(f, 1, f"{nom} : « bouche fermée » pas écrit (règle 40)")
        if re.search(r"laugh|giggl|yawn|sneez|(?<!never )(?<!never talks and never )\b(sings?|talks?)\b|(?<!never )opens? its mouth", act, re.I):
            note(f, 1, f"{nom} : action bouche ouverte (règle 40)", act)
    n_img = len(re.findall(r"closed-mouth smile", (d / "kit.md").read_text()))
    if n_img < len(P): note(f"comptines/{t}/kit.md", 1, f"bouche fermée écrite dans {n_img} texte(s) d'image pour {len(P)} amis (règle 40)")
    if re.search(r"holding", j.get("tenue_en", "")): note(f, 1, "objet dans la main de Louloup (règle 19)")
    Q = j.get("quiz", [])
    if len(Q) != 8: note(f, 1, f"{len(Q)} questions au lieu de 8")
    for i, q in enumerate(Q, 1):
        if q[2] not in ("couleur", "img", "combien") or len(q[1]) != 3: note(f, 1, f"question {i} : pas en 3 images (règle 25)", q[0])
        if not 0 <= q[-1] < len(q[1]) and len(q) == 5: note(f, 1, f"question {i} : bonne réponse hors des choix", q[0])
        for g in j.get("ressemblants", []):
            if len(set(g) & set(map(str, q[1]))) > 1: note(f, 1, f"question {i} : choix qui se ressemblent (règle 27)", q[0])
    if sorted(j.get("ombres_ordre", [])) != sorted(P): note(f, 1, "les ombres ne sont pas les 8 personnages")

def textes(f):
    for n, l in enumerate(Path(f).read_text().split("\n"), 1):
        for h in re.findall(r"#([^\W_][\w]*)", l):
            if h.lower() in HASHTAGS: continue
            p = difflib.get_close_matches(h.lower(), HASHTAGS, 1, 0.85)
            note(f, n, f"hashtag #{h} : faute ? (#{p[0]})" if p else f"hashtag #{h} inconnu : relire lettre par lettre")
        if re.search(r"en commentaire|commente[zr]?\b|abonne", l, re.I): note(f, n, "appel à commenter ou s'abonner (règle 32)", l)

def a_venir():
    """Thèmes de STATUT.md pas encore TERMINÉS."""
    r = []
    for l in (R / "STATUT.md").read_text().split("\n"):
        c = [x.strip() for x in l.split("|")]
        if len(c) > 7 and re.fullmatch(r"[a-z][a-z0-9-]+", c[1]) and "TERMINÉ" not in l: r.append(c[1])
    return r

def bilan(nom):
    global pb
    print(f"{'✅' if not pb else '❌'} {nom} : {len(pb)} problème(s)"); print("\n".join(pb)) if pb else None
    n, pb = len(pb), []
    return n

if __name__ == "__main__":
    a = sys.argv[1:]; tot = 0
    if a[:1] == ["--textes"]:
        textes(a[1]); tot += bilan("Textes")
    else:
        voir = "--ignores" in a; a = [x for x in a if x != "--ignores"]
        regles(); tot += bilan("Règles")
        if voir: print("Phrases ignorées car elles interdisent :\n" + "\n".join(IGNORES)); sys.exit(0)
        for t in a or a_venir():
            if kit(t) is not False: tot += bilan(f"Kit {t}")
    sys.exit(1 if tot else 0)
