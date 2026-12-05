import json, os, mimetypes
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'
html=open(ROOT+'/index.html').read().split('\n'); r=open(ROOT+'/rec.html').read().split('\n')[8]
html[8]=r; html[6]=html[7]=''; open(ROOT+'/_t.html','w').write('\n'.join(html))
ST={"coins":1e5,"total":3e9,"hits":900,"hrs":50,"wins":5,"offered":1,"inning":2,"lv":{"bat":20},"own":{"kid":40},
    "career":{"season":3,"total":14,"bank":60,"signed":2,"best":9,"earned":2e9,"cl":{"raise":2,"hrb":1,"scout":1,"camp":1}},"t":0}
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('http://bearball.test/**',serve)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));localStorage.setItem('hrc-drawer','2')}"%json.dumps(ST))
    pg.goto('http://bearball.test/_t.html'); pg.wait_for_timeout(1200)
    pg.click('#t-con'); pg.wait_for_timeout(300); pg.screenshot(path='test/t1_tab.png')
    pg.click('#cs-tree'); pg.wait_for_timeout(400); pg.screenshot(path='test/t2_tree.png')
    for n in ['trainer','trainer','dbl','fanclub','media']:
        pg.click(f'.tn[data-n="{n}"]'); pg.click('#t-buy'); pg.wait_for_timeout(150)
    pg.click('.tn[data-n="spring"]'); pg.wait_for_timeout(200); pg.screenshot(path='test/t3_bought.png')
    pg.click('.tn[data-n="batking"]'); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('tscroll').scrollTop=0"); pg.wait_for_timeout(200); pg.screenshot(path='test/t4_star.png')
    pg.evaluate("document.getElementById('tscroll').scrollTop=9999"); pg.wait_for_timeout(200); pg.screenshot(path='test/t5_bottom.png')
    print(pg.evaluate("JSON.parse(localStorage.getItem('homerun-clicker-v1')).career"))
    print('errors',errs)
    b.close()
os.remove(ROOT+'/_t.html')
