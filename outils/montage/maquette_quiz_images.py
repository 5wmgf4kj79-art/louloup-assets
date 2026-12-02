import sys, numpy as np
sys.path.insert(0, '/home/user/louloup-assets/outils/differences')
from gfx import *
from PIL import ImageFilter
R='/home/user/louloup-assets/comptines/espace'; S=sys.argv[1]; W,H=1080,1920
def P(n): return Image.open(f'{R}/detoures/{n}.png').convert('RGBA')
def fit(im,w,h):
    bb=im.getbbox(); im=im.crop(bb); s=min(w/im.width,h/im.height); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
d0=Image.open(f'{R}/depot/decor_espace.png').convert('RGB'); d0=d0.resize((int(d0.width*H/d0.height),H)); x0=(d0.width-W)//2
BG=Image.blend(d0.crop((x0,0,x0+W,H)).filter(ImageFilter.GaussianBlur(6)),Image.new('RGB',(W,H),(10,20,60)),0.3).convert('RGBA')
a=np.asarray(Image.open(f'{R}/depot/louloup.png').convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
key=(g>150)&(g>r+60)&(g>b+60); a[...,1]=np.minimum(g,np.maximum(r,b)+8)
LOU=Image.fromarray(np.dstack([a,np.where(key,0,255)]).astype(np.uint8)); LOU=fit(LOU,700,760)
def card(content,state,cw=310,ch=300):
    c=Image.new('RGBA',(cw,ch),(0,0,0,0)); d=ImageDraw.Draw(c); d.rounded_rectangle((0,0,cw-1,ch-1),44,fill='white',outline=BLEU,width=6)
    c.alpha_composite(content,((cw-content.width)//2,(ch-content.height)//2))
    if state=='ok':
        d=ImageDraw.Draw(c); d.rounded_rectangle((0,0,cw-1,ch-1),44,outline='#3CC85A',width=18)
        d.ellipse((cw-92,-6,cw+4,90),fill='#3CC85A',outline='white',width=6); d.line([(cw-68,44),(cw-50,62),(cw-16,24)],fill='white',width=13,joint='curve')
        c=c.resize((int(cw*1.08),int(ch*1.08)),Image.LANCZOS)
    if state=='no':
        al=c.getchannel('A'); c=Image.eval(c.convert('RGB'),lambda v:int(v*0.4)).convert('RGBA'); c.putalpha(al)
    return c
def rapide():
    im=Image.new('RGBA',(260,260),(0,0,0,0)); f=fit(P('1_fusee'),200,200).rotate(-30,expand=True,resample=Image.BICUBIC); f=fit(f,200,220)
    d=ImageDraw.Draw(im)
    for k,(y,l) in enumerate([(150,90),(185,120),(220,80)]): d.line([(10,y),(10+l,y-40)],fill='#F5A623',width=12)
    im.alpha_composite(f,(55,10)); return im
def endormie():
    im=Image.new('RGBA',(260,260),(0,0,0,0)); f=fit(P('1_fusee'),200,200).rotate(60,expand=True,resample=Image.BICUBIC); f=fit(f,230,150)
    im.alpha_composite(f,(10,95)); d=ImageDraw.Draw(im)
    for k,(x,y,s) in enumerate([(150,70,44),(190,40,56),(228,8,66)]): d.text((x,y),'z',font=font(s),fill=BLEU)
    return im
def speaker(d,cx,cy):
    d.ellipse((cx-60,cy-60,cx+60,cy+60),fill='white',outline=BLEU,width=7)
    d.polygon([(cx-30,cy-14),(cx-12,cy-14),(cx+10,cy-34),(cx+10,cy+34),(cx-12,cy+14),(cx-30,cy+14)],fill=BLEU)
    for rr in (22,38): d.arc((cx-rr+4,cy-rr,cx+rr+4,cy+rr),-50,50,fill=BLEU,width=6)
def screen(q,cards,good,reveal,son=False):
    im=BG.copy(); d=ImageDraw.Draw(im)
    txt(d,(W//2,130),'Le quiz de Louloup',88)
    txt(d,(W//2,280),q,76,fill='white')
    if son: speaker(d,W//2,420)
    n=len(cards); xs=[W//2+(k-(n-1)/2)*(500 if n==2 else 345) for k in range(n)]
    for k,c in enumerate(cards):
        st=None if not reveal else ('ok' if k==good else 'no')
        cw,ch=(460,420) if n==2 else (320,340); cc=fit(c,cw-50,ch-50); cd=card(cc,st,cw,ch); im.alpha_composite(cd,(int(xs[k]-cd.width/2),740-cd.height//2))
    if not reveal:
        d.ellipse((W//2-62,1010-62,W//2+62,1010+62),fill='white',outline=BLEU,width=8); d.text((W//2,1010),'3',font=font(88),fill=ROUGE,anchor='mm')
    im.alpha_composite(LOU,((W-LOU.width)//2,H-LOU.height-20))
    return im.convert('RGB')
pp=lambda n:fit(P(n),250,240)
A=[pp('5_robot'),pp('2_lune'),pp('6_saturne')]
screen('Qui fait « Ron pchhh » ?',A,1,False,son=True).save(f'{S}/quiz_1_son.jpg',quality=92)
screen('Qui fait « Ron pchhh » ?',A,1,True,son=True).save(f'{S}/quiz_2_son_reponse.jpg',quality=92)
B=[rapide(),endormie()]
screen('Comment est la fusée ?',B,0,False).save(f'{S}/quiz_3_image.jpg',quality=92)
screen('Comment est la fusée ?',B,0,True).save(f'{S}/quiz_4_image_reponse.jpg',quality=92)
