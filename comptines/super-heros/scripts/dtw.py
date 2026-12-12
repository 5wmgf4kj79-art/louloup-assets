import numpy as np
op=np.load('op_chante.npy').astype(float); db=np.load('env_db.npy')
a=int(round(19.99*24)); N=int(round(23.64*24))-a
v=np.clip((db[a:a+N]+50)/25,0,1)          # voix 0..1
m=np.clip((op-490)/200,0,1)               # bouche 0..1
PRE=5; S0,S1=14,89; K0,K1=5,61            # voix 20,20 -> 22,55 s
n=K1-K0; L=S1-S0
# DP : chemin de S0 à S1 en n pas de 1 ou 2 (jamais en arrière, jamais d'arrêt)
INF=1e9; D=np.full((n+1,L+1),INF); P=np.zeros((n+1,L+1),int); D[0,0]=0
for k in range(1,n+1):
    for j in range(L+1):
        for s in (1,2):
            if j-s>=0 and D[k-1,j-s]<INF:
                c=D[k-1,j-s]+(v[K0+k]-m[S0+j])**2+0.02*(s==2)
                if c<D[k,j]: D[k,j]=c; P[k,j]=s
j=L; path=[L]
for k in range(n,0,-1): j-=P[k,j]; path.append(j)
path=path[::-1]
seq=[9+i for i in range(PRE)]+[S0+p for p in path]
post=list(range(90,90+N-len(seq)))
seq+=post; seq=[min(118,x) for x in seq]
print(len(seq),N); print(seq)
mm=m[seq]; print('corr',np.corrcoef(v,mm)[0,1])
old=[min(120,8+int(k/24*24*0.9)) for k in range(N)]; print('corr ancien',np.corrcoef(v,m[old])[0,1])
np.save('seq_fonce.npy',np.array(seq))
