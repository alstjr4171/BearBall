import time
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch();ctx=b.new_context(viewport={'width':360,'height':640},device_scale_factor=3,is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    pg.add_init_script("window.__rf=0;const _r=window.requestAnimationFrame;window.requestAnimationFrame=f=>_r(t=>{window.__rf++;f(t)});")
    cdp=ctx.new_cdp_session(pg)
    done={'v':False}
    cdp.on('Emulation.virtualTimeBudgetExpired',lambda e:done.__setitem__('v',True))
    pg.goto('file:///home/claude/bearball/rec.html');pg.wait_for_timeout(1500)
    cdp.send('Emulation.setVirtualTimePolicy',{'policy':'pause'})
    t0=time.time()
    for i in range(30):
        done['v']=False
        cdp.send('Emulation.setVirtualTimePolicy',{'policy':'advance','budget':33.333})
        while not done['v']: pg.wait_for_timeout(2)
        img=cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':92})
    print('30 frames real s',time.time()-t0, pg.evaluate('[performance.now(),window.__rf]'))
    b.close()
