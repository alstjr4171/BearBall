"""Capture for dev-log #4 (season end, contract, 인지도 tree). usage: python3 cap4.py end5 sign7 tree
Each clip: phone screenshots cap/<clip>/p_0000.jpg (1080x1920) + events.json (taps with positions, hits)."""
import json, base64, os, sys, mimetypes
from playwright.sync_api import sync_playwright

ROOT = '/home/claude/bearball'
LV = {"bat": 24, "speed": 18, "eye": 8, "coach": 8, "power": 8, "focus": 0, "multi": 4, "routine": 0, "analyst": 3}
CROWD = {"kid": 70, "student": 60, "worker": 50, "family": 40, "mascot": 20, "leader": 15, "band": 5}
def st(wins, inning, offered, career, own=CROWD, lv=LV, **kw):
    d = {"coins": 3.2e6, "total": 1.9e9, "hits": 2400, "hrs": 140, "doubles": 400, "wins": wins, "inning": inning, "prog": 0,
         "golden": 2, "gauge": 0, "offered": offered, "lv": lv, "own": own, "career": career, "t": 0}
    d.update(kw); return d
C1 = {"season": 1, "total": 0, "bank": 0, "signed": 0, "best": 0, "earned": 0, "cl": {}, "bestW": 4}
CT = {"season": 4, "total": 41, "bank": 60, "signed": 3, "best": 14, "earned": 0, "bestW": 9,
      "cl": {"hrb": 3, "trainer": 3, "dbl": 3, "spring": 3, "clutch": 2, "raise": 3, "camp": 2, "idle": 3, "media": 3,
             "trust": 1, "scout": 3, "fanclub": 2, "regular": 1}}
WIN = "(()=>{const S=__S();S.prog=Math.round(1000*1.23**(S.wins*9+S.inning-1))})()"
def click(sel): return ('click', sel)
CLIPS = {
    'end5': dict(st=st(4, 9, 0, C1), n=150, acts={25: ('js', WIN)}),
    'sign7': dict(st=st(6, 9, 1, C1), n=280, acts={20: ('js', WIN), 70: click('#t-con'), 90: click('#cs-open'), 165: click('#c-sign')}),
    'tree': dict(st=st(2, 4, 0, CT, own={"kid": 40, "student": 30, "worker": 20, "family": 10}), n=250, tab='#t-con',
                 acts={15: click('#cs-tree'), 45: click('.tn[data-n="fullhouse"]'), 62: click('#t-buy'), 85: click('.tn[data-n="cheer"]'),
                       105: ('scroll', 0), 132: click('.tn[data-n="clutch"]'), 150: click('#t-buy'), 175: click('.tn[data-n="batking"]'),
                       195: click('#t-buy')}),
}
INIT = """
localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));
localStorage.setItem('hrc-drawer','1');localStorage.setItem('hrc-qty','1');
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
        t0 = pg.evaluate('performance.now()'); pg.evaluate('window.__ev=[]')
        taps = []; scroll = None
        for f in range(c['n']):
            a = c['acts'].get(f)
            if a:
                if a[0] == 'js': pg.evaluate(a[1])
                elif a[0] == 'click':
                    r = pg.evaluate("""s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.x+b.width/2,b.y+b.height/2]}""", a[1])
                    taps.append([f, a[1], r]); print(f, a[1], r)
                elif a[0] == 'scroll':
                    scroll = (f, pg.evaluate("document.getElementById('tscroll').scrollTop"), a[1])
            if scroll and f - scroll[0] <= 22:  # ease the tree map to the target scroll over 22 frames
                k = (f - scroll[0]) / 22; k = k * k * (3 - 2 * k)
                pg.evaluate(f"document.getElementById('tscroll').scrollTop={scroll[1] + (scroll[2] - scroll[1]) * k}")
            step()
            img = cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92, 'clip': {'x': 0, 'y': 0, 'width': 360, 'height': 640, 'scale': 3}})
            open(f'{out}/p_{f:04d}.jpg', 'wb').write(base64.b64decode(img['data']))
        ev = pg.evaluate('window.__ev')
        for e in ev: e['f'] = round((e['t'] - t0) * 30 / 1000)
        json.dump({'hits': ev, 'taps': taps}, open(f'{out}/events.json', 'w'))
        print(name, 'frames', c['n'], 'hits', len(ev), 'errors', errs[:3]); b.close()

if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
