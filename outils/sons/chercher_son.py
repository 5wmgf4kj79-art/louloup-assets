"""Bruitages libres (BigSoundBank, licence libre type CC0 : usage YouTube OK, pas de crédit obligatoire).
Usage : python chercher_son.py liste "poule"            → liste les sons trouvés (numéro + titre)
        python chercher_son.py prendre 0453 poule_fachee  → télécharge dans bibliotheque/poule_fachee.mp3"""
import sys, re, html, os, subprocess, urllib.parse
BASE = 'https://bigsoundbank.com'
BIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bibliotheque')
def get(u): return subprocess.run(['curl', '-sL', '-m', '60', u], capture_output=True).stdout
def liste(q):
    s = re.sub(r'\s+', ' ', get(f'{BASE}/search?q={urllib.parse.quote(q)}').decode('utf8', 'ignore'))
    out = []
    for m in re.finditer(r"<h2[^>]*><a href='/[^']*-s(\d+)\.html'>(.*?)</a>", s):
        out.append((m.group(1), html.unescape(re.sub('<[^>]+>', '', m.group(2))).replace('\xa0', ' ').strip()))
    return out
def prendre(num, nom):
    os.makedirs(BIB, exist_ok=True); p = f'{BIB}/{nom}.mp3'
    open(p, 'wb').write(get(f'{BASE}/UPLOAD/mp3/{num}.mp3'))
    with open(f'{BIB}/SOURCES.md', 'a') as f: f.write(f'- {nom}.mp3 ← BigSoundBank n° {num} ({BASE}/UPLOAD/mp3/{num}.mp3)\n')
    return p
if __name__ == '__main__':

    if sys.argv[1] == 'liste':
        for n, t in liste(' '.join(sys.argv[2:])): print(n, t)
    elif sys.argv[1] == 'prendre': print(prendre(sys.argv[2], sys.argv[3]))

# ---- Wikimedia Commons (sons de la NOAA = domaine public, xeno-canto = CC-BY : créditer dans la description)
import json, time
UA = 'LouloupSoundTool/1.0'
def commons_api(**p):
    p.update(format='json')
    for k in range(5):
        r = subprocess.run(['curl', '-s', '-m', '60', '-A', UA, '-G', 'https://commons.wikimedia.org/w/api.php'] + sum([['--data-urlencode', f'{a}={b}'] for a, b in p.items()], []), capture_output=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(3 + 3 * k)       # limite de requêtes : on réessaie
    return {}
def commons_liste(q):
    d = commons_api(action='query', list='search', srsearch=q + ' filemime:audio', srnamespace=6, srlimit=10)
    return [x['title'] for x in d.get('query', {}).get('search', [])]
def commons_prendre(titre, nom):
    d = commons_api(action='query', titles=titre, prop='imageinfo', iiprop='url|extmetadata')
    ii = list(d['query']['pages'].values())[0]['imageinfo'][0]; lic = ii['extmetadata'].get('LicenseShortName', {}).get('value', '?')
    os.makedirs(BIB, exist_ok=True); ext = ii['url'].rsplit('.', 1)[-1]; src = f'{BIB}/_{nom}.{ext}'
    open(src, 'wb').write(subprocess.run(['curl', '-sL', '-m', '120', '-A', UA, ii['url']], capture_output=True).stdout)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, f'{BIB}/{nom}.mp3']); os.remove(src)
    with open(f'{BIB}/SOURCES.md', 'a') as f: f.write(f'- {nom}.mp3 ← Wikimedia Commons « {titre} » — licence {lic}\n')
    return f'{BIB}/{nom}.mp3', lic
if __name__ == '__main__' and sys.argv[1] == 'commons':
    for t in commons_liste(' '.join(sys.argv[2:])): print(t)
if __name__ == '__main__' and sys.argv[1] == 'commons_prendre':
    print(commons_prendre(sys.argv[2], sys.argv[3]))
