"""Inventaire complet de BigSoundBank (numéro, titre, catégories) → catalogue_bigsoundbank.json"""
import re, json, time, subprocess, html, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'catalogue_bigsoundbank.json')
def get(u): return subprocess.run(['curl', '-sL', '-m', '60', 'https://bigsoundbank.com' + u], capture_output=True).stdout.decode('utf8', 'ignore')
cats_html = get('/categories.html')
cats = sorted(set(re.findall(r'CatID=([A-Za-z]+)', cats_html)))
cat_names = {}
for c in cats:
    m = re.search(r"CatID=" + c + r"[\"'][^>]*>([^<]+)<", cats_html)
    if m: cat_names[c] = html.unescape(m.group(1)).strip()
sons = {}
for c in cats:
    page, npages = 1, 1
    while page <= npages:
        s = re.sub(r'\s+', ' ', get(f'/search?CatID={c}&page={page}'))
        m = re.search(r'Page 1 of (\d+)', s); npages = int(m.group(1)) if m else 1
        for i, t in re.findall(r"<h2[^>]*><a href='/[^']*-s(\d+)\.html'>(.*?)</a>", s):
            t = html.unescape(re.sub('<[^>]+>', '', t)).replace('\xa0', ' ').strip()
            sons.setdefault(i, {'titre': t, 'cat': []})
            if c not in sons[i]['cat']: sons[i]['cat'].append(c)
        page += 1; time.sleep(0.4)
    print(c, npages, len(sons), flush=True)
json.dump({'categories': cat_names, 'sons': sons}, open(OUT, 'w'), ensure_ascii=False, indent=0)
print('total', len(sons))
