"""Deterministic frame capture of a Bearball build.
usage: python3 cap.py <clip-name>   (clips defined in CLIPS below)
Writes cap/<clip>/c_0000.png (native 320x200 canvas) and, if phone=True, p_0000.jpg (1080x1920 phone screenshot),
plus cap/<clip>/events.json (hits, taps, buys by frame)."""
import json, base64, os, sys, random, mimetypes
from playwright.sync_api import sync_playwright

ROOT = '/home/claude/bearball'
LV = {"bat": 14, "speed": 12, "eye": 5, "coach": 6, "power": 4, "focus": 0, "multi": 2, "routine": 0, "analyst": 0}
def state(own=None, coins=420000, **lv):
    l = dict(LV); l.update(lv)
    return {"coins": coins, "total": 2.1e6, "hits": 3400, "hrs": 180, "doubles": 520, "wins": 2, "inning": 5, "prog": 9000,
            "golden": 3, "gauge": 0, "lv": l, "own": own or {}, "t": 0}

FULL = {"kid": 300, "student": 300, "worker": 250, "family": 250, "mascot": 100, "leader": 100, "band": 60, "season": 40, "vip": 10, "ufo": 2}
def scaled(total):
    s = sum(FULL.values()); return {k: max(0, round(v * total / s)) for k, v in FULL.items()}

# clip: html, state, frames, phone?, prewarm frames, actions {frame: [('tap',) | ('buy', key) | ('qty', q) | ('tab', name)]}
CLIPS = {
    # short #2: before / after gameplay with the same save
    'before':   dict(html='rec.html', st=state(own={"p0": 30, "p1": 18, "p2": 6}), n=150, phone=True),
    'after':    dict(html='index_rec.html', st=state(), n=150, phone=True),
    'before_ui': dict(html='rec.html', st=state(own={"p0": 30, "p1": 18, "p2": 6}, coins=3e6), n=2, phone=True, drawer=2),
    'after_ui':  dict(html='index_rec.html', st=state(own={"kid": 30, "student": 18, "worker": 6}, coins=3e6), n=2, phone=True, drawer=2),
    'before_ui2': dict(html='rec.html', st=state(own={"p0": 30, "p1": 18, "p2": 6}, coins=3e6), n=2, phone=True, drawer=2, tab='players'),
    'after_ui2':  dict(html='index_rec.html', st=state(own={"kid": 30, "student": 18, "worker": 6}, coins=3e6), n=2, phone=True, drawer=2, tab='players'),
    # short #3: crowd
    'empty':    dict(html='index_rec.html', st=state(), n=60),
    'walkin':   dict(html='index_rec.html', st=state(own={"kid": 2}, coins=1e9), n=330, phone=True, qty='10', tab='players',
                     buys={20: 'p:kid', 70: 'p:student', 120: 'p:worker', 170: 'p:family', 215: 'p:leader', 255: 'p:season'}),
    'full':     dict(html='index_rec.html', st=state(own=scaled(560)), n=60),
    't600':     dict(html='index_rec.html', st=state(own=scaled(650)), n=90),
    't900':     dict(html='index_rec.html', st=state(own=scaled(950)), n=90),
    't1200':    dict(html='index_rec.html', st=state(own=scaled(1250)), n=150, wave=True),
    't1800':    dict(html='index_rec.html', st=state(own=scaled(1850), coach=70, power=40), n=210, wave=True),
}

INIT = """
localStorage.setItem('homerun-clicker-v1',JSON.stringify(Object.assign(%s,{t:Date.now()})));
localStorage.setItem('hrc-drawer','%d');localStorage.setItem('hrc-qty','%s');
localStorage.setItem('hrc-musvol','0');localStorage.setItem('hrc-sfxvol','0');
window.__ev=[];window.__q=[];window.requestAnimationFrame=f=>{window.__q.push(f);return window.__q.length};
window.__tick=()=>{const q=window.__q;window.__q=[];const t=performance.now();q.forEach(f=>f(t))};
new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes){if(n.classList&&n.classList.contains('fl'))window.__ev.push({t:performance.now(),hr:n.classList.contains('hr'),txt:n.textContent})}}).observe(document,{childList:true,subtree:true});
"""

def run(name):
    c = CLIPS[name]; out = f'{ROOT}/shorts2/cap/{name}'; os.makedirs(out, exist_ok=True)
    random.seed(7)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
        def serve(route):
            p = route.request.url.split('bearball.test/', 1)[1].split('?')[0] or 'index.html'
            fp = os.path.join(ROOT, p)
            if os.path.isfile(fp):
                route.fulfill(path=fp, content_type=mimetypes.guess_type(fp)[0] or 'application/octet-stream')
            else:
                route.fulfill(status=404, body='')
        ctx.route('http://bearball.test/**', serve)
        pg = ctx.new_page(); pg.add_init_script(INIT % (json.dumps(c['st']), c.get('drawer', 1), c.get('qty', '1')))
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://bearball.test/' + c['html']); pg.wait_for_timeout(2500)
        if c.get('tab'):
            pg.click('#t-play'); pg.wait_for_timeout(300)
        cdp = ctx.new_cdp_session(pg); done = {'v': False}
        cdp.on('Emulation.virtualTimeBudgetExpired', lambda e: done.__setitem__('v', True))
        cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'pause'})
        def step():
            for _ in range(2):
                done['v'] = False
                cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'advance', 'budget': 1000 / 60})
                while not done['v']: pg.wait_for_timeout(1)
                pg.evaluate('window.__tick()')
        if c.get('wave'):  # run until 1.2 s before the next wave starts
            for _ in range(3): step()
            now = pg.evaluate('performance.now()'); wp = 10000 if name == 't1800' else 13000
            skip = int(((wp - (now % wp)) - 1200) / 1000 * 30)
            if skip < 0: skip += int(wp / 1000 * 30)
            for _ in range(skip): step()
        t0 = pg.evaluate('performance.now()'); pg.evaluate('window.__ev=[]')
        buys = []
        for f in range(c['n']):
            key = c.get('buys', {}).get(f)
            if key:
                r = pg.evaluate("""k=>{const e=document.querySelector('.row[data-k="'+k+'"]');if(!e)return null;e.scrollIntoView({block:'nearest'});const b=e.getBoundingClientRect();e.click();return [b.x+b.width-50,b.y+b.height/2]}""", key)
                buys.append((f, key, *(r or [0, 0])))
            step()
            png = pg.evaluate("document.getElementById('cv').toDataURL()")
            open(f'{out}/c_{f:04d}.png', 'wb').write(base64.b64decode(png.split(',', 1)[1]))
            if c.get('phone'):
                img = cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92, 'clip': {'x': 0, 'y': 0, 'width': 360, 'height': 640, 'scale': 3}})
                open(f'{out}/p_{f:04d}.jpg', 'wb').write(base64.b64decode(img['data']))
        ev = pg.evaluate('window.__ev')
        for e in ev: e['f'] = round((e['t'] - t0) * 30 / 1000)
        json.dump({'hits': ev, 'buys': buys, 't0': t0}, open(f'{out}/events.json', 'w'))
        print(name, 'frames', c['n'], 'hits', len(ev), 'hr', sum(e['hr'] for e in ev), 'buys', len(buys), 'errors', errs[:3])
        b.close()

if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
