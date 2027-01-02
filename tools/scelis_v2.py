#!/usr/bin/env python3
"""SCELIS v2 post generator: editorial formats, 4:5 for IG + 9:16 for TikTok.
python3 -I tools/scelis_v2.py <slug>   -> posts/<slug>/ig_*.jpg, tt_*.jpg, story.jpg, sheet.jpg, tt_sheet.jpg
Item (content/queue_v2.json): {slug, format, num, caption, hashtags, tiktok_hook, tiktok_text, slides:[...]}
Slide types:
 cover {photo, tag}                         clean photo, SCELIS top, 'No. NN' + tag in top corners
 photo {photo, crop:[x0,y0,x1,y1] (0..1 of 3:4 photo), label, sub}   full-bleed photo/crop, small label top-left
 split {photos:[a,b], crops?, labels:[A,B], title}                    two halves + title strip
 grid  {photo|photos, crops:[4 boxes], title}                         2x2 collage with thin cream gutters
 cream {eyebrow, t1, t2, body, big, extra}   light editorial slide (#f3ede3)
 dark  {eyebrow, t1, t2, body, big, extra}   dark editorial slide
extra: 'button' | 'sizes' | 'abc' | ''
"""
import base64,io,json,os,subprocess,sys
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=json.load(open(f'{R}/tools/fonts.json'))
FF=''.join(f"@font-face{{font-family:J;src:url(data:font/woff2;base64,{A[k]}) format('woff2');font-weight:{w}}}" for k,w in [('jo300',300),('jo400',400),('jo500',500)])+''.join(f"@font-face{{font-family:C;src:url(data:font/woff2;base64,{A[k]}) format('woff2');font-weight:{w};font-style:{st}}}" for k,w,st in [('cg400',400,'normal'),('cg500',500,'normal'),('cg400i',400,'italic'),('cg500i',500,'italic')])
HEAD=f'<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}body{{background:#000}}</style>'
CREAM_BG='#f3ede3'; INK='#24170e'; GOLD='#b0803f'; GOLD_D='#d4a95f'; CREAM='#f4e6cf'; MUTE_D='#bfae95'; MUTE_L='#6e5a45'
GRAD='background:linear-gradient(180deg,#fbe3b0 0%,#e2b46a 55%,#c08a45 100%);-webkit-background-clip:text;background-clip:text;color:transparent'
SH='text-shadow:0 2px 14px rgba(0,0,0,.65),0 0 2px rgba(0,0,0,.4)'
SERIF='font-family:C,serif'
GRAIN="<div style=\"position:absolute;inset:0;opacity:{o};mix-blend-mode:{m};background:url(&quot;data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .5 0 0 0 0 .4 0 0 0 0 .3 0 0 0 .9 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>&quot;)\"></div>"
def grain(dark): return GRAIN.format(o=.10 if dark else .16,m='screen' if dark else 'multiply')
def vign(side='left'):
    x='0%' if side=='left' else '100%'
    return f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 30% at {x} 0%,rgba(10,6,3,.55) 0%,rgba(10,6,3,0) 100%)"></div>'
def orn(gold): return f'<div style="display:flex;align-items:center;gap:18px;margin-top:40px"><span style="width:70px;height:1px;background:{gold};opacity:.7"></span><span style="width:9px;height:9px;transform:rotate(45deg);border:1px solid {gold}"></span><span style="width:70px;height:1px;background:{gold};opacity:.7"></span></div>'
_c={}
def b64(p):
    if p not in _c:
        im=Image.open(f'{R}/library/photos/{p}.jpg').convert('RGB'); b=io.BytesIO(); im.save(b,'JPEG',quality=92); _c[p]=base64.b64encode(b.getvalue()).decode()
    return _c[p]
def bg(photo,crop,W,H):
    """CSS background showing crop box (fractions of a 3:4 photo) scaled to cover WxH."""
    x0,y0,x1,y1=crop or [0,0,1,1]
    cw,ch=(x1-x0),(y1-y0)
    # scale so crop covers the box, keeping 3:4 photo aspect
    s=max(W/(cw*1080),H/(ch*1440)); pw,ph=1080*s,1440*s
    cx,cy=(x0+x1)/2*pw,(y0+y1)/2*ph
    ox=min(0,max(W-pw,W/2-cx)); oy=min(0,max(H-ph,H/2-cy))
    if not crop or crop==[0,0,1,1]: oy=min(0,max(H-ph,H/2-.44*ph))  # full photo: centre the bottle zone (cap ~.06 to base ~.82) so cap and base both stay in
    return f"background:url(data:image/jpeg;base64,{b64(photo)}) {ox:.0f}px {oy:.0f}px/{pw:.0f}px {ph:.0f}px no-repeat"
def extend(photo,W,H):
    """Whole 3:4 photo at full width; the missing height is painted in from the photo itself:
    top = the background's top edge stretched upward (never the cap), bottom = the tabletop mirrored like a
    reflection. Softened only lightly toward the far edge, seams feathered. No bars, no crop, bottle untouched."""
    from PIL import ImageFilter
    key=(photo,W,H)
    if key in _c: return _c[key]
    im=Image.open(f'{R}/library/photos/{photo}.jpg').convert('RGB').resize((W,round(W*4/3)),Image.LANCZOS)
    ph=im.height; top=(H-ph)//2; bot=H-ph-top
    can=Image.new('RGB',(W,H)); can.paste(im,(0,top))
    def soften(b,seam_at_top):
        h=b.height; out=b
        for k,rad in enumerate((3,8)):
            bl=b.filter(ImageFilter.GaussianBlur(rad)); m=Image.new('L',(1,h))
            for y in range(h):
                d=(y/h) if seam_at_top else (1-y/h)
                m.putpixel((0,y),int(255*min(1,max(0,(d-.2-k*.3)/.4))))
            out=Image.composite(bl,out,m.resize((W,h)))
        return out
    if top>0:
        strip=im.crop((0,0,W,70)).resize((W,top+70),Image.BICUBIC)      # background edge only
        t=soften(strip.crop((0,0,W,top)),False); can.paste(t,(0,0))
    if bot>0:
        b=im.crop((0,ph-bot,W,ph)).transpose(Image.FLIP_TOP_BOTTOM)     # tabletop reflection
        b=soften(b,True); can.paste(b,(0,top+ph))
    # feather: blend 24px of the photo edge over the extension seam
    for y0,up in ((top,True),(top+ph,False)):
        if (up and top>0) or (not up and bot>0):
            n=24; a=can.crop((0,y0-n,W,y0+n)).filter(ImageFilter.GaussianBlur(4)); m=Image.new('L',(1,2*n))
            for y in range(2*n): m.putpixel((0,y),int(255*(1-abs(y-n)/n)))
            can.paste(a,(0,y0-n),m.resize((W,2*n)))
    b=io.BytesIO(); can.save(b,'JPEG',quality=93); _c[key]=(base64.b64encode(b.getvalue()).decode(),top)
    return _c[key]
def fit(photo,W,H):
    if round(W*4/3)>=H: return f'<div style="position:absolute;inset:0;{bg(photo,None,W,H)}"></div>',0
    ph=round(W*4/3); top=(H-ph)//2
    if os.environ.get('SCELIS_TT')=='extend':
        data,top=extend(photo,W,H)
        return f'<div style="position:absolute;inset:0;background:url(data:image/jpeg;base64,{data}) 0 0/{W}px {H}px"></div>',top
    # editorial layout: whole photo between two dark brand bands, gold hairlines; nothing invented
    return (f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse 90% 60% at 50% 50%,#2a1c10 0%,#140e09 70%,#0e0a07 100%)"></div>{grain(True)}'
            f'<div style="position:absolute;left:0;top:{top}px;width:{W}px;height:{ph}px;{bg(photo,[0,0,1,1],W,ph)}"></div>'
            f'<div style="position:absolute;left:0;right:0;top:{top-14}px;height:1px;background:#d4a95f;opacity:.55"></div>'
            f'<div style="position:absolute;left:0;right:0;top:{top+ph+13}px;height:1px;background:#d4a95f;opacity:.55"></div>'),top
def dots(i,n,dark=True):
    off='rgba(255,255,255,.45)' if dark else 'rgba(36,23,14,.25)'; on=GOLD_D if dark else GOLD
    return ''.join(f'<span style="display:inline-block;width:{22 if k==i else 7}px;height:7px;border-radius:4px;margin:0 5px;background:{on if k==i else off}"></span>' for k in range(n))
def frame(W,H,inner,i,n,dark=True,showdots=True):
    d=f'<div style="position:absolute;bottom:{34 if H>1400 else 38}px;left:0;right:0;text-align:center">{dots(i,n,dark)}</div>' if showdots else ''
    return HEAD+f'<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;font-family:J">{inner}{d}</div>'
def chip(ml,lab,ink,gold):
    return f'<div style="flex:1;border:1px solid {gold};border-radius:18px;padding:24px 8px"><div style="{SERIF};font-weight:500;font-size:58px;line-height:1;color:{gold}">{ml}</div><div style="font-weight:400;font-size:19px;letter-spacing:.3em;padding-left:.3em;color:{ink};opacity:.7;margin-top:8px">{lab}</div></div>'
def extra_html(e,dark):
    ink=CREAM if dark else INK; gold=GOLD_D if dark else GOLD
    if e=='button': return f'<div style="margin-top:48px"><span style="display:inline-block;padding:20px 60px 20px calc(60px + .34em);border:1.5px solid {gold};border-radius:50px;font-weight:500;font-size:25px;letter-spacing:.34em;color:{ink}">SHOP NOW</span></div>'
    if e=='sizes': return f'<div style="display:flex;gap:20px;width:760px;margin-top:44px">{chip("10 ml","DISCOVER",ink,gold)}{chip("30 ml","EVERYDAY",ink,gold)}{chip("50 ml","SIGNATURE",ink,gold)}</div>'
    if e=='abc': return '<div style="display:flex;gap:28px;margin-top:50px">'+''.join(f'<div style="width:150px;height:150px;border-radius:50%;border:1.5px solid {gold};display:flex;align-items:center;justify-content:center;{SERIF};font-style:italic;font-weight:500;font-size:84px;color:{gold}">{l}</div>' for l in 'AB')+f'</div><div style="margin-top:30px;font-weight:500;font-size:20px;letter-spacing:.4em;padding-left:.4em;color:{ink};opacity:.75">COMMENT YOUR LETTER</div>'
    return ''
def text_slide(s,W,H,i,n,dark):
    ink=CREAM if dark else INK; mute=MUTE_D if dark else MUTE_L; gold=GOLD_D if dark else GOLD
    bgc='radial-gradient(ellipse 75% 45% at 50% 30%,#3a2716 0%,#1c130c 55%,#110c08 100%)' if dark else CREAM_BG
    fs=round(s.get("fs",96)*1.12)
    t2=f'<div style="{SERIF};font-style:italic;font-weight:500;font-size:{fs}px;line-height:1.02;padding:0 .08em .06em;{GRAD if dark else "color:"+gold}">{s.get("t2","")}</div>'
    big=f'<div style="{SERIF};font-style:italic;font-weight:400;font-size:220px;line-height:.9;color:{gold};opacity:.85;margin-bottom:10px">{s["big"]}</div>' if s.get('big') else ''
    tall=H>1500; ins=24 if not tall else 28
    fr=f'<div style="position:absolute;inset:{ins}px;border:1px solid {gold};opacity:.5"></div><div style="position:absolute;inset:{ins+10}px;border:1px solid {gold};opacity:.25"></div>'
    num=s.get('num','')
    top=H*0.1
    inner=f'''<div style="position:absolute;inset:0;background:{bgc}"></div>{grain(dark)}{fr}
<div style="position:absolute;top:{100 if not tall else 150}px;left:110px;right:110px;display:flex;justify-content:space-between;align-items:baseline;color:{ink}"><span style="{SERIF};font-weight:500;font-size:30px;letter-spacing:.42em">SCELIS</span><span style="{SERIF};font-style:italic;font-size:30px;color:{gold}">{num}</span></div>
<div style="position:absolute;bottom:{96 if not tall else 140}px;left:0;right:0;text-align:center;font-weight:500;font-size:17px;letter-spacing:.42em;padding-left:.42em;color:{gold}">HAND-MADE IN LOS ANGELES</div>
<div style="position:absolute;top:0;bottom:0;left:100px;right:100px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
{big}<div style="font-weight:500;font-size:21px;letter-spacing:.42em;padding-left:.42em;color:{gold}">{s.get("eyebrow","")}</div>
<div style="{SERIF};font-weight:400;font-size:{fs}px;line-height:1.02;margin-top:30px;color:{ink}">{s.get("t1","")}</div>{t2}{orn(gold)}
<div style="font-weight:300;font-size:32px;line-height:1.55;color:{mute};max-width:780px;margin-top:34px">{s.get("body","")}</div>{extra_html(s.get("extra",""),dark)}</div>'''
    return frame(W,H,inner,i,n,dark)
def cover_slide(s,W,H,i,n,item,tiktok=False):
    tag=s.get('tag',''); num=item.get('num','')
    if tiktok:
        hook=item.get('tiktok_hook','').replace('\n','<br>')
        f,top=fit(s['photo'],W,H)
        inner=f'''{f}<div style="position:absolute;left:0;right:0;top:0;height:{top+60}px;background:linear-gradient(180deg,rgba(10,6,3,.35),rgba(10,6,3,0))"></div>
<div style="position:absolute;top:0;height:{top+20}px;left:40px;right:40px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;{SH};color:#fff"><div style="font-weight:500;font-size:16px;letter-spacing:.42em;padding-left:.42em;color:#f3d79c;margin-bottom:14px">SCELIS{(' · '+num) if num else ''}</div><div style="font-weight:500;font-size:50px;line-height:1.12">{hook}</div></div>
<div style="position:absolute;bottom:0;height:{top}px;left:0;right:0;display:flex;align-items:center;justify-content:center;{SH};color:#f7ead3;font-weight:500;font-size:20px;letter-spacing:.42em;padding-left:.42em">{tag} &nbsp;→</div>'''
        return frame(W,H,inner,i,n,True,False)
    inner=f'''<div style="position:absolute;inset:0;{bg(s['photo'],[0,0,1,.9375],W,H)}"></div><div style="position:absolute;left:0;right:0;top:0;height:260px;background:linear-gradient(180deg,rgba(10,6,3,.5),rgba(10,6,3,0))"></div>
<div style="position:absolute;top:44px;left:0;right:0;text-align:center;{SH};color:#f7ead3;{SERIF};font-weight:500;font-size:56px;letter-spacing:.42em;padding-left:.42em">SCELIS</div>
<div style="position:absolute;top:62px;left:52px;{SH};color:#f3d79c;{SERIF};font-style:italic;font-size:30px">{num}</div>
<div style="position:absolute;top:68px;right:52px;{SH};color:#f7ead3;font-weight:500;font-size:18px;letter-spacing:.3em">{tag}</div>'''
    return frame(W,H,inner,i,n,True)
def photo_slide(s,W,H,i,n):
    lab=s.get('label',''); sub=s.get('sub','')
    side='right' if s.get('side')=='right' else 'left'
    if H>1500 and not s.get('crop'):
        f,top=fit(s['photo'],W,H)
        return frame(W,H,f+f'''<div style="position:absolute;top:0;height:{top+10}px;left:60px;right:60px;display:flex;flex-direction:column;justify-content:center;align-items:{'flex-end' if side=='right' else 'flex-start'};text-align:{side};{SH};color:#f7ead3">
<div style="font-weight:500;font-size:22px;letter-spacing:.34em;color:#f3d79c">{lab}</div><div style="width:60px;height:1px;background:#f3d79c;margin:14px 0;opacity:.9"></div>
<div style="{SERIF};font-style:italic;font-weight:500;font-size:52px;line-height:1.05">{sub.replace('<br>',' ')}</div></div>''',i,n,True)
    inner=f'''<div style="position:absolute;inset:0;{bg(s['photo'],s.get('crop'),W,H)}"></div>{vign(side)}
<div style="position:absolute;top:{s.get('ty',58)}px;{'right' if s.get('side')=='right' else 'left'}:50px;max-width:{s.get('mw',330)}px;{SH};color:#f7ead3;text-align:{'right' if s.get('side')=='right' else 'left'}">
<div style="font-weight:500;font-size:20px;letter-spacing:.34em;color:#f3d79c;line-height:1.5">{lab}</div>
<div style="width:60px;height:1px;background:#f3d79c;margin:14px {'0 0 auto' if side=='right' else 'auto 0 0'};opacity:.9"></div>
<div style="{SERIF};font-style:italic;font-weight:500;font-size:46px;line-height:1.08">{sub}</div></div>'''
    return frame(W,H,inner,i,n,True)
def split_slide(s,W,H,i,n):
    a,b=s['photos']; ca,cb=(s.get('crops') or [None,None])
    la,lb=s.get('labels',['A','B'])
    tall=H>1500
    strip=170 if not tall else 400
    hh=round((W//2-3)*4/3)   # whole 3:4 photos, never cropped
    strip=(H-hh)//2-(40 if not tall else 60)
    dc=[0,0,1,1]
    foot=f'<div style="position:absolute;top:{strip+hh}px;left:0;right:0;bottom:{40 if not tall else 60}px;display:flex;align-items:center;justify-content:center;color:{GOLD};font-weight:500;font-size:{24 if not tall else 28}px;letter-spacing:.34em;padding-left:.34em">COMMENT&nbsp;<span style="{SERIF};font-style:italic;font-size:{44 if not tall else 56}px;letter-spacing:0;margin:0 14px">{la}</span>&nbsp;OR&nbsp;<span style="{SERIF};font-style:italic;font-size:{44 if not tall else 56}px;letter-spacing:0;margin:0 14px">{lb}</span></div>'
    inner=f'''<div style="position:absolute;inset:0;background:{CREAM_BG}"></div>{grain(False)}
<div style="position:absolute;top:0;left:0;right:0;height:{strip}px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{INK}"><div style="font-weight:500;font-size:16px;letter-spacing:.42em;padding-left:.42em;color:{GOLD};margin-bottom:{8 if not tall else 18}px">THIS OR THAT{(' · '+s['num']) if s.get('num') else ''}</div><div style="{SERIF};font-style:italic;font-weight:500;font-size:{80 if not tall else 108}px;line-height:1">{s.get('title','')}</div></div>
<div style="position:absolute;top:{strip}px;left:0;width:{W//2-3}px;height:{hh}px;{bg(a,ca or dc,W//2-3,hh)}"></div>
<div style="position:absolute;top:{strip}px;right:0;width:{W//2-3}px;height:{hh}px;{bg(b,cb or dc,W//2-3,hh)}"></div>
<div style="position:absolute;top:{strip+30}px;left:36px;width:84px;height:84px;border-radius:50%;background:linear-gradient(160deg,#fbe3b0,#c08a45);box-shadow:0 4px 18px rgba(0,0,0,.35);color:{INK};{SERIF};font-style:italic;font-weight:500;font-size:54px;line-height:1;padding-bottom:6px;display:flex;align-items:center;justify-content:center">{la}</div>
<div style="position:absolute;top:{strip+30}px;left:{W//2+33}px;width:84px;height:84px;border-radius:50%;background:linear-gradient(160deg,#fbe3b0,#c08a45);box-shadow:0 4px 18px rgba(0,0,0,.35);color:{INK};{SERIF};font-style:italic;font-weight:500;font-size:54px;line-height:1;padding-bottom:6px;display:flex;align-items:center;justify-content:center">{lb}</div>{foot}'''
    return frame(W,H,inner,i,n,False)
def grid_slide(s,W,H,i,n):
    g=8; strip=170 if H<1500 else 300
    cw,ch=(W-g)//2,(H-strip-g)//2
    if H>1500: ch=round(cw*4/3); strip=(H-2*ch-g)//2
    photos=s.get('photos') or [s['photo']]*4
    cells=''.join(f'<div style="position:absolute;left:{(k%2)*(cw+g)}px;top:{strip+(k//2)*(ch+g)}px;width:{cw}px;height:{ch}px;{bg(photos[k],s["crops"][k],cw,ch)}"></div><div style="position:absolute;left:{(k%2)*(cw+g)+(cw-62 if k%2 else 18)}px;top:{strip+(k//2)*(ch+g)+14}px;width:44px;height:44px;border-radius:50%;background:linear-gradient(160deg,#fbe3b0,#c08a45);box-shadow:0 3px 12px rgba(0,0,0,.35);color:{INK};{SERIF};font-style:italic;font-weight:500;font-size:30px;line-height:1;padding-bottom:3px;display:flex;align-items:center;justify-content:center">{k+1}</div>' for k in range(4))
    inner=f'''<div style="position:absolute;inset:0;background:{CREAM_BG}"></div>{grain(False)}
<div style="position:absolute;top:0;left:0;right:0;height:{strip}px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{INK}"><div style="font-weight:500;font-size:16px;letter-spacing:.42em;padding-left:.42em;color:{GOLD};margin-bottom:{8 if H<1500 else 18}px">MOODBOARD · PICK 1, 2, 3 OR 4</div><div style="{SERIF};font-style:italic;font-weight:500;font-size:{68 if H<1500 else 88}px;line-height:1">{s.get('title','')}</div></div>{cells}'''
    return frame(W,H,inner,i,n,True)
def slide(s,W,H,i,n,item,tiktok=False):
    t=s['type']; s=dict(s); s.setdefault('num',item.get('num',''))
    if t=='cover': return cover_slide(s,W,H,i,n,item,tiktok)
    if t=='photo': return photo_slide(s,W,H,i,n)
    if t=='split': return split_slide(s,W,H,i,n)
    if t=='grid': return grid_slide(s,W,H,i,n)
    return text_slide(s,W,H,i,n,t=='dark')
JS='''const {chromium}=require('playwright');const [d,w,h,...ns]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.setViewportSize({width:+w,height:+h});
for(const n of ns){await p.goto('file://'+d+'/'+n+'.html');await p.waitForTimeout(200);await p.screenshot({path:d+'/'+n+'.jpg',type:'jpeg',quality:92});}
await b.close();})();'''
def render(d,w,h,names):
    js=f'{R}/tools/_render2.js'; open(js,'w').write(JS)
    env=dict(os.environ); env['NODE_PATH']=env.get('NODE_PATH','')+':/opt/npm-tools/node_modules'
    subprocess.run(['node',js,d,str(w),str(h),*names],check=True,env=env)
    for nm in names: os.remove(f'{d}/{nm}.html')
def sheet(d,names,out,w,h):
    sw=360; sh=int(sw*h/w); ims=[Image.open(f'{d}/{nm}.jpg').resize((sw,sh)) for nm in names]
    c=Image.new('RGB',(sw*len(ims)+6*(len(ims)-1),sh),'white'); [c.paste(im,(k*(sw+6),0)) for k,im in enumerate(ims)]; c.save(f'{d}/{out}',quality=85)
def build(slug):
    item={x['slug']:x for x in json.load(open(f'{R}/content/queue_v2.json'))}[slug]
    d=f'{R}/posts/{slug}'; os.makedirs(d,exist_ok=True); n=len(item['slides'])
    ig=[];tt=[]
    for k,s in enumerate(item['slides']):
        open(f'{d}/ig_{k+1}.html','w').write(slide(s,1080,1350,k,n,item)); ig.append(f'ig_{k+1}')
        open(f'{d}/tt_{k+1}.html','w').write(slide(s,1080,1920,k,n,item,tiktok=True)); tt.append(f'tt_{k+1}')
    render(d,1080,1350,ig); render(d,1080,1920,tt)
    # story = first IG slide centered on dark 9:16 with NEW POST / SHOP AT SCELIS.COM
    img=base64.b64encode(open(f'{d}/ig_1.jpg','rb').read()).decode()
    open(f'{d}/story.html','w').write(HEAD+f'''<div style="width:1080px;height:1920px;position:relative;overflow:hidden;background:#110c08;font-family:J;color:{CREAM}">
<img src="data:image/jpeg;base64,{img}" style="position:absolute;top:-120px;left:-260px;width:1600px;height:2160px;object-fit:cover;filter:blur(38px) brightness(.45) saturate(1.2)">
<div style="position:absolute;top:120px;left:0;right:0;text-align:center"><div style="font-weight:500;font-size:22px;letter-spacing:.42em;padding-left:.42em;color:{GOLD_D}">NEW ON OUR FEED</div><div style="{SERIF};font-style:italic;font-weight:500;font-size:52px;margin-top:10px;color:#f7ead3">{item.get('num','')}</div></div>
<img src="data:image/jpeg;base64,{img}" style="position:absolute;top:300px;left:90px;width:900px;height:1125px;box-shadow:0 30px 80px rgba(0,0,0,.6);outline:1px solid rgba(212,169,95,.6);outline-offset:14px">
<div style="position:absolute;bottom:90px;left:0;right:0;text-align:center"><span style="display:inline-block;padding:22px 60px 22px calc(60px + .36em);border:1.5px solid {GOLD_D};border-radius:50px;font-weight:500;font-size:28px;letter-spacing:.36em">SHOP AT SCELIS.COM</span></div></div>''')
    render(d,1080,1920,['story'])
    sheet(d,ig,'sheet.jpg',1080,1350); sheet(d,tt,'tt_sheet.jpg',1080,1920)
    used=set(s.get('photo') for s in item['slides'] if s.get('photo'))|{p for s in item['slides'] for p in s.get('photos',[])}
    json.dump({'photos':sorted(used),'ig':ig,'tt':tt},open(f'{d}/meta.json','w'))
    print(json.dumps({'slug':slug,'dir':d,'ig':ig,'tt':tt,'photos':sorted(used)}))
def next_slug():
    q=json.load(open(f'{R}/content/queue_v2.json')); done={l.split(',')[1] for l in open(f'{R}/content/log.csv').read().splitlines()[1:] if l}
    for it in q:
        if it['slug'] not in done: return it['slug']
if __name__=='__main__':
    a=sys.argv[1]; print(next_slug()) if a=='--next' else build(a)
