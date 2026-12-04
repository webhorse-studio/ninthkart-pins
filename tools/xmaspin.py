
import io, math, random, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
RAW='https://raw.githubusercontent.com/webhorse-studio/ninthkart-pins/main/'
import os
FONTDIR=os.path.join(os.path.expanduser('~'),'nk','fonts'); os.makedirs(FONTDIR,exist_ok=True)
_FU={'LilitaOne.ttf':'ofl/lilitaone/LilitaOne-Regular.ttf','Pacifico.ttf':'ofl/pacifico/Pacifico-Regular.ttf','PoppinsB.ttf':'ofl/poppins/Poppins-Bold.ttf','PoppinsSB.ttf':'ofl/poppins/Poppins-SemiBold.ttf'}
def _get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'x'})).read()
def F(n,s):
    p=os.path.join(FONTDIR,n)
    if not os.path.exists(p): open(p,'wb').write(_get('https://github.com/google/fonts/raw/main/'+_FU[n]))
    return ImageFont.truetype(p,s)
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
def offer_pin(pages,hook,kicker,badge,old,new,ends,cta='Instant download',pal='green',seed=1,foot='Print at home tonight'):
    W,H=1000,1500; im=_bg(W,H,pal,seed); d=ImageDraw.Draw(im)
    _center(d,kicker,F('Pacifico.ttf',50),W/2,60,(255,214,120))
    y=130
    for ln in hook.replace('\\n','\n').split('\n'):
        _center(d,ln,F('LilitaOne.ttf',112),W/2,y,(255,255,255)); y+=116
    imgs=[Image.open(p if os.path.exists(p) else io.BytesIO(_get(p if p.startswith('http') else RAW+p))) for p in pages]
    if len(imgs)>=3:
        plan=[(imgs[0],-8,440,290,600),(imgs[1],8,440,715,600),(imgs[2],0,520,500,520)]
    elif len(imgs)==2:
        plan=[(imgs[0],-7,500,330,560),(imgs[1],6,500,675,540)]
    else:
        plan=[(imgs[0],0,560,500,520)]
    for p,ang,wd,cx,top in plan:
        c=_card(p,wd,ang); im.alpha_composite(c,(int(cx-c.width/2),top))
    d=ImageDraw.Draw(im)
    if badge:
        _burst(d,170,560,150,128,18,(200,30,60),(255,255,255))
        d.ellipse([170-112,560-112,170+112,560+112],outline=(255,255,255),width=4)
        top,bot=badge
        _center(d,top,F('LilitaOne.ttf',98 if len(top)<=3 else 72),170,500 if len(top)<=3 else 515,(255,255,255))
        _center(d,bot,F('LilitaOne.ttf',58 if len(bot)<=4 else 34),170,598 if len(bot)<=4 else 614,(255,225,140))
    band=Image.new('RGBA',(W,250),(0,0,0,0)); bd=ImageDraw.Draw(band); bd.rounded_rectangle([40,0,W-40,250],radius=44,fill=(255,248,235,255))
    im.alpha_composite(band,(0,1210)); d=ImageDraw.Draw(im)
    fn=F('LilitaOne.ttf',96)
    if old:
        fo=F('PoppinsB.ttf',54); wo=d.textlength(old,font=fo); wn=d.textlength(new,font=fn); x0=W/2-(wo+36+wn)/2
        d.text((x0,1232),old,font=fo,fill=(150,140,130)); d.line([(x0-4,1268),(x0+wo+4,1268)],fill=(176,36,62),width=6)
        d.text((x0+wo+36,1215),new,font=fn,fill=(176,36,62))
    else:
        _center(d,new,fn,W/2,1215,(176,36,62))
    line=(('Sale ends '+ends+'  |  ') if ends else '')+cta
    _center(d,line,F('PoppinsSB.ttf',36),W/2,1336,(30,70,52))
    _center(d,foot,F('Pacifico.ttf',38),W/2,1384,(120,90,60))
    return im.convert('RGB')

def fit(img,size):
    W,H=size; bgi=img.resize((W,H),Image.BICUBIC) if False else None
    sc=min(W/img.width,H/img.height); w,h=int(img.width*sc),int(img.height*sc)
    cov=max(W/img.width,H/img.height); cw,ch=int(img.width*cov)+2,int(img.height*cov)+2
    b=img.resize((cw,ch),Image.BICUBIC).crop(((cw-W)//2,(ch-H)//2,(cw-W)//2+W,(ch-H)//2+H)).filter(ImageFilter.GaussianBlur(28))
    b=Image.blend(b,Image.new('RGB',(W,H),(0,0,0)),0.18)
    b.paste(img.resize((w,h),Image.LANCZOS),((W-w)//2,(H-h)//2)); return b
def build(s):
    badge=None
    if s.get('pct'): badge=(str(s['pct'])+'%','OFF')
    elif s.get('badge'): badge=tuple(s['badge'])
    im=offer_pin(s['images'],s['hook'],s['kicker'],badge,s.get('old'),s['price'],s.get('ends'),cta=s.get('cta','Instant download'),pal=s.get('palette','green'),seed=s.get('seed',1),foot=s.get('footer','Print at home tonight'))
    r=s.get('ratio')
    if r=='4:5': im=fit(im,(1080,1350))
    elif r=='9:16': im=fit(im,(1080,1920))
    return im
