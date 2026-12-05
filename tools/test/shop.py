import json, os, mimetypes
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'; OUT=ROOT+'/test'
html=open(ROOT+'/index.html').read().split('\n'); r=open(ROOT+'/rec.html').read().split('\n')[8]
html[8]=r; html[6]=html[7]=''; open(ROOT+'/_t.html','w').write('\n'.join(html))
BASE={"coins":5e5,"total":3e7,"hits":900,"hrs":50,"wins":2,"inning":4,"lv":{"bat":15,"speed":8},
    "own":{"kid":60,"student":30,"worker":26,"family":6},"career":{"season":2,"total":6,"bank":0,"signed":1},"t":0}
def run(lang,mobile,st,tag):
  with sync_playwright() as pw:
    b=pw.chromium.launch(); vp={'width':390,'height':844} if mobile else {'width':1280,'height':800}
    ctx=b.new_context(viewport=vp,device_scale_factor=2,is_mobile=mobile,has_touch=mobile)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('http://bearball.test/**',serve)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hrc-lang','%s');localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));localStorage.setItem('hrc-drawer','2')}"%(lang,json.dumps(st)))
    pg.goto('http://bearball.test/_t.html'); pg.wait_for_timeout(1500)
    res={'tab_dot':pg.evaluate("document.getElementById('t-play').classList.contains('ready')")}
    pg.click('#t-play'); pg.wait_for_timeout(400)
    res['tiles']=pg.evaluate("[...document.querySelectorAll('.upt')].map(b=>b.dataset.k+(b.classList.contains('off')?'(off)':''))")
    res['kid_row']=pg.evaluate("document.querySelector('.row[data-k=\"p:kid\"] .ds').textContent+' | '+document.querySelector('.row[data-k=\"p:kid\"] .mst').textContent")
    pg.screenshot(path=f'{OUT}/shop_{tag}_1.png')
    if res['tiles']:
      t=pg.locator('.upt').first; bx=t.bounding_box(); x=bx['x']+bx['width']/2; y=bx['y']+bx['height']/2
      if mobile:
        pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);e.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true,clientX:x,clientY:y}))}",[x,y]); pg.wait_for_timeout(700)
      else: pg.mouse.move(x,y); pg.wait_for_timeout(400)
      pg.screenshot(path=f'{OUT}/shop_{tag}_2tip.png')
      if mobile:
        pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);e.dispatchEvent(new PointerEvent('pointerup',{pointerType:'touch',bubbles:true,clientX:x,clientY:y}));e.click()}",[x,y]); pg.wait_for_timeout(200)
        res['after_longpress_tiles']=pg.evaluate("document.querySelectorAll('.upt').length")
        pg.locator('.upt').first.click()
      else: pg.mouse.click(x,y)
      pg.wait_for_timeout(500)
      res['after_buy_tiles']=pg.evaluate("[...document.querySelectorAll('.upt')].map(b=>b.dataset.k)")
      res['kid_row_after']=pg.evaluate("document.querySelector('.row[data-k=\"p:kid\"] .ds').textContent+' | '+document.querySelector('.row[data-k=\"p:kid\"] .mst').textContent")
      pg.screenshot(path=f'{OUT}/shop_{tag}_3bought.png')
    pg.wait_for_timeout(5200); res['saved_up']=pg.evaluate("JSON.parse(localStorage.getItem('homerun-clicker-v1')).up")
    print(tag,res,'errors',errs); b.close()
new=dict(BASE,up={})
run('ko',False,new,'ko_d')
#run('ko',False,BASE,'oldsave')
os.remove(ROOT+'/_t.html')
