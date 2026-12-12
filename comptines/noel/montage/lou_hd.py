# Louloup net (LECONS) : x4 Real-ESRGAN animevideov3 puis détourage sur l'image agrandie -> 1574x905 (couleur + alpha)
# Usage : python3 lou_hd.py <dossier clips> <dossier sortie> clip1 clip2 ...
import torch, torch.nn as nn, torch.nn.functional as Fn, cv2, numpy as np, sys, subprocess, os
class SRVGG(nn.Module):
    def __init__(s, nf=64, nc=16, up=4):
        super().__init__(); s.up=up; b=[nn.Conv2d(3,nf,3,1,1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf,nf,3,1,1), nn.PReLU(nf)]
        b += [nn.Conv2d(nf,3*up*up,3,1,1), nn.PixelShuffle(up)]; s.body=nn.ModuleList(b)
    def forward(s,x):
        o=x
        for m in s.body: o=m(o)
        return o+Fn.interpolate(x,scale_factor=s.up,mode='nearest')
m=SRVGG(); sd=torch.load('/home/user/esrgan/animev3.pth',map_location='cpu'); sd=sd.get('params',sd); m.load_state_dict(sd); m.eval()
torch.set_num_threads(int(os.environ.get('NT','2')))
LW, LH = 1574, 905
def key4(f):
    f=f.astype(np.int32); b,g,r=f[...,0],f[...,1],f[...,2]
    key=(g>140)&(g>r+50)&(g>b+50)
    spill=(g>r)&(g>b)&~key
    f[...,1]=np.where(spill,np.maximum(r,b),g)
    bord=(cv2.dilate(key.astype(np.uint8),np.ones((13,13),np.uint8))>0)&~key
    f[...,1]=np.where(bord&(f[...,1]>(r+b)//2),(r+b)//2,f[...,1])
    a=cv2.erode(np.where(key,0,255).astype(np.uint8),np.ones((5,5),np.uint8))
    a=cv2.GaussianBlur(a,(5,5),0)
    return cv2.resize(f.astype(np.uint8),(LW,LH),interpolation=cv2.INTER_AREA), cv2.resize(a,(LW,LH),interpolation=cv2.INTER_AREA)
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for c in sys.argv[3:]:
    cap=cv2.VideoCapture(f'{src}/{c}.mp4'); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(f)
    enc=lambda p,fmt,pix: subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt',fmt,'-s',f'{LW}x{LH}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt',pix,p],stdin=subprocess.PIPE)
    fc=enc(f'{dst}/{c}.mp4','bgr24','yuv444p'); fa=enc(f'{dst}/{c}_alpha.mp4','gray','gray')
    with torch.no_grad():
        for f in fr:
            x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1).float()[None]/255
            y=(m(x).clamp(0,1)[0].permute(1,2,0).numpy()[:,:,::-1]*255+0.5).astype(np.uint8)
            col,al=key4(y); fc.stdin.write(col.tobytes()); fa.stdin.write(al.tobytes())
    for p in (fc,fa): p.stdin.close(); p.wait()
    print('ok',c,len(fr),flush=True)
