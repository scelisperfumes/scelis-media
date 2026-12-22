#!/usr/bin/env python3
"""SCELIS carousel generator (approved style, 3:4).
Usage: python3 tools/scelis_post.py <slug>        # renders item from content/queue.json
       python3 tools/scelis_post.py --next        # prints slug of next unposted item
Output: posts/<slug>/s1..s5.jpg, story.jpg, sheet.jpg
Slide 1 = clean full-bleed photo (only SCELIS on top). Slides 2-5 = text slides.
"""
import base64,io,json,os,subprocess,sys
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=json.load(open(f'{R}/tools/fonts.json'))
FF=''.join(f"@font-face{{font-family:J;src:url(data:font/woff2;base64,{A[k]}) format('woff2');font-weight:{w}}}" for k,w in [('jo300',300),('jo400',400),('jo500',500)])
W,H=1080,1350; CREAM='#f4e6cf'; GOLD='#d4a95f'; MUTE='#bfae95'
GRAD='background:linear-gradient(180deg,#fbe3b0 0%,#e2b46a 55%,#c08a45 100%);-webkit-background-clip:text;background-clip:text;color:transparent'
SH='filter:drop-shadow(0 2px 12px rgba(0,0,0,.75))'
HEAD=f'<!doctype html><meta charset=utf-8><style>{FF}*{{margin:0;box-sizing:border-box}}</style>'
def b64(path,q=93):
    im=Image.open(path).convert('RGB'); b=io.BytesIO(); im.save(b,'JPEG',quality=q); return base64.b64encode(b.getvalue()).decode()
def dots(i,n=5,off='rgba(255,255,255,.28)'):
    return ''.join(f'<span style="display:inline-block;width:{24 if k==i else 7}px;height:7px;border-radius:4px;margin:0 5px;background:{GOLD if k==i else off}"></span>' for k in range(n))
def cover(photo):
    img=b64(f'{R}/library/photos/{photo}.jpg')
    return HEAD+f'''<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;font-family:J;color:#f7ead3">
<img src="data:image/jpeg;base64,{img}" style="position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover;object-position:50% 0%">
<div style="position:absolute;top:56px;left:0;right:0;text-align:center;{SH}"><div style="font-weight:400;font-size:50px;letter-spacing:.5em;padding-left:.5em;line-height:1">SCELIS</div></div>
<div style="position:absolute;bottom:40px;left:0;right:0;text-align:center">{dots(0,off="rgba(255,255,255,.45)")}</div></div>'''
def chip(ml,lab):
    return f'<div style="flex:1;border:1px solid rgba(212,169,95,.55);border-radius:18px;padding:26px 10px"><div style="font-weight:500;font-size:48px;{GRAD}">{ml}</div><div style="font-weight:400;font-size:20px;letter-spacing:.3em;padding-left:.3em;color:{MUTE};margin-top:8px">{lab}</div></div>'
EXTRA={'sizes':f'<div style="display:flex;gap:22px;width:780px;margin-top:46px">{chip("10 ml","DISCOVER")}{chip("30 ml","EVERYDAY")}{chip("50 ml","SIGNATURE")}</div>',
       'button':f'<div style="margin-top:50px"><span style="display:inline-block;padding:20px 64px 20px calc(64px + .36em);border:1.5px solid {GOLD};border-radius:50px;font-weight:500;font-size:26px;letter-spacing:.36em;color:{CREAM}">SHOP NOW</span></div>','':''}
def page(i,eb,l1,l2,body,extra=''):
    return HEAD+f'''<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;font-family:J;color:{CREAM};
background:radial-gradient(ellipse 70% 45% at 50% 30%,#3a2716 0%,#1c130c 55%,#110c08 100%)">
<div style="position:absolute;inset:34px;border:1px solid rgba(212,169,95,.28)"></div>
<div style="position:absolute;top:96px;left:0;right:0;text-align:center;font-weight:400;font-size:34px;letter-spacing:.5em;padding-left:.5em">SCELIS</div>
<div style="position:absolute;top:0;bottom:0;left:110px;right:110px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
<div style="display:flex;align-items:center;gap:20px"><span style="width:64px;height:1px;background:{GOLD}"></span><span style="font-weight:500;font-size:22px;letter-spacing:.42em;padding-left:.42em;color:{GOLD}">{eb}</span><span style="width:64px;height:1px;background:{GOLD}"></span></div>
<div style="font-weight:300;font-size:92px;line-height:1.05;margin-top:40px;letter-spacing:-.01em">{l1}</div>
<div style="font-weight:500;font-size:92px;line-height:1.08;letter-spacing:-.01em;{GRAD}">{l2}</div>
<div style="width:80px;height:1px;background:{GOLD};opacity:.7;margin:44px 0 40px"></div>
<div style="font-weight:300;font-size:34px;line-height:1.5;color:{MUTE};max-width:780px">{body}</div>{EXTRA.get(extra,extra)}</div>
<div style="position:absolute;bottom:80px;left:0;right:0;text-align:center">{dots(i)}</div></div>'''
def story(cover_jpg):
    img=b64(cover_jpg)
    return HEAD+f'''<div style="width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:{CREAM};background:#110c08">
<div style="position:absolute;top:100px;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:28px"><span style="width:60px;height:1px;background:{GOLD}"></span><span style="font-weight:500;font-size:26px;letter-spacing:.42em;padding-left:.42em;color:{GOLD}">NEW POST</span><span style="width:60px;height:1px;background:{GOLD}"></span></div>
<img src="data:image/jpeg;base64,{img}" style="position:absolute;top:285px;left:0;width:1080px;height:1350px">
<div style="position:absolute;bottom:84px;left:0;right:0;text-align:center"><span style="display:inline-block;padding:22px 60px 22px calc(60px + .36em);border:1.5px solid {GOLD};border-radius:50px;font-weight:500;font-size:28px;letter-spacing:.36em">SHOP AT SCELIS.COM</span></div></div>'''
JS='''const {chromium}=require('playwright');const [d,...ns]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const n of ns){const h=n==='story'?1920:1350;await p.setViewportSize({width:1080,height:h});await p.goto('file://'+d+'/'+n+'.html');await p.waitForTimeout(250);await p.screenshot({path:d+'/'+n+'.jpg',type:'jpeg',quality:92});}
await b.close();})();'''
def render(d,names):
    js=f'{R}/tools/_render.js'; open(js,'w').write(JS)
    env=dict(os.environ); env['NODE_PATH']=env.get('NODE_PATH','')+':/opt/npm-tools/node_modules'
    subprocess.run(['node',js,d,*names],check=True,env=env)
    for n in names: os.remove(f'{d}/{n}.html')
def next_slug():
    q=json.load(open(f'{R}/content/queue.json')); done={l.split(',')[1] for l in open(f'{R}/content/log.csv').read().splitlines()[1:] if l}
    for it in q:
        if it['slug'] not in done: return it['slug']
def next_photo():
    used=set(open(f'{R}/content/used_photos.txt').read().split())
    for p in open(f'{R}/content/photo_order.txt').read().split():
        if p not in used: return p
    return open(f'{R}/content/photo_order.txt').read().split()[0]
def build(slug):
    it={x['slug']:x for x in json.load(open(f'{R}/content/queue.json'))}[slug]
    photo=it.get('photo') or next_photo()
    d=f'{R}/posts/{slug}'; os.makedirs(d,exist_ok=True)
    open(f'{d}/s1.html','w').write(cover(photo))
    for i,s in enumerate(it['slides'],1): open(f'{d}/s{i+1}.html','w').write(page(i,s['eb'],s['l1'],s['l2'],s['body'],s.get('extra','')))
    names=['s1']+[f's{i+1}' for i in range(1,len(it['slides'])+1)]
    render(d,names)
    open(f'{d}/story.html','w').write(story(f'{d}/s1.jpg')); render(d,['story'])
    ims=[Image.open(f'{d}/{n}.jpg').resize((432,540)) for n in names]
    c=Image.new('RGB',(432*len(ims),540)); [c.paste(im,(k*432,0)) for k,im in enumerate(ims)]; c.save(f'{d}/sheet.jpg',quality=85)
    json.dump({'photo':photo,'slides':names},open(f'{d}/meta.json','w'))
    print(json.dumps({'slug':slug,'photo':photo,'dir':d,'slides':names}))
if __name__=='__main__':
    a=sys.argv[1]
    print(next_slug()) if a=='--next' else build(a)
