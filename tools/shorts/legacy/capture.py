import json,base64,random,time
from playwright.sync_api import sync_playwright
random.seed(4)
STATE={"coins":420000,"total":2.1e6,"hits":3400,"hrs":180,"doubles":520,"wins":2,"inning":5,"prog":9000,"golden":3,"gauge":0,
 "lv":{"bat":14,"speed":12,"eye":5,"coach":6,"power":4,"focus":0,"multi":2,"routine":0,"analyst":0},"own":{"p0":30,"p1":18,"p2":6},"t":0}
init="""
localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));
localStorage.setItem('hrc-drawer','1');localStorage.setItem('hrc-qty','1');
window.__ev=[];window.__q=[];window.requestAnimationFrame=f=>{window.__q.push(f);return window.__q.length};window.__tick=()=>{const q=window.__q;window.__q=[];const t=performance.now();q.forEach(f=>f(t))};
new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.classList&&n.classList.contains('fl'))window.__ev.push({t:performance.now(),hr:n.classList.contains('hr'),txt:n.textContent})}}).observe(document,{childList:true,subtree:true});
"""%json.dumps(STATE)
N_A,N_B,N_C=150,240,180
with sync_playwright() as pw:
    b=pw.chromium.launch();ctx=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3,is_mobile=True,has_touch=True)
    pg=ctx.new_page();pg.add_init_script(init)
    cdp=ctx.new_cdp_session(pg);done={'v':False}
    cdp.on('Emulation.virtualTimeBudgetExpired',lambda e:done.__setitem__('v',True))
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/bearball/rec.html');pg.wait_for_timeout(2500)
    cdp.send('Emulation.setVirtualTimePolicy',{'policy':'pause'})
    t0=pg.evaluate('performance.now()');pg.evaluate('window.__ev=[]')
    taps=[];buys=[]
    def tap(f):
        x=random.uniform(120,250);y=random.uniform(200,360)
        pg.evaluate(f"document.getElementById('zone').dispatchEvent(new PointerEvent('pointerdown',{{clientX:{x},clientY:{y},bubbles:true,cancelable:true}}))")
        taps.append((f,x,y))
    def buy(f,key):
        r=pg.evaluate(f"(()=>{{const e=document.querySelector('.row[data-k=\"{key}\"]');e.scrollIntoView({{block:'nearest'}});const b=e.getBoundingClientRect();e.click();return [b.x+b.width-50,b.y+b.height/2]}})()")
        buys.append((f,key,r[0],r[1]))
    total=N_A+N_B+N_C
    for f in range(total):
        if N_A<=f<N_A+N_B and (f-N_A)%4==0: tap(f)
        if f>=N_A+N_B and (f-N_A-N_B)%6==0: tap(f)
        if f in (N_A+N_B+15,N_A+N_B+35,N_A+N_B+55): buy(f,'t:speed')
        if f==N_A+N_B+95: buy(f,'t:multi')
        for _ in range(2):
            done['v']=False
            cdp.send('Emulation.setVirtualTimePolicy',{'policy':'advance','budget':1000/60})
            while not done['v']: pg.wait_for_timeout(2)
            pg.evaluate('window.__tick()')
        if f%30==0: print(f, pg.evaluate("document.getElementById('gtxt').textContent"), flush=True)
        img=cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':92,'clip':{'x':0,'y':0,'width':360,'height':640,'scale':3}})
        open(f'frames/g_{f:04d}.jpg','wb').write(base64.b64decode(img['data']))
    ev=pg.evaluate('window.__ev')
    for e in ev: e['f']=round((e['t']-t0)*30/1000)
    json.dump({'taps':taps,'buys':buys,'hits':ev},open('events.json','w'))
    print('errors',errs[:3],'hits',len(ev),'hr',sum(e['hr'] for e in ev),'taps',len(taps))
    b.close()
