"""Capture for dev-log #6 (12/7 intro comic). Real-time phone captures (1080x1920):
 intro_end.png = the in-game comic page with PLAY BALL, game/g_000..png = gameplay right after (full crowd)."""
import os, json, mimetypes, time
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'; OUT=ROOT+'/shorts6/cap'
FULL={"coins":5e9,"total":6e9,"wins":2,"inning":3,"t":0,"lv":{"bat":30,"speed":12,"coach":8,"power":6},
 "own":{"kid":200,"student":150,"worker":100,"family":80,"mascot":50,"leader":40,"band":30,"season":20,"vip":8,"ufo":3},
 "career":{"season":2,"total":2,"signed":1,"bank":0,"earned":2,"cl":{}}}
def page(pw,state=None):
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3,is_mobile=True,has_touch=True)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,'index.html' if p=='game.html' else p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/html') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('**/*', lambda r: serve(r) if 'bearball.test' in r.request.url else r.abort())
    pg=ctx.new_page(); init="localStorage.setItem('hrc-lang','ko');localStorage.setItem('hrc-drawer','1');"
    if state: init+="if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hrc-intro','1');localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})))}"%json.dumps(state)
    pg.add_init_script(init); pg.goto('http://bearball.test/game.html'); pg.add_style_tag(content='#toast{display:none!important}')
    return b,pg
os.makedirs(OUT+'/game',exist_ok=True)
with sync_playwright() as pw:
    b,pg=page(pw); pg.wait_for_timeout(9800); pg.screenshot(path=OUT+'/intro_end.png'); b.close()
    b,pg=page(pw,FULL); pg.wait_for_timeout(4000)
    t0=time.time()
    for i in range(60):
        pg.screenshot(path=f'{OUT}/game/g_{i:03d}.png',type='png')
    print('60 frames in',round(time.time()-t0,1),'s'); b.close()
