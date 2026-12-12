import json,numpy as np,sys
sys.path.insert(0,'/home/user/louloup-assets/outils/lipsync')
from lipsync import enveloppe
e=enveloppe('/home/user/sep/955717e8/chanson/vocals.wav',8.0,18.0)
a=np.array(json.load(open('/home/user/louloup-assets/comptines/louloup-bouches/ouverture_v2.json'))['aire_bouche'],float)
for f in sys.argv[1:]:
    p=np.array(json.load(open(f))['positions_kling']); o=np.interp(p,np.arange(241),a)
    n=min(len(o),len(e)); r=[np.corrcoef(o[:n-k],e[k:n])[0,1] for k in range(0,4)]
    print(f.split('/')[-1],'corr voix (décalage 0..3 img)',np.round(r,2))
