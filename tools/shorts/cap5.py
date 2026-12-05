"""Capture for dev-log #5 (12/6: two-deck stadium, full view, special shop, golden ball, ticker, new sounds).
usage: python3 cap5.py full shop golden. Each clip: cap/<clip>/p_0000.jpg (1080x1920 phone) + events.json (taps, hits)."""
import json, base64, os, sys, mimetypes
from playwright.sync_api import sync_playwright

ROOT = '/home/claude/bearball'
LV = {"bat": 22, "speed": 12, "eye": 6, "coach": 6, "power": 6, "multi": 2, "analyst": 2}
BIG = {"kid": 120, "student": 100, "worker": 80, "family": 40, "mascot": 2, "leader": 2, "band": 1, "season": 1, "ufo": 1}
UPB = {}
CAR = {"season": 2, "total": 0, "bank": 0, "signed": 1, "best": 3, "earned": 0, "bestW": 5, "cl": {}}
def st(wins, inning, own, up, career=CAR, lv=LV, **kw):
    d = {"coins": 4.2e6, "total": 3e8, "hits": 2400, "hrs": 160, "doubles": 400, "wins": wins, "inning": inning, "prog": 0,
         "golden": 2, "lv": lv, "own": own, "up": up, "career": career, "t": 0}
    d.update(kw); return d
FREEZE = "setInterval(()=>{const S=__S();S.prog=0},40)"
def click(sel): return ('click', sel)
def tapxy(fx, fy): return ('tapxy', (fx, fy))
CLIPS = {
    'full': dict(st=st(4, 1, BIG, UPB), n=170, acts={2: ('js', FREEZE), 40: tapxy(.5, .62), 52: tapxy(.5, .62), 64: tapxy(.5, .62),
                                                    100: ('js', "__tk('join','ufo')")}),
    'shop': dict(st=st(1, 4, {"kid": 62, "student": 31, "worker": 27, "family": 8, "mascot": 2}, {}, coins=2.4e6), n=130, tab='#t-play',
                 acts={2: ('js', FREEZE), 38: click('.upt'), 82: click('.upt')}),
    'golden': dict(st=st(4, 2, BIG, UPB), n=280,
                   acts={2: ('js', FREEZE), 8: ('js', '__gbArm()'), 10: tapxy(.5, .62), 62: ('gb', None),
                         **{f: tapxy(.5, .62) for f in range(120, 240, 9)}}),
}
INIT = """
localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));
localStorage.setItem('hrc-drawer','1');localStorage.setItem('hrc-qty','1');localStorage.setItem('hrc-lang','ko');
localStorage.setItem('hrc-musvol','0');localStorage.setItem('hrc-sfxvol','0');
window.claude={hot:{snapshot:f=>{window.__S=f}}};
window.__ev=[];window.__q=[];window.requestAnimationFrame=f=>{window.__q.push(f);return window.__q.length};
window.__tick=()=>{const q=window.__q;window.__q=[];const t=performance.now();q.forEach(f=>f(t))};
new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.classList&&n.classList.contains('fl'))window.__ev.push({t:performance.now(),hr:n.classList.contains('hr')})}}).observe(document,{childList:true,subtree:true});
"""

def run(name):
    c = CLIPS[name]; out = f'{ROOT}/shorts2/cap/{name}'; os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
        def serve(route):
            p = route.request.url.split('bearball.test/', 1)[1].split('?')[0] or 'index.html'
            fp = os.path.join(ROOT, p)
            if os.path.isfile(fp): route.fulfill(path=fp, content_type=mimetypes.guess_type(fp)[0] or 'application/octet-stream')
            else: route.fulfill(status=404, body='')
        ctx.route('http://bearball.test/**', serve)
        pg = ctx.new_page(); pg.add_init_script(INIT % json.dumps(c['st']))
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://bearball.test/index_rec.html'); pg.wait_for_timeout(2500)
        if c.get('tab'): pg.evaluate(f"document.querySelector('{c['tab']}').click()"); pg.wait_for_timeout(300)
        cdp = ctx.new_cdp_session(pg); done = {'v': False}
        cdp.on('Emulation.virtualTimeBudgetExpired', lambda e: done.__setitem__('v', True))
        cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'pause'})
        def step():
            for _ in range(2):
                done['v'] = False
                cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'advance', 'budget': 1000 / 60})
                while not done['v']: pg.wait_for_timeout(1)
                pg.evaluate('window.__tick()')
        fw = pg.evaluate("(()=>{const r=document.getElementById('fw').getBoundingClientRect();return[r.x,r.y,r.width,r.height]})()")
        t0 = pg.evaluate('performance.now()'); pg.evaluate('window.__ev=[]')
        taps = []
        def tap_at(x, y):
            pg.evaluate("""([x,y])=>{const e=document.elementFromPoint(x,y);const o={bubbles:true,cancelable:true,clientX:x,clientY:y,pointerType:'touch',isPrimary:true};
              e.dispatchEvent(new PointerEvent('pointerdown',o));e.dispatchEvent(new PointerEvent('pointerup',o))}""", [x, y])
        for f in range(c['n']):
            a = c['acts'].get(f)
            if a:
                if a[0] == 'js': pg.evaluate(a[1])
                elif a[0] == 'click':
                    r = pg.evaluate("""s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.x+b.width/2,b.y+b.height/2]}""", a[1])
                    taps.append([f, a[1], r]); print(f, a[1], r)
                elif a[0] == 'tapxy':
                    x, y = fw[0] + fw[2] * a[1][0], fw[1] + fw[3] * a[1][1]; tap_at(x, y); taps.append([f, 'tap', [x, y]])
                elif a[0] == 'gb':
                    p = pg.evaluate('window.__gbXY()'); print(f, 'golden ball at', p)
                    if p: tap_at(p[0], p[1]); taps.append([f, 'gold', p])
            step()
            img = cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92, 'clip': {'x': 0, 'y': 0, 'width': 360, 'height': 640, 'scale': 3}})
            open(f'{out}/p_{f:04d}.jpg', 'wb').write(base64.b64decode(img['data']))
        ev = pg.evaluate('window.__ev')
        for e in ev: e['f'] = round((e['t'] - t0) * 30 / 1000)
        json.dump({'hits': ev, 'taps': taps, 'fw': fw}, open(f'{out}/events.json', 'w'))
        print(name, 'frames', c['n'], 'hits', len(ev), 'errors', errs[:3]); b.close()

if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
