import sys, numpy as np, cv2
sys.path.insert(0,'/home/user/louloup-assets/outils/montage')
from chroma import key_bgr, clean_alpha
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/home/user/louloup-assets/comptines/super-heros/'; DP=R+'depot/'; OUT=R+'maquette/'
W,H=1920,1080
F='/root/.fonts/Fredoka-Bold.ttf'
def font(s): return ImageFont.truetype(F,s)
def txt(d,xy,s,size,fill='#FFD23F',anchor='mm',sw=8): d.text(xy,s,font=font(size),fill=fill,stroke_width=sw,stroke_fill='#1B3A6B',anchor=anchor)
def cut(n):
    img=cv2.imread(DP+n+'.png'); bgr,a=key_bgr(img); a=clean_alpha(a); a=cv2.GaussianBlur(a,(3,3),0)
    ys,xs=np.where(a>0.05); o=np.dstack([cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB),(a*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1]
    return Image.fromarray(o,'RGBA')
def fit_h(im,h): s=h/im.height; return im.resize((int(im.width*s),h),Image.LANCZOS)
def decor(n): return Image.open(DP+n+'.png').convert('RGB').resize((W,H),Image.LANCZOS).convert('RGBA')
def sous_titre(im,s):
    d=ImageDraw.Draw(im); d.text((W//2,H-70),s,font=font(64),fill='white',stroke_width=7,stroke_fill='#1B3A6B',anchor='mm')
def petit_titre(im): txt(ImageDraw.Draw(im),(W-40,50),'Les super-héros avec Louloup',44,anchor='rm',sw=6)
lou=cut('louloup')
# 1 chanson
im=decor('decor_chanson'); l=fit_h(lou,820); im.alpha_composite(l,((W-l.width)//2,1035-l.height)); petit_titre(im); sous_titre(im,'Fonce, fonce avec Loulou,'); im.convert('RGB').save(OUT+'1_chanson.jpg',quality=90)
# 2 couplet
im=decor('decor_chanson'); g=fit_h(cut('1_guepard'),780); im.alpha_composite(g,((W-g.width)//2,1035-g.height)); petit_titre(im); sous_titre(im,'Le guépard est rapide, il court plus vite que le vent,'); im.convert('RGB').save(OUT+'2_couplet.jpg',quality=90)
# 3 quiz
bg=Image.open(DP+'decor_chanson.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(6)); bg=Image.blend(bg,Image.new('RGB',(W,H),(10,20,60)),0.25).convert('RGBA')
d=ImageDraw.Draw(bg); txt(d,(1160,110),'Comment est le guépard ?',86)
lm=fit_h(lou,600).transpose(Image.FLIP_LEFT_RIGHT); bg.alpha_composite(lm,(60,H-lm.height-20))
card=Image.open(DP+'decor_chanson.png').convert('RGB').filter(ImageFilter.GaussianBlur(4)).resize((960,540)).convert('RGBA'); gc=fit_h(cut('1_guepard'),470); card.alpha_composite(gc,((960-gc.width)//2,540-gc.height-20))
c=card.convert('RGB').resize((480,270)); m=Image.new('L',(480,270),0); ImageDraw.Draw(m).rounded_rectangle((0,0,479,269),30,fill=255)
cf=Image.new('RGBA',(504,294),(0,0,0,0)); ImageDraw.Draw(cf).rounded_rectangle((0,0,503,293),40,fill='white'); cf.paste(c,(12,12),m); bg.alpha_composite(cf,(1200-252,250))
for x,w in [(870,'rapide'),(1530,'minuscule')]:
    cw=Image.new('RGBA',(560,190),(0,0,0,0)); dd=ImageDraw.Draw(cw); dd.rounded_rectangle((0,0,559,189),46,fill='white'); txt(dd,(280,95),w,78,fill='#1B3A6B',sw=0); bg.alpha_composite(cw,(x-280,720-95))
d=ImageDraw.Draw(bg); d.ellipse((1140,869,1272,1001),fill='white',outline='#1B3A6B',width=8); txt(d,(1206,935),'5',90,fill='#E8413C',sw=0)
bg.convert('RGB').save(OUT+'3_quiz.jpg',quality=90)
# 4 ombres
bg=Image.open(DP+'decor_ombres.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(6)); bg=Image.blend(bg,Image.new('RGB',(W,H),(10,20,60)),0.25).convert('RGBA')
CX,CY,Rr=1200,540,360; yy,xx=np.mgrid[0:H,0:W]; dist=np.sqrt((xx-CX)**2+(yy-CY)**2); a=np.clip((Rr+40-dist)/80,0,1)*0.92
lay=np.zeros((H,W,4),np.uint8); lay[...,:3]=(225,238,255); lay[...,3]=(a*255).astype(np.uint8); bg.alpha_composite(Image.fromarray(lay))
ch=cut('6_chat'); s=600/max(ch.size); ch=ch.resize((int(ch.width*s),int(ch.height*s)),Image.LANCZOS)
sil=Image.new('RGBA',ch.size,(27,36,80,255)); sil.putalpha(ch.getchannel('A')); bg.alpha_composite(sil,(CX-ch.width//2,CY-ch.height//2))
txt(ImageDraw.Draw(bg),(1200,90),'Qui se cache ?',86)
lm=fit_h(lou,600).transpose(Image.FLIP_LEFT_RIGHT); bg.alpha_composite(lm,(60,H-lm.height-20))
bg.convert('RGB').save(OUT+'4_ombres.jpg',quality=90)
# planche
pl=Image.new('RGB',(W,H+60),'white')
for i,n in enumerate(['1_chanson','2_couplet','3_quiz','4_ombres']):
    t=Image.open(OUT+n+'.jpg').resize((W//2-10,H//2-10)); pl.paste(t,((i%2)*(W//2)+5,(i//2)*(H//2+30)+5+30*(i//2==0)))
pl.save(OUT+'planche.jpg',quality=88)
