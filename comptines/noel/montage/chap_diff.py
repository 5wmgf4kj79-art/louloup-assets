import sys, json; sys.path.insert(0,'/home/user/louloup-assets/outils/differences')
import render_long as RL
G=json.load(open(sys.argv[1])); tl=RL.build(G)
noms={'noel':'Le Noël magique','sous-la-mer':'Sous la mer','super-heros':'Les super-héros','espace':"Dans l'espace",'dans-la-jungle':'Dans la jungle','a-la-ferme':'À la ferme'}
starts=[e for e in tl.ev if e[0]=='game']; prev=None
for e in starts:
    m=G[e[2]]['monde']
    if m!=prev:
        t=0 if prev is None else e[1]/RL.FPS; print(f"{int(t//60)}:{int(t%60):02d} {noms[m]}"); prev=m
print('total', tl.total/RL.FPS)
