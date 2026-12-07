"""Capture for dev-log #7 (achievements). Records-tab achievement grid with none / all achieved (+ tile boxes)."""
import os, json, mimetypes
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'; OUT=ROOT+'/shorts7/cap'
BASE={"coins":5e4,"total":6e4,"wins":0,"inning":1,"t":0,"lv":{"bat":5},"own":{"kid":5},"career":{"season":1,"total":0,"cl":{}}}
def shot(pw,ach,name):
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':360,'height':1500},device_scale_factor=3,is_mobile=True,has_touch=True)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,'index.html' if p=='game.html' else p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/html') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('**/*', lambda r: serve(r) if 'bearball.test' in r.request.url else r.abort())
    pg=ctx.new_page(); st=dict(BASE); st['career']=dict(BASE['career'],ach=ach)
    pg.add_init_script("localStorage.setItem('hrc-lang','ko');localStorage.setItem('hrc-intro','1');localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})))"%json.dumps(st))
    pg.goto('http://bearball.test/game.html'); pg.add_style_tag(content='#toast{display:none!important}'); pg.wait_for_timeout(700)
    pg.click('#t-rec'); pg.wait_for_timeout(600)
    g=pg.locator('.achg'); bb=g.bounding_box()
    tiles=pg.evaluate("[...document.querySelectorAll('.achg .upt')].map(e=>{const r=e.getBoundingClientRect();return [e.dataset.k.slice(2),r.x,r.y,r.width,r.height,e.classList.contains('hid')]})")
    head=pg.locator('.sech').first; hb=head.bounding_box()
    pg.screenshot(path=f'{OUT}/{name}.png',clip={'x':0,'y':hb['y']-8,'width':360,'height':bb['y']+bb['height']-hb['y']+16})
    b.close(); return tiles,(hb['y']-8)
with sync_playwright() as pw:
    tiles,y0=shot(pw,{},'none')
    ids=[t[0] for t in tiles]
    shot(pw,{k:1 for k in ids},'all')
json.dump({'tiles':tiles,'y0':y0,'scale':3},open(OUT+'/tiles.json','w'))
print(len(tiles),'hidden',[t[0] for t in tiles if t[5]])
