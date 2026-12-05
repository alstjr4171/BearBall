"""Bearball dev-log #5 (12/6): new sounds, two-deck stadium with the whole field in view, special shop, ticker, golden ball.
usage: python3 short5.py [stills|render]"""
import sys, os, json
from common import *

OUT = f'{HERE}/out5'; os.makedirs(OUT, exist_ok=True)
SND = []
PH_S, PH_X, PH_Y = .78, (W - int(1080 * .78)) // 2, 405
FIELD = (0, 330, 1080, 1040); FY = 470

def ev(clip): return json.load(open(f'{HERE}/cap/{clip}/events.json'))
def phone(clip, f):
    return Image.open(P(clip, f)).convert('RGB').resize((int(1080 * PH_S), int(1920 * PH_S)), Image.LANCZOS)
def field(clip, f): return Image.open(P(clip, f)).convert('RGB').crop(FIELD)
ZX, ZS = 180, 1.5                                             # zoomed field: phone x 180..900, y 330..1040, x1.5
def zfield(clip, f): return Image.open(P(clip, f)).convert('RGB').crop((ZX, 330, ZX + 720, 1040)).resize((1080, 1065), Image.LANCZOS)
def sub(im, parts, y, size=50): rich(ImageDraw.Draw(im), W / 2, y, parts, size, stroke=8, bold=True)
def framed(im, p, x, y): frame_border(im, x, y, p.width, p.height, wd=6); im.paste(p, (x, y))
def ring(im, x, y, k):
    if 0 <= k < 14:
        d = ImageDraw.Draw(im); rr = 26 + k * 6
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=ORANGE, width=max(3, int(10 * (1 - k / 14))))
def phone_rings(im, clip, f):
    for tf, sel, r in ev(clip)['taps']:
        if r and sel != 'tap': ring(im, PH_X + r[0] * 3 * PH_S, PH_Y + r[1] * 3 * PH_S, f - tf)
def hits_in(clip, a, n, s, out, kind='tok'):
    for h in ev(clip)['hits']:
        if a <= h['f'] < a + n: out.append((s + h['f'] - a, 'hr' if h['hr'] else kind))

# 1 hook: before -> after, the whole two-deck ballpark
def s1(e):
    N = 96
    for i in range(N):
        im = bg(); old = phone('end5', 2 + i % 20); new = phone('full', 10 + i)
        k = (i - 30) / 24; p = old if k <= 0 else new if k >= 1 else wipe(old, new, k)
        framed(im, p, PH_X, PH_Y)
        tag(im, '전' if k < .5 else '후', PH_X + 20, PH_Y + 20, bg=(40, 58, 92) if k < .5 else ORANGE, fg=WHITE if k < .5 else (29, 15, 0))
        pop_lines(im, [[('경기장이 ', WHITE), ('2층', ORANGE), ('으로!', WHITE)]], i, y0=170, size=108, small=[('베어볼 개발일지 #5', YELLOW)])
        yield im
    e += [(0, 'pop', 0), (30, 'whoosh', 0)]

# 2 sounds: old tick + chiptune, then the new tok + calm pad
def s2(e):
    A, N, CUT = 20, 150, 75
    for i in range(N):
        im = bg(); framed(im, zfield('full', A + i), 0, FY)
        tag(im, '전' if i < CUT else '후', 24, FY + 24, bg=(40, 58, 92) if i < CUT else ORANGE, fg=WHITE if i < CUT else (29, 15, 0))
        if i < CUT: pop_lines(im, [[('소리도 새로', WHITE)], [('딱딱한 ', WHITE), ('틱', MUTE)]], i, y0=150, size=100)
        else: pop_lines(im, [[('부드러운 ', WHITE), ('톡', ORANGE)], [('배경음은 ', WHITE), ('잔잔하게', ORANGE)]], i - CUT, y0=150, size=100)
        yield im
    e += [(0, 'pop', 0), (5, 'pop', 1), (CUT, 'whoosh', 0), (CUT, 'pop', 2), (CUT + 5, 'pop', 3), (0, 'oldmusic', CUT)]
    for h in ev('full')['hits']:
        if A <= h['f'] < A + N: x = h['f'] - A; e.append((x, ('old' if x < CUT else ('hr' if h['hr'] else 'tok'))))

# 3 the second deck, and the whole field on a phone
def s3(e):
    A, N = 30, 135
    for i in range(N):
        im = bg(); framed(im, field('full', A + i), 0, FY)
        if i >= 16 and (i // 8) % 2 == 0:
            d = ImageDraw.Draw(im); y0, y1 = FY + int(14 * 3.375 + 363 - 330) - 6, FY + int(46 * 3.375 + 363 - 330) + 6
            for x0, x1 in [(6, 372), (708, 1074)]: d.rectangle((x0, y0, x1, y1), outline=ORANGE, width=8)
        pop_lines(im, [[('관중석이 ', WHITE), ('2층', ORANGE), ('으로', WHITE)]], i, y0=200, size=110)
        if i >= 12: pop_lines(im, [[('354석 → ', WHITE), ('약 590석', ORANGE)]], i - 12, y0=1290, size=96)
        if i >= 30: sub(im, [('폰에서도 경기장 끝까지 다 보여요', MUTE)], 1480, 52)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (12, 'pop', 1)]; hits_in('full', A, N, 0, e)

# 4 special shop
def s4(e):
    A, N = 20, 110
    for i in range(N):
        f = A + i; im = bg(); framed(im, phone('shop', f), PH_X, PH_Y); phone_rings(im, 'shop', f)
        if f < 62: pop_lines(im, [[('관중 ', WHITE), ('25명', ORANGE), ('을 모으면', WHITE)], [('특별 상점', ORANGE), (' 오픈', WHITE)]], i, y0=110, size=100)
        else: pop_lines(im, [[('사면 그 관중', WHITE)], [('수입 ', WHITE), ('×2', ORANGE)]], f - 62, y0=110, size=104)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1), (62 - A, 'pop', 2), (67 - A, 'pop', 3)]
    for tf, sel, r in ev('shop')['taps']:
        if A <= tf < A + N: e.append((tf - A, 'buy', 0))
    hits_in('shop', A, N, 0, e)

# 5 the broadcast ticker (zoomed) as the space fan club arrives
def s5(e):
    A, N = 92, 78
    for i in range(N):
        f = A + i; im = bg(); p = phone('full', f)
        framed(im, p, PH_X, PH_Y + 180)
        z = Image.open(P('full', f)).convert('RGB').crop((180, 12, 1060, 92)); z = z.resize((1040, int(80 * 1040 / 880)), Image.LANCZOS)
        framed(im, z, 20, 420)
        pop_lines(im, [[('경기 상황을', WHITE)], [('중계', ORANGE), ('해 줘요', WHITE)]], i, y0=110, size=100)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1), (100 - A, 'blip', 0)]; hits_in('full', A, N, 0, e)

# 6 golden ball
def s6(e):
    A, N, C = 8, 210, 62
    tx, ty = [t for t in ev('golden')['taps'] if t[1] == 'gold'][0][2]
    for i in range(N):
        f = A + i; im = bg(); framed(im, zfield('golden', f), 0, FY)
        ring(im, (tx * 3 - ZX) * ZS, (ty * 3 - 330) * ZS + FY, f - C)
        if f < C: pop_lines(im, [[('가끔 날아오는', WHITE)], [('황금 공', YELLOW), ('을 잡아라!', WHITE)]], i, y0=150, size=100)
        else:
            pop_lines(im, [[('30초 동안', WHITE)], [('모든 수입 ', WHITE), ('×3', YELLOW)]], f - C, y0=150, size=104)
            if f - C >= 40: sub(im, [('그동안 타구도 전부 ', MUTE), ('황금색', YELLOW)], 1610, 54)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1), (11 - A, 'goldon', 0), (C - A, 'gold', 0), (C - A, 'pop', 2), (C - A + 5, 'pop', 3)]
    hits_in('golden', A, N, 0, e)

# 7 end card
def s7(e):
    base = phone('golden', 200).resize((W, int(1920 * W / 842)))
    base = ImageEnhance.Brightness(base.crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(16))).enhance(.3)
    for i in range(100):
        im = base.copy(); d = ImageDraw.Draw(im); s = ease_pop(i / 10)
        rich(d, W / 2, 470 + (1 - s) * 40, [('베어', WHITE), ('볼', RED)], 180 * s, stroke=14)
        if i >= 10: rich(d, W / 2, 740, [('지금 바로 플레이!', WHITE)], 80, stroke=10)
        if i >= 18:
            d.rounded_rectangle((90, 880, 990, 1000), 22, fill=ORANGE)
            rich(d, W / 2, 905, [('alstjr4171.github.io/BearBall', (29, 15, 0))], 50, stroke=0, bold=True)
        if i >= 30:
            tag(im, '다음 편', W / 2, 1150, size=50, center=True)
            rich(d, W / 2, 1260, [('업적', ORANGE), (' · 기록실', WHITE)], 80, stroke=9)
        yield im
    e += [(0, 'jingle', 0)]

SCENES = [('s1', s1), ('s2', s2), ('s3', s3), ('s4', s4), ('s5', s5), ('s6', s6), ('s7', s7)]

def audio(starts, total):
    mx = Mix(total / FPS); end = starts['s7'] / FPS; MG = 4.0
    s2t = starts['s2'] / FPS; cut = 75 / FPS
    pad_music(mx, 0, s2t, gain=MG)
    music(mx, s2t, s2t + cut, gain=.5)
    pad_music(mx, s2t + cut, end - .1, gain=MG)
    for name, evs in SND:
        t0 = starts[name]
        for x in evs:
            f, kind = x[0], x[1]; arg = x[2] if len(x) > 2 else 0; t = (t0 + f) / FPS
            if kind == 'pop': blip(mx, t, [659, 784, 1047, 1319][arg % 4])
            elif kind == 'blip': blip(mx, t, 1175, .7)
            elif kind == 'whoosh': whoosh(mx, t, .8)
            elif kind == 'tok': tok(mx, t)
            elif kind == 'old': old_tick(mx, t)
            elif kind == 'hr': tok_hr(mx, t)
            elif kind == 'buy': buy(mx, t)
            elif kind == 'goldon': gold_on(mx, t)
            elif kind == 'gold': gold_chime(mx, t)
            elif kind == 'jingle': jingle(mx, t + .3)
    mx.write(f'{OUT}/audio.wav')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        os.makedirs(f'{OUT}/stills', exist_ok=True)
        picks = {'s1': [20, 70], 's2': [40, 110], 's3': [60], 's4': [30, 80], 's5': [40], 's6': [30, 120], 's7': [80]}
        for name, fn in SCENES:
            for i, im in enumerate(fn([])):
                if i in picks[name]: im.save(f'{OUT}/stills/{name}_{i:03d}.jpg', quality=85)
                if i >= max(picks[name]): break
    else:
        starts, files, tot = {}, [], 0
        for name, fn in SCENES:
            e = []; sc = Scene(f'{OUT}/{name}.mp4')
            for im in fn(e): sc.add(im)
            starts[name] = tot; tot += sc.close(); files.append(f'{OUT}/{name}.mp4'); SND.append((name, e))
            print(name, tot, flush=True)
        concat(files, f'{OUT}/video.mp4'); audio(starts, tot)
        mux(f'{OUT}/video.mp4', f'{OUT}/audio.wav', f'{ROOT}/bearball-devlog-05.mp4')
        print('done', tot / FPS)
