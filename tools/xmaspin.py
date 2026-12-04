
import io, math, random, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
RAW='https://raw.githubusercontent.com/webhorse-studio/ninthkart-pins/main/'
def _get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'x'})).read()
def F(n,s): return ImageFont.truetype(n,s)
PAL={'green':((14,58,43),(28,96,70)),'cranberry':((120,18,40),(176,36,62)),'navy':((16,28,58),(36,60,110))}
def _bg(W,H,pal,seed=1):
    a,b=PAL[pal]; im=Image.new('RGB',(W,H),a); px=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; px.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3)))
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay); r=random.Random(seed)
    for _ in range(26):
        x,y,s=r.randint(0,W),r.randint(0,H),r.randint(14,60); d.ellipse([x-s,y-s,x+s,y+s],fill=(255,230,170,r.randint(18,48)))
    lay=lay.filter(ImageFilter.GaussianBlur(6)); im=Image.alpha_composite(im.convert('RGBA'),lay)
    sn=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sn)
    for _ in range(150):
        x,y,s=r.randint(0,W),r.randint(0,H),r.randint(2,6); d.ellipse([x-s,y-s,x+s,y+s],fill=(255,255,255,r.randint(110,220)))
    return Image.alpha_composite(im,sn)
def _card(page,w,angle):
    p=page.convert('RGBA'); h=int(p.height*w/p.width); p=p.resize((w,h),Image.LANCZOS)
    pad=Image.new('RGBA',(w+16,h+16),(255,255,255,255)); pad.paste(p,(8,8))
    sh=Image.new('RGBA',(w+120,h+120),(0,0,0,0)); sh.paste((0,0,0,150),(60,76,60+w+16,76+h+16)); sh=sh.filter(ImageFilter.GaussianBlur(20))
    sh.alpha_composite(pad,(52,52)) if False else None
    out=Image.new('RGBA',sh.size,(0,0,0,0)); out.alpha_composite(sh); out.alpha_composite(pad,(52,52))
    return out.rotate(angle,expand=True,resample=Image.BICUBIC)
def _burst(d,cx,cy,R,r,pts,fill,outline):
    poly=[]
    for i in range(pts*2):
        rad=R if i%2==0 else r; a=math.pi*i/pts-math.pi/2; poly.append((cx+rad*math.cos(a),cy+rad*math.sin(a)))
    d.polygon(poly,fill=fill,outline=outline)
def _center(d,txt,font,cx,y,fill,stroke=0,sf=None):
    w=d.textlength(txt,font=font); d.text((cx-w/2,y),txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=sf)
def offer_pin(pages,hook,kicker,pct,old,new,ends,cta='Instant download',pal='green',seed=1,badge_word='OFF'):
    W,H=1000,1500; im=_bg(W,H,pal,seed); d=ImageDraw.Draw(im)
    _center(d,kicker,F('Pacifico.ttf',54),W/2,70,(255,214,120))
    lines=hook.split('\n'); y=140
    for ln in lines:
        _center(d,ln,F('LilitaOne.ttf',118),W/2,y,(255,255,255),stroke=0); y+=122
    imgs=[Image.open(io.BytesIO(_get(RAW+p))) for p in pages]
    spec=[(-9,60,560,520),(8,540,560,470),(0,300,640,560)] if len(imgs)>=3 else [(-6,120,600,520),(7,420,600,520)]
    order=[0,1,2][:len(imgs)]
    for i in order:
        ang,x,wd,ypos=spec[i] if len(imgs)>=3 else spec[i]
        c=_card(imgs[i],wd,ang); im.alpha_composite(c,(int(x- (c.width-wd)/2 if len(imgs)<3 else (x-c.width/2+wd/2 if i==2 else x)),ypos))
    d=ImageDraw.Draw(im)
    _burst(d,800,610,175,148,18,(200,30,60),(255,255,255))
    d.ellipse([800-132,610-132,800+132,610+132],outline=(255,255,255),width=4)
    _center(d,str(pct)+'%',F('LilitaOne.ttf',112),800,538,(255,255,255))
    _center(d,badge_word,F('LilitaOne.ttf',66),800,642,(255,225,140))
    band=Image.new('RGBA',(W,230),(0,0,0,0)); bd=ImageDraw.Draw(band); bd.rounded_rectangle([40,0,W-40,230],radius=40,fill=(255,248,235,255))
    im.alpha_composite(band,(0,1190)); d=ImageDraw.Draw(im)
    f1=F('LilitaOne.ttf',86); f2=F('PoppinsSB.ttf',44)
    t_old=old; t_new=new; wo=d.textlength(t_old,font=F('PoppinsB.ttf',56)); wn=d.textlength(t_new,font=f1)
    total=wo+40+wn; x0=W/2-total/2
    d.text((x0,1215),t_old,font=F('PoppinsB.ttf',56),fill=(150,140,130)); d.line([(x0,1245),(x0+wo,1245)],fill=(176,36,62),width=6)
    d.text((x0+wo+40,1198),t_new,font=f1,fill=(176,36,62))
    _center(d,'Sale ends '+ends+'  ·  '+cta,F('PoppinsSB.ttf',40),W/2,1320,(30,70,52))
    _center(d,'Print at home tonight',F('Pacifico.ttf',40),W/2,1372,(120,90,60))
    return im.convert('RGB')
