import config as CFG
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F=CFG.FONT
BG=Image.open(CFG.DECOR_FOND).convert('RGB').filter(ImageFilter.GaussianBlur(6))
BG=Image.blend(BG,Image.new('RGB',BG.size,(10,20,60)),0.25).convert('RGBA')
_fc={}
_CARD_BG=Image.open(CFG.DECOR).convert('RGB').filter(ImageFilter.GaussianBlur(4))
def frame(n):
    """Image 16:9 d'un personnage pour les cartes : personnage détouré (fond vert) posé sur le décor de la chanson."""
    if n not in _fc:
        cut=Image.open(f'{CFG.CUT}/{n}.png').convert('RGBA'); bg=_CARD_BG.resize((960,540),Image.LANCZOS).convert('RGBA')
        s=min(960*0.78/cut.width,540*0.88/cut.height); c=cut.resize((int(cut.width*s),int(cut.height*s)),Image.LANCZOS)
        bg.alpha_composite(c,((960-c.width)//2,(540-c.height)//2+10)); _fc[n]=bg.convert('RGB')
    return _fc[n]
def font(s): return ImageFont.truetype(F,s)
def txt(d,xy,s,size,fill='#FFD23F',anchor='mm',sw=8):
    d.text(xy,s,font=font(size),fill=fill,stroke_width=sw,stroke_fill='#1B3A6B',anchor=anchor)
def card_img(n,w=600,h=338):
    img=frame(n).resize((w,h),Image.LANCZOS); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),36,fill=255)
    out=Image.new('RGBA',(w+24,h+24),(0,0,0,0)); ImageDraw.Draw(out).rounded_rectangle((0,0,w+23,h+23),46,fill='white'); out.paste(img,(12,12),m); return out
def fit_lines(s,maxw,maxh,size=78,mini=34):
    # Texte toujours DANS la carte : on réduit la taille, puis on passe sur 2 lignes (leçon 2 déc.)
    for sz in range(size,mini-1,-2):
        f=font(sz); words=s.split()
        if f.getlength(s)<=maxw and sz*1.05<=maxh: return [s],sz
        if len(words)>1:
            best=None
            for k in range(1,len(words)):
                a,b=' '.join(words[:k]),' '.join(words[k:]); m=max(f.getlength(a),f.getlength(b))
                if best is None or m<best[0]: best=(m,[a,b])
            if best[0]<=maxw and sz*2.2<=maxh: return best[1],sz
    return [s],mini
def card_word(s,w=560,h=190):
    out=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(out); d.rounded_rectangle((0,0,w-1,h-1),46,fill='white')
    lines,sz=fit_lines(s,w-60,h-36)
    for i,l in enumerate(lines): txt(d,(w//2,int(h//2+(i-(len(lines)-1)/2)*sz*1.08)),l,sz,fill='#1B3A6B',sw=0)
    return out
def mark(cd,state):
    if state=='ok':
        g=Image.new('RGBA',cd.size,(0,0,0,0)); d=ImageDraw.Draw(g); d.rounded_rectangle((0,0,cd.width-1,cd.height-1),46,outline='#3CC85A',width=20)
        cx,cy=cd.width-40,40; d.ellipse((cx-48,cy-48,cx+48,cy+48),fill='#3CC85A',outline='white',width=6)
        d.line([(cx-24,cy+2),(cx-6,cy+20),(cx+26,cy-18)],fill='white',width=14,joint='curve'); cd=cd.copy(); cd.alpha_composite(g); return cd
    if state=='no':
        a=cd.getchannel('A'); c=Image.eval(cd.convert('RGB'),lambda v:int(v*0.35)).convert('RGBA'); c.putalpha(a); return c
    return cd
_lc={}
def lou_frames(clip):
    if clip not in _lc:
        cap=cv2.VideoCapture(f'{CFG.CLIPS}/{CFG.CLIP_PREFIX}{clip}.mp4'); fr=[]
        while True:
            ok,f=cap.read()
            if not ok: break
            fr.append(f)
        _lc[clip]=fr
    return _lc[clip]
def lou_rgba(clip,i,h=640,mirror=True):
    f=lou_frames(clip)[i].astype(int); b,g,r=f[...,0],f[...,1],f[...,2]
    key=(g>150)&(g>r+60)&(g>b+60); spill=(g>r)&(g>b)&~key; f[...,1]=np.where(spill,np.maximum(r,b),g)
    a=cv2.GaussianBlur(np.where(key,0,255).astype(np.uint8),(3,3),0)
    im=Image.fromarray(cv2.cvtColor(f.astype(np.uint8),cv2.COLOR_BGR2RGB)).convert('RGBA'); im.putalpha(Image.fromarray(a))
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    s=h/368*1.0; return im.resize((int(640*s),h),Image.LANCZOS)
LX,LY=-170,1080-640+40   # position de Louloup (cadre 640x368 mis à l'échelle)
def screen(q,choices,mode,states=(None,None),center=None,count=None,lou=None):
    im=BG.copy(); d=ImageDraw.Draw(im)
    if q: txt(d,(1160,110),q,86)
    if lou is not None: im.alpha_composite(lou,(LX,LY))
    xs=[870,1530]
    for k,c in enumerate(choices):
        cd=card_img(c) if mode=='img' else card_word(c)
        cd=mark(cd,states[k]); y=560 if mode=='img' else 720
        im.alpha_composite(cd,(xs[k]-cd.width//2,y-cd.height//2))
    if center:
        c=card_img(center,480,270); im.alpha_composite(c,(1200-c.width//2,250))
    if count is not None:
        y=935 if mode=='img' else 935
        d.ellipse((1140,y-66,1272,y+66),fill='white',outline='#1B3A6B',width=8); txt(d,(1206,y),str(count),90,fill='#E8413C',sw=0)
    return im
