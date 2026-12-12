import cv2, numpy as np, sys
cap=cv2.VideoCapture(sys.argv[1]); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
op=[]
for f in fr:
    reg=f[40:200,220:420].astype(int); b,g,r=reg[...,0],reg[...,1],reg[...,2]
    dark=(r+g+b<120)
    ys,xs=np.nonzero(dark[20:130]); 
    # nez = plus grosse masse sombre : médiane
    ny=int(np.median(ys))+20; nx=int(np.median(xs))
    m=reg[ny+8:ny+45, max(nx-35,0):nx+35]; mb,mg,mr=m[...,0],m[...,1],m[...,2]
    inside=((mr>mg+50)&(mr>mb+20)&(mg<150))|((mr+mg+mb<200)&(mr>mg))
    op.append(int(inside.sum()))
np.save(sys.argv[2],np.array(op)); print(' '.join(map(str,op)))
