"""Bearball dev-log #3: filling the stands.  usage: python3 short3.py [stills|render]"""
import sys, os, json
from common import *

OUT = f'{HERE}/out3'; os.makedirs(OUT, exist_ok=True)
FULL = (25, 0, 295, 200)
Z12 = (115, 43, 205, 103)           # tighter: 90x60 x12
Z = (100, 30, 220, 110)           # stands zoom: 120x80 x9 -> 1080x720
SND = []                          # (scene, events)
CROWD = []                        # (scene, [(frame, murmur level 0..1, clap tier -1..3)])

def hits_in(clip, a, n, s, out):
    for h in hits(clip):
        if a <= h['f'] < a + n: out.append((s + h['f'] - a, 'hr' if h['hr'] else 'hit'))

def sub(im, parts, y, size=56):
    rich(ImageDraw.Draw(im), W / 2, y, parts, size, stroke=8, bold=True)

def counter(im, n, y, label='관중'):
    tag(im, f'{label} {n:,}명', W / 2, y, bg=RED, fg=WHITE, size=60, center=True)

# ---------------- S1 hook ----------------
def s1(ev, cr):
    Y = 700
    for i in range(96):
        im = bg()
        a = canvas(C('empty', 10 + min(i, 40)), FULL, 4); b = canvas(C('t1800', 40 + i), FULL, 4)
        p = a if i < 36 else wipe(a, b, (i - 36) / 12) if i < 48 else b
        im.paste(p, (0, Y))
        n = 0 if i < 36 else 1800 if i >= 48 else int(1800 * ease((i - 36) / 12))
        counter(im, n, Y - 130)
        pop_lines(im, [[('텅 빈 관중석', WHITE)], [('꽉 채우기', ORANGE)]], i, y0=150, size=116, small=[('베어볼 개발일지 #3', YELLOW)])
        sub(im, [('🔊 ', WHITE), ('소리 켜고 보세요', MUTE)] if False else [('소리 켜고 보세요', MUTE)], 1580, 50)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1), (36, 'whoosh', 0)]
    hits_in('t1800', 40 + 48, 48, 48, ev)
    cr += [(0, 0, -1), (35, 0, -1), (48, 1, 3), (95, 1, 3)]

# ---------------- S2 walk-in ----------------
WALK = json.load(open(f'{HERE}/cap/walkin/events.json'))
NAMES = {'p:kid': '동네 꼬마 팬', 'p:student': '대학생 응원단', 'p:worker': '퇴근길 직장인', 'p:family': '가족 관람객',
         'p:leader': '열혈 응원단장', 'p:season': '시즌권 회원'}
ROW = (0, 1650, 1080, 1920)
def s2(ev, cr):
    A, N, Y = 12, 240, 470
    for i in range(N):
        f = A + i; im = bg()
        im.paste(canvas(C('walkin', f), Z, 9), (0, Y)); frame_border(im, 0, Y, 1080, 720, wd=0)
        row = Image.open(P('walkin', f)).convert('RGB').crop(ROW); ry = 1300
        im.paste(row, (0, ry)); d = ImageDraw.Draw(im)
        for bf, key, x, y in WALK['buys']:
            k = f - bf
            if 0 <= k < 14:
                cx, cy = x * 3, y * 3 - ROW[1] + ry; r = 34 + k * 8; a = 1 - k / 14
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ORANGE, width=max(3, int(12 * a)))
            if 0 <= k < 40:
                s = ease_pop(k / 7)
                rich(d, W / 2, Y + 600 + (1 - s) * 30, [(NAMES[key], WHITE), (' +10', ORANGE)], 64 * s, stroke=10)
        pop_lines(im, [[('관중을 사면', WHITE)], [('계단', ORANGE), ('으로 걸어 들어와요', WHITE)]], i, y0=130, size=96)
        sub(im, [('한 명씩 늘리면 순간이동 같아서 → 로그 비례로 채움', MUTE)], 1220, 40)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1)]
    ev += [(bf - A, 'buy', 0) for bf, *_ in WALK['buys'] if A <= bf < A + N]
    hits_in('walkin', A, N, 0, ev)
    cr += [(0, .12, -1), (N - 1, .45, -1)]

# ---------------- S3 icon colours ----------------
def fan_pal():
    P = {'R': '#e0453a', 'W': '#f6f2ea', 's': '#ffd0a6', 'k': '#23233a', 'h': '#7a4422', 'N': '#2c3d8c', 'B': '#3566d6', 'd': '#3a3a48', 'P': '#ff8aa8'}
    return {k: tuple(int(int(v[i:i + 2], 16) * .86) for i in (1, 3, 5)) for k, v in P.items()}
PAL = fan_pal()
SPR = {'kid': ['.R.', '.s.', 'WRW', 'WWW'], 'student': ['.k.', '.s.', 'WNW', 'NNN'], 'worker': ['.h.', '.s.', 'dWd', 'dNd'],
       'family': ['.B.', '.s.', 'NNN', 'NNN'], 'leader': ['.R.', '.s.', 'RWR', 'RRR'], 'season': ['.B.', '.s.', 'RWR', 'NNN']}
LABEL = {'kid': '꼬마 팬', 'student': '대학생', 'worker': '직장인', 'family': '가족', 'leader': '응원단장', 'season': '시즌권'}
def fan_img(k, s=26):
    im = Image.new('RGBA', (3 * s, 4 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, rowp in enumerate(SPR[k]):
        for i, ch in enumerate(rowp):
            if ch != '.': d.rectangle((i * s, j * s, i * s + s - 1, j * s + s - 1), fill=PAL[ch])
    return im
def s3(ev, cr):
    keys = list(SPR); N = 120
    strip = canvas(C('full', 40), (70, 48, 250, 78), 6)
    for i in range(N):
        im = bg(); d = ImageDraw.Draw(im)
        pop_lines(im, [[('아이콘 색 그대로', WHITE)], [('응원복', ORANGE), ('을 맞춰 입어요', WHITE)]], i, y0=130, size=96)
        for n, k in enumerate(keys):
            t = i - 8 - n * 4
            if t < 0: continue
            s = ease_pop(t / 7); r, c = divmod(n, 3)
            cx, y = 190 + c * 350, 470 + r * 480
            d.rounded_rectangle((cx - 160, y, cx + 160, y + 440), 24, fill=(24, 38, 64))
            ic = Image.open(f'{ROOT}/icons/crowd/{k}.png').convert('RGBA'); sz = int(192 * s)
            ic = ic.resize((sz, sz), Image.NEAREST); im.paste(ic, (cx - sz // 2, y + 20 + (192 - sz) // 2), ic)
            d.polygon([(cx - 18, y + 222), (cx + 18, y + 222), (cx, y + 244)], fill=ORANGE)
            fi = fan_img(k); im.paste(fi, (cx - fi.width // 2, y + 256), fi)
            rich(d, cx, y + 378, [(LABEL[k], WHITE)], 40, stroke=6, bold=True)
        if i >= 40:
            im.paste(strip, (0, 1480)); sub(im, [('나머지 절반은 ', MUTE), ('일반 관중', WHITE), (' → 색이 뭉치지 않게 섞어 앉힘', MUTE)], 1680, 38)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1)] + [(8 + n * 4, 'tick', n) for n in range(6)]
    cr += [(0, .5, -1), (N - 1, .55, -1)]

# ---------------- S4 cheer tiers ----------------
TIERS = [('t600', 10, 600, [('박수', ORANGE), ('가 터지고', WHITE)], '만석 이후엔 더 채우는 대신 더 시끄럽게'),
         ('t900', 10, 900, [('응원봉', ORANGE), ('이 반짝이고', WHITE)], '산 관중 위로 빨강·노랑 불빛'),
         ('t1200', 60, 1200, [('파도타기', ORANGE), (' 시작', WHITE)], '13초마다 왼쪽에서 오른쪽으로'),
         ('t1800', 30, 1800, [('홈런엔 ', WHITE), ('꽃가루', ORANGE)], '파도타기도 더 자주')]
def s4(ev, cr):
    Y, L = 600, 75
    for t, (clip, a, n, line, sb) in enumerate(TIERS):
        s0 = t * L
        for i in range(L):
            im = bg()
            im.paste((canvas(C(clip, a + i), Z, 9) if clip == 't1200' else canvas(C(clip, a + i), Z12, 12)), (0, Y))
            pop_lines(im, [line], i, y0=290, size=108, small=[(f'응원 단계 {t + 1}/4', YELLOW)])
            counter(im, n, 120)
            sub(im, [(sb, MUTE)], 1380, 46)
            # tier dots
            d = ImageDraw.Draw(im)
            for k in range(4):
                x = W / 2 - 105 + k * 70
                d.ellipse((x - 16, 1500, x + 16, 1532), fill=ORANGE if k <= t else (40, 58, 92))
            yield im
        ev += [(s0, 'pop', t), (s0, 'tierup', t)]
        hits_in(clip, a, L, s0, ev)
        if clip in ('t1200', 't1800'):
            ev.append((s0 + max(0, 80 - a - 6), 'wave', 0))
        cr += [(s0, .85 + .05 * t, t), (s0 + L - 1, .85 + .05 * t, t)]

# ---------------- S5 scoreboard home run ----------------
def s5(ev, cr):
    for i in range(90):
        im = bg()
        im.paste(canvas(C('t900', i), (100, 8, 220, 48), 9), (0, 520))
        frame_border(im, 0, 520, 1080, 360, wd=0)
        im.paste(canvas(C('t900', i), FULL, 4).crop((0, 0, 1080, 760)), (0, 1000))
        pop_lines(im, [[('홈런은 ', WHITE), ('전광판', ORANGE), ('에', WHITE)], [('번 코인까지', WHITE)]], i, y0=150, size=104)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1)]
    hits_in('t900', 0, 90, 0, ev)
    cr += [(0, .9, 1), (89, .9, 1)]

# ---------------- S6 end ----------------
def s6(ev, cr):
    base = canvas(C('t1800', 150), FULL, 4).resize((int(1080 * 1920 / 800), 1920)).crop((0, 0, 1080, 1920))
    base = ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(14))).enhance(0.35)
    for i in range(90):
        im = base.copy(); d = ImageDraw.Draw(im)
        s = ease_pop(i / 10)
        rich(d, W / 2, 560 + (1 - s) * 40, [('베어', WHITE), ('볼', RED)], 190 * s, stroke=14)
        if i >= 10: rich(d, W / 2, 820, [('곰 타자 vs 펭귄 수비팀', WHITE)], 62, stroke=8, bold=True)
        if i >= 22:
            tag(im, '다음 편', W / 2, 1010, size=50, center=True)
            rich(d, W / 2, 1120, [('시즌이 끝나면', WHITE)], 76, stroke=9)
            rich(d, W / 2, 1225, [('계약서', ORANGE), ('가 온다', WHITE)], 76, stroke=9)
        yield im
    ev += [(0, 'jingle', 0)]
    cr += [(0, .7, -1), (60, 0, -1), (89, 0, -1)]

SCENES = [('s1', s1), ('s2', s2), ('s3', s3), ('s4', s4), ('s5', s5), ('s6', s6)]

def audio(starts, total):
    dur = total / FPS; mx = Mix(dur); n = mx.N
    music(mx, 0, starts['s6'] / FPS - .1, gain=.5)
    # murmur bed: soft band-limited noise, level interpolated from the scenes' keyframes
    keys = sorted((starts[s] + f, lv, tr) for s, lst in CROWD for f, lv, tr in lst)
    tt = np.arange(n) / SR * FPS
    lvl = np.interp(tt, [k[0] for k in keys], [k[1] for k in keys])
    bedL = band(_rng_noise(n, 1), 300, 1100); bedR = band(_rng_noise(n, 2), 300, 1100)
    wob = 0.75 + 0.25 * np.interp(np.arange(n), np.arange(0, n, SR // 3), np.random.default_rng(4).random(len(range(0, n, SR // 3))))
    g = 0.5 / max(1e-9, np.abs(bedL).max())
    mx.L += bedL * lvl * wob * g * .55; mx.R += bedR * lvl * wob * g * .55
    # claps: scattered short clicks, rate by tier
    rng = np.random.default_rng(9)
    for k in range(len(keys) - 1):
        f0, _, tr = keys[k]; f1 = keys[k + 1][0]
        if tr < 0: continue
        t = f0 / FPS
        while t < f1 / FPS:
            mx.add(band(noise(.03), 1400, 4000) * env(int(.03 * SR), .001, .008), t, .1 + .03 * tr, rng.uniform(-.8, .8))
            t += 1 / [6, 9, 11, 13][tr] * rng.uniform(.3, 1.7)
    for name, evs in SND:
        t0 = starts[name]
        for e in evs:
            f, kind = e[0], e[1]; arg = e[2] if len(e) > 2 else 0; t = (t0 + f) / FPS
            if kind == 'pop': blip(mx, t, [659, 784, 1047, 1319][arg % 4])
            elif kind == 'tick': blip(mx, t, 1047 + arg * 90, .6)
            elif kind == 'whoosh': whoosh(mx, t)
            elif kind == 'buy': buy(mx, t)
            elif kind == 'hit': crack(mx, t, .7)
            elif kind == 'hr':
                crack(mx, t); hr_ding(mx, t, .8)
                r = band(noise(2.2), 400, 1400); mx.add(r * env(len(r), .25) * np.linspace(1, 0, len(r)) ** 1.5 * .5, t + .05)
            elif kind == 'wave':
                for p in (-.7, 0, .7):
                    w = band(noise(1.6), 450, 900); mx.add(w * np.sin(np.linspace(0, np.pi, len(w))) * .35, t + (p + .7) * .9, 1, p)
            elif kind == 'tierup':
                for q, fr in enumerate([784, 988, 1175]): blip(mx, t + .05 + q * .06, fr + arg * 60, .7)
            elif kind == 'jingle': jingle(mx, t + .3)
    mx.write(f'{OUT}/audio.wav')

def _rng_noise(n, seed):
    r = np.random.default_rng(seed); x = r.uniform(-1, 1, n)
    return lp(x, 3)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        os.makedirs(f'{OUT}/stills', exist_ok=True)
        picks = {'s1': [20, 80], 's2': [30, 150], 's3': [100], 's4': [40, 115, 190, 270], 's5': [50], 's6': [60]}
        for name, fn in SCENES:
            for i, im in enumerate(fn([], [])):
                if i in picks[name]: im.save(f'{OUT}/stills/{name}_{i:03d}.jpg', quality=85)
                if i >= max(picks[name]): break
    else:
        starts, files, tot = {}, [], 0
        for name, fn in SCENES:
            ev, cr = [], []; sc = Scene(f'{OUT}/{name}.mp4')
            for im in fn(ev, cr): sc.add(im)
            starts[name] = tot; tot += sc.close(); files.append(f'{OUT}/{name}.mp4'); SND.append((name, ev)); CROWD.append((name, cr))
            print(name, tot, flush=True)
        concat(files, f'{OUT}/video.mp4'); audio(starts, tot)
        mux(f'{OUT}/video.mp4', f'{OUT}/audio.wav', f'{ROOT}/bearball-devlog-03.mp4')
        print('done', tot / FPS)
