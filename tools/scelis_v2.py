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
FF=''.join(f"@font-face{{font-family:J;src:url(data:font/woff2;base64,{A[k]}) format('woff2');font-weight:{w}}}" for k,w in [('jo300',300),('jo400',400),('jo500',500)])
HEAD=f'<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}body{{background:#000}}</style>'
CREAM_BG='#f3ede3'; INK='#24170e'; GOLD='#b0803f'; GOLD_D='#d4a95f'; CREAM='#f4e6cf'; MUTE_D='#bfae95'; MUTE_L='#6e5a45'
GRAD='background:linear-gradient(180deg,#fbe3b0 0%,#e2b46a 55%,#c08a45 100%);-webkit-background-clip:text;background-clip:text;color:transparent'
SH='text-shadow:0 2px 14px rgba(0,0,0,.65),0 0 2px rgba(0,0,0,.4)'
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
    if not crop or crop==[0,0,1,1]: oy=0  # full photo: keep the top (cap) intact, trim only the bottom
    return f"background:url(data:image/jpeg;base64,{b64(photo)}) {ox:.0f}px {oy:.0f}px/{pw:.0f}px {ph:.0f}px no-repeat"
def dots(i,n,dark=True):
    off='rgba(255,255,255,.45)' if dark else 'rgba(36,23,14,.25)'; on=GOLD_D if dark else GOLD
    return ''.join(f'<span style="display:inline-block;width:{22 if k==i else 7}px;height:7px;border-radius:4px;margin:0 5px;background:{on if k==i else off}"></span>' for k in range(n))
def frame(W,H,inner,i,n,dark=True,showdots=True):
    d=f'<div style="position:absolute;bottom:{34 if H>1400 else 38}px;left:0;right:0;text-align:center">{dots(i,n,dark)}</div>' if showdots else ''
    return HEAD+f'<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;font-family:J">{inner}{d}</div>'
def chip(ml,lab,ink,gold):
    return f'<div style="flex:1;border:1px solid {gold};border-radius:18px;padding:24px 8px"><div style="font-weight:500;font-size:46px;color:{gold}">{ml}</div><div style="font-weight:400;font-size:19px;letter-spacing:.3em;padding-left:.3em;color:{ink};opacity:.7;margin-top:8px">{lab}</div></div>'
def extra_html(e,dark):
    ink=CREAM if dark else INK; gold=GOLD_D if dark else GOLD
    if e=='button': return f'<div style="margin-top:48px"><span style="display:inline-block;padding:20px 60px 20px calc(60px + .34em);border:1.5px solid {gold};border-radius:50px;font-weight:500;font-size:25px;letter-spacing:.34em;color:{ink}">SHOP NOW</span></div>'
    if e=='sizes': return f'<div style="display:flex;gap:20px;width:760px;margin-top:44px">{chip("10 ml","DISCOVER",ink,gold)}{chip("30 ml","EVERYDAY",ink,gold)}{chip("50 ml","SIGNATURE",ink,gold)}</div>'
    if e=='abc': return ''.join(f'<div style="margin-top:{26 if k else 44}px;font-weight:400;font-size:34px;color:{ink}"><span style="color:{gold};font-weight:500;margin-right:18px">{l}</span>{t}</div>' for k,(l,t) in enumerate([("A","Comment A"),("B","Comment B")]))
    return ''
def text_slide(s,W,H,i,n,dark):
    ink=CREAM if dark else INK; mute=MUTE_D if dark else MUTE_L; gold=GOLD_D if dark else GOLD
    bgc='radial-gradient(ellipse 75% 45% at 50% 30%,#3a2716 0%,#1c130c 55%,#110c08 100%)' if dark else CREAM_BG
    t2=f'<div style="font-weight:500;font-size:{s.get("fs",96)}px;line-height:1.06;letter-spacing:-.01em;{GRAD if dark else "color:"+gold}">{s.get("t2","")}</div>'
    big=f'<div style="font-weight:300;font-size:170px;line-height:1;color:{gold};opacity:.9;margin-bottom:24px">{s["big"]}</div>' if s.get('big') else ''
    top=H*0.1
    inner=f'''<div style="position:absolute;inset:0;background:{bgc}"></div>
<div style="position:absolute;top:{64 if H<1500 else 110}px;left:70px;right:70px;display:flex;justify-content:space-between;font-weight:500;font-size:20px;letter-spacing:.38em;color:{ink}"><span>SCELIS</span><span style="color:{gold}">scelis.com</span></div>
<div style="position:absolute;top:{(110 if H<1500 else 160)}px;left:70px;right:70px;height:1px;background:{gold};opacity:.45"></div>
<div style="position:absolute;top:0;bottom:0;left:100px;right:100px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
{big}<div style="font-weight:500;font-size:21px;letter-spacing:.42em;padding-left:.42em;color:{gold}">{s.get("eyebrow","")}</div>
<div style="font-weight:300;font-size:{s.get("fs",96)}px;line-height:1.04;margin-top:34px;letter-spacing:-.01em;color:{ink}">{s.get("t1","")}</div>{t2}
<div style="font-weight:300;font-size:33px;line-height:1.5;color:{mute};max-width:800px;margin-top:38px">{s.get("body","")}</div>{extra_html(s.get("extra",""),dark)}</div>'''
    return frame(W,H,inner,i,n,dark)
def cover_slide(s,W,H,i,n,item,tiktok=False):
    tag=s.get('tag',''); num=item.get('num','')
    if tiktok:
        hook=item.get('tiktok_hook','').replace('\n','<br>')
        inner=f'''<div style="position:absolute;inset:0;{bg(s['photo'],None,W,H)}"></div>
<div style="position:absolute;top:{s.get('hook_top',58)}px;left:40px;right:40px;text-align:center;{SH};color:#fff;font-weight:500;font-size:{s.get('hook_fs',54)}px;line-height:1.12">{hook}</div>'''
        return frame(W,H,inner,i,n,True,False)
    inner=f'''<div style="position:absolute;inset:0;{bg(s['photo'],[0,0,1,.9375],W,H)}"></div>
<div style="position:absolute;top:56px;left:0;right:0;text-align:center;{SH};color:#f7ead3;font-weight:400;font-size:48px;letter-spacing:.5em;padding-left:.5em">SCELIS</div>
<div style="position:absolute;top:66px;right:52px;{SH};color:#f7ead3;font-weight:500;font-size:20px;letter-spacing:.3em">{tag}</div>'''
    return frame(W,H,inner,i,n,True)
def photo_slide(s,W,H,i,n):
    lab=s.get('label',''); sub=s.get('sub','')
    inner=f'''<div style="position:absolute;inset:0;{bg(s['photo'],s.get('crop'),W,H)}"></div>
<div style="position:absolute;top:{s.get('ty',58)}px;{'right' if s.get('side')=='right' else 'left'}:50px;max-width:{s.get('mw',330)}px;{SH};color:#f7ead3;text-align:{'right' if s.get('side')=='right' else 'left'}">
<div style="font-weight:500;font-size:20px;letter-spacing:.34em;color:#f3d79c;line-height:1.5">{lab}</div>
<div style="font-weight:400;font-size:40px;line-height:1.15;margin-top:12px">{sub}</div></div>'''
    return frame(W,H,inner,i,n,True)
def split_slide(s,W,H,i,n):
    a,b=s['photos']; ca,cb=(s.get('crops') or [None,None])
    la,lb=s.get('labels',['A','B'])
    tall=H>1500
    strip=170 if not tall else 400
    hh=H-strip if not tall else 1100
    dc=[.2,0,.8,.88] if tall else [.15,0,.85,.93]
    foot=f'<div style="position:absolute;top:{strip+hh}px;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:center;color:{GOLD};font-weight:500;font-size:30px;letter-spacing:.34em;padding-left:.34em">COMMENT {la} OR {lb}</div>' if tall else ''
    inner=f'''<div style="position:absolute;inset:0;background:{CREAM_BG}"></div>
<div style="position:absolute;top:0;left:0;right:0;height:{strip}px;display:flex;align-items:center;justify-content:center;color:{INK};font-weight:400;font-size:{60 if H<1500 else 76}px">{s.get('title','')}</div>
<div style="position:absolute;top:{strip}px;left:0;width:{W//2-3}px;height:{hh}px;{bg(a,ca or dc,W//2-3,hh)}"></div>
<div style="position:absolute;top:{strip}px;right:0;width:{W//2-3}px;height:{hh}px;{bg(b,cb or dc,W//2-3,hh)}"></div>
<div style="position:absolute;top:{strip+36}px;left:36px;width:78px;height:78px;border-radius:50%;background:{CREAM_BG};color:{INK};font-weight:500;font-size:40px;display:flex;align-items:center;justify-content:center">{la}</div>
<div style="position:absolute;top:{strip+36}px;left:{W//2+33}px;width:78px;height:78px;border-radius:50%;background:{CREAM_BG};color:{INK};font-weight:500;font-size:40px;display:flex;align-items:center;justify-content:center">{lb}</div>{foot}'''
    return frame(W,H,inner,i,n,not tall)
def grid_slide(s,W,H,i,n):
    g=8; strip=170 if H<1500 else 300
    cw,ch=(W-g)//2,(H-strip-g)//2
    photos=s.get('photos') or [s['photo']]*4
    cells=''.join(f'<div style="position:absolute;left:{(k%2)*(cw+g)}px;top:{strip+(k//2)*(ch+g)}px;width:{cw}px;height:{ch}px;{bg(photos[k],s["crops"][k],cw,ch)}"></div>' for k in range(4))
    inner=f'''<div style="position:absolute;inset:0;background:{CREAM_BG}"></div>
<div style="position:absolute;top:0;left:0;right:0;height:{strip}px;display:flex;align-items:center;justify-content:center;color:{INK};font-weight:300;font-size:{58 if H<1500 else 74}px">{s.get('title','')}</div>{cells}'''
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
    open(f'{d}/story.html','w').write(HEAD+f'''<div style="width:1080px;height:1920px;position:relative;background:#110c08;font-family:J;color:{CREAM}">
<div style="position:absolute;top:110px;left:0;right:0;text-align:center;font-weight:500;font-size:26px;letter-spacing:.42em;padding-left:.42em;color:{GOLD_D}">NEW POST</div>
<img src="data:image/jpeg;base64,{img}" style="position:absolute;top:285px;left:0;width:1080px;height:1350px">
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
