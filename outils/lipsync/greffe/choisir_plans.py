"""Choisit, pour chaque plan chanté (S:A…), le morceau de clip (corps) où la greffe est possible sur TOUTES les images
(repères fiables, nez stable) et où la bouche d'origine est fermée. V3, 3 déc."""
import json, numpy as np, sys
sys.path.insert(0, '/home/user/work_mer/scripts')
lib = json.load(open('biblio.json')); L = {(l['clip'], l['i']): l for l in lib}
def okr(l): return l and l.get('yeux') and 32 < l['d'] < 42 and abs(l['ang']) < 14 and 0.45 < l['pitch'] < 0.72
def greffable(clip, i):
    lt = L.get((clip, i))
    if not lt or not lt['ok']: return False
    if not any(okr(L.get((clip, j))) and L[(clip, j)]['ok'] for j in range(i - 14, i + 15)): return False
    vn = [L.get((clip, j)) for j in (i - 2, i - 1, i + 1, i + 2)]; vn = [v['nez'] for v in vn if v and v['ok']]
    return not (vn and np.hypot(*(np.array(lt['nez']) - np.median(vn, 0))) > 6)
def own(clip, i):
    lt = L.get((clip, i)); return float(np.clip((lt.get('rouge', 40) - 40) / 180, 0, 1)) if lt and lt['ok'] else 1.0
import render_chanson as RC
SORTIE = sys.argv[1] if len(sys.argv) > 1 else 'plans_v4.json'
FORCE = {'A': ('1_attente_coucou', 55, 60)}   # « ici Louloup ! » : il fait coucou
plans = [(k[2:], a, b) for a, b, k in RC.T_BRUT if k.startswith('S:') and len(k) == 3]
CL = {'1_attente_coucou': 0, '2_montre': 0, '6_danse_marche': 0, '7_parle_ecoute': 0, '5_chante': 3}
G = {c: [greffable(c, i) for i in range(121)] for c in CL}
O = {c: [own(c, i) for i in range(121)] for c in CL}
for c in CL: print(c, 'greffables', sum(G[c]))
choix = {}; usage = {}
for nom, a, b in plans:
    n = int(round((b - a) * 24)) + 1; best = None
    for c in CL:
        if nom in FORCE and c != FORCE[nom][0]: continue
        for st in range(0, 121 - n):
            if nom in FORCE and not (FORCE[nom][1] <= st <= FORCE[nom][2]): continue
            if not all(G[c][st:st + n]): continue
            sc = sum(O[c][st:st + n]) / n * 10 + CL[c] + 2 * usage.get(c, 0)
            # éviter de reprendre le même morceau que le plan précédent
            if choix and list(choix.values())[-1][0] == c: sc += 3
            if best is None or sc < best[0]: best = (sc, c, st)
    if best is None: print('AUCUN corps entièrement greffable pour', nom, n); continue
    choix[nom] = [best[1], best[2]]; usage[best[1]] = usage.get(best[1], 0) + 1
    print(nom, round(a, 2), n, best)
json.dump(choix, open(SORTIE, 'w'))
