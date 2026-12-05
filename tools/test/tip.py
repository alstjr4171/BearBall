import json, os, mimetypes, sys
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'; OUT=ROOT+'/test'
html=open(ROOT+'/index.html').read().split('\n'); r=open(ROOT+'/rec.html').read().split('\n')[8]
html[8]=r; html[6]=html[7]=''; open(ROOT+'/_t.html','w').write('\n'.join(html))
ST={"coins":5e5,"total":3e7,"hits":900,"hrs":50,"wins":2,"inning":4,"lv":{"bat":15,"speed":8,"eye":3,"coach":2,"power":3},
    "own":{"kid":40,"student":30,"worker":22,"family":6},"pe":{"kid":81234,"student":215000,"worker":904000,"family":120000},
    "career":{"season":2,"total":6,"bank":0,"signed":1},"t":0}
def run(lang,mobile):
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    vp={'width':390,'height':800} if mobile else {'width':1280,'height':800}
    ctx=b.new_context(viewport=vp,device_scale_factor=2,is_mobile=mobile,has_touch=mobile)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('http://bearball.test/**',serve)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hrc-lang','%s');localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));localStorage.setItem('hrc-drawer','2')}"%(lang,json.dumps(ST)))
    pg.goto('http://bearball.test/_t.html'); pg.wait_for_timeout(1500)
    tag=f'{lang}_{"m" if mobile else "d"}'
    def show(sel,name):
        bx=pg.locator(sel).bounding_box(); x=bx['x']+bx['width']/2; y=bx['y']+bx['height']/2
        if mobile:
            pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);e.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true,clientX:x,clientY:y}))}",[x,y])
            pg.wait_for_timeout(700)
        else:
            pg.mouse.move(x,y); pg.wait_for_timeout(400)
        pg.screenshot(path=f'{OUT}/tip_{tag}_{name}.png')
        vis=pg.evaluate("!document.querySelector('.stip').hidden")
        if mobile:
            c0=pg.evaluate("S?0:0") if False else None
            pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);e.dispatchEvent(new PointerEvent('pointerup',{pointerType:'touch',bubbles:true,clientX:x,clientY:y}));e.click()}",[x,y])
            pg.wait_for_timeout(200)
        return vis
    v1=show('.row[data-k="t:bat"]','train')
    v1b=show('.row[data-k="t:multi"]','multi')
    pg.click('.tabs button[data-t="play"]'); pg.wait_for_timeout(300)
    v2=show('.row[data-k="p:worker"]','crowd')
    coins_before=pg.evaluate("document.getElementById('coins').textContent")
    print(tag,'visible',v1,v1b,v2,'tip hidden after release',pg.evaluate("document.querySelector('.stip').hidden"),'coins',coins_before,'errors',errs)
    b.close()
for lang in ['ko','en']:
  for m in [False,True]: run(lang,m)
os.remove(ROOT+'/_t.html')
