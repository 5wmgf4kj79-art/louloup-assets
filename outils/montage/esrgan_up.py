import torch, torch.nn as nn, torch.nn.functional as Fn, cv2, numpy as np, sys, time
class SRVGG(nn.Module):
    def __init__(s, nf=64, nc=16, up=4):
        super().__init__(); s.up=up; b=[nn.Conv2d(3,nf,3,1,1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf,nf,3,1,1), nn.PReLU(nf)]
        b += [nn.Conv2d(nf,3*up*up,3,1,1), nn.PixelShuffle(up)]; s.body=nn.ModuleList(b)
    def forward(s,x):
        o=x
        for m in s.body: o=m(o)
        return o+Fn.interpolate(x,scale_factor=s.up,mode='nearest')
m=SRVGG(); sd=torch.load(sys.argv[1] if False else 'animev3.pth',map_location='cpu'); sd=sd.get('params',sd)
m.load_state_dict(sd); m.eval(); torch.set_num_threads(4)
src,dst=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(src); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
h,w=fr[0].shape[:2]
ff=__import__('subprocess').Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w*4}x{h*4}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv444p',dst],stdin=__import__('subprocess').PIPE)
t=time.time()
with torch.no_grad():
    for i,f in enumerate(fr):
        x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1).float()[None]/255
        y=m(x).clamp(0,1)[0].permute(1,2,0).numpy()[:,:,::-1]
        ff.stdin.write((y*255+0.5).astype(np.uint8).tobytes())
        if i==2: print('s/img',(time.time()-t)/3,flush=True)
ff.stdin.close(); ff.wait(); print('ok',len(fr),time.time()-t)
