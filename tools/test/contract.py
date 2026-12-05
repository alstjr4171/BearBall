import json, os, mimetypes
from playwright.sync_api import sync_playwright
ROOT='/home/claude/bearball'; OUT=ROOT+'/test'
ST={"coins":5e8,"total":6e7,"hits":3400,"hrs":180,"doubles":520,"wins":4,"inning":9,"prog":9.06e6,"golden":3,"gauge":0,
    "lv":{"bat":30,"speed":20,"eye":5,"coach":10,"power":8,"focus":0,"multi":3,"routine":0,"analyst":0},"own":{"kid":120,"student":90,"worker":60,"family":40,"mascot":25,"leader":20},"t":0}
html=open(ROOT+'/index.html').read().split('\n'); r=open(ROOT+'/rec.html').read().split('\n')[8]
html[8]=r; html[6]=html[7]=''; open(ROOT+'/test/_t.html','w').write('\n'.join(html))
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':780},device_scale_factor=2,is_mobile=True,has_touch=True)
    def serve(route):
        p=route.request.url.split('bearball.test/',1)[1].split('?')[0]; fp=os.path.join(ROOT,p)
        route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.isfile(fp) else route.fulfill(status=404,body='')
    ctx.route('http://bearball.test/**',serve)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));localStorage.setItem('hrc-drawer','2')}"%json.dumps(ST))
    pg.goto('http://bearball.test/test/_t.html'); pg.wait_for_timeout(1500)
    pg.click('#t-con'); pg.wait_for_timeout(400); pg.screenshot(path=OUT+'/c1_tab.png')
    print('before', pg.evaluate("[document.getElementById('cs-x').textContent,document.getElementById('cs-n').textContent]"))
    # wait for the 5th win from income
    for i in range(60):
        pg.wait_for_timeout(500)
        if pg.evaluate("!document.getElementById('cmodal').hidden"): break
    pg.wait_for_timeout(500); pg.screenshot(path=OUT+'/c2_modal.png')
    print('modal', pg.evaluate("[document.getElementById('c-fee').textContent,document.getElementById('c-next').textContent,document.getElementById('c-w').textContent]"))
    pg.click('#c-sign'); pg.wait_for_timeout(450); pg.screenshot(path=OUT+'/c3_stamp.png')
    pg.wait_for_timeout(1500); pg.screenshot(path=OUT+'/c4_after.png')
    print('after', pg.evaluate("JSON.parse(localStorage.getItem('homerun-clicker-v1')).career"), pg.evaluate("document.getElementById('coins').textContent"))
    pg.click('.row[data-k="c:raise"]'); pg.wait_for_timeout(300)
    pg.click('.row[data-k="c:scout"]'); pg.wait_for_timeout(300); pg.screenshot(path=OUT+'/c5_bought.png')
    pg.evaluate("document.querySelector('.list').scrollTop=999"); pg.wait_for_timeout(200); pg.screenshot(path=OUT+'/c6_rows.png')
    pg.click('#t-play'); pg.wait_for_timeout(300); pg.screenshot(path=OUT+'/c7_play.png')
    pg.reload(); pg.wait_for_timeout(1500)
    print('reload', pg.evaluate("JSON.parse(localStorage.getItem('homerun-clicker-v1')).career.cl"), 'modal hidden', pg.evaluate("document.getElementById('cmodal').hidden"))
    print('errors', errs)
    b.close()
