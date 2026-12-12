# Louloup : agrandissement x4 (Real-ESRGAN anime) + détourage sur l'image agrandie, puis taille d'affichage 1574x905
import torch, cv2, numpy as np, sys, subprocess
sys.argv_=sys.argv
exec(open('up.py').read().split("src,dst=")[0])   # modèle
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
for c in sys.argv_[1:]:
    cap=cv2.VideoCapture(f'../super-heros/clips/{c}.mp4'); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(f)
    enc=lambda p,fmt,pix: subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt',fmt,'-s',f'{LW}x{LH}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt',pix,p],stdin=subprocess.PIPE)
    fc=enc(f'hd/{c}.mp4','bgr24','yuv444p'); fa=enc(f'hd/{c}_alpha.mp4','gray','gray')
    with torch.no_grad():
        for f in fr:
            x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1).float()[None]/255
            y=(m(x).clamp(0,1)[0].permute(1,2,0).numpy()[:,:,::-1]*255+0.5).astype(np.uint8)
            col,al=key4(y); fc.stdin.write(col.tobytes()); fa.stdin.write(al.tobytes())
    for p in (fc,fa): p.stdin.close(); p.wait()
    print('ok',c,flush=True)
