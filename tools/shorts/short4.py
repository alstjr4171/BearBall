"""Bearball dev-log #4: season end, the contract, the 인지도 tree.  usage: python3 short4.py [stills|render]"""
import sys, os, json
from common import *

OUT = f'{HERE}/out4'; os.makedirs(OUT, exist_ok=True)
SND = []
PH_S, PH_X, PH_Y = .78, (W - int(1080 * .78)) // 2, 405       # whole-phone framing
FIELD = (0, 0, 1080, 1040); FY = 470                          # field crop framing

def ev(clip): return json.load(open(f'{HERE}/cap/{clip}/events.json'))
def phone(clip, f):
    im = Image.open(P(clip, f)).convert('RGB')
    return im.resize((int(1080 * PH_S), int(1920 * PH_S)), Image.LANCZOS)
def field(clip, f): return Image.open(P(clip, f)).convert('RGB').crop(FIELD)
def sub(im, parts, y, size=50):
    rich(ImageDraw.Draw(im), W / 2, y, parts, size, stroke=8, bold=True)
def tap_rings(im, clip, f, a):
    d = ImageDraw.Draw(im)
    for tf, sel, r in ev(clip)['taps']:
        k = f - tf
        if r and 0 <= k < 14:
            x, y = PH_X + r[0] * 3 * PH_S, PH_Y + r[1] * 3 * PH_S; rr = 26 + k * 6; al = 1 - k / 14
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=ORANGE, width=max(3, int(10 * al)))
def hits_in(clip, a, n, s, out):
    for h in ev(clip)['hits']:
        if a <= h['f'] < a + n: out.append((s + h['f'] - a, 'hr' if h['hr'] else 'hit'))
def framed(im, p, x, y):
    frame_border(im, x, y, p.width, p.height, wd=6); im.paste(p, (x, y))

# 1 hook: the 5th win ends the season
def s1(e):
    A, N = 10, 66
    for i in range(N):
        im = bg(); framed(im, field('end5', A + i), 0, FY)
        pop_lines(im, [[('5승', ORANGE), ('을 채우면', WHITE)], [('시즌 종료!', WHITE)]], i, y0=90, size=104, small=[('베어볼 개발일지 #4', YELLOW)])
        yield im
    e += [(0, 'pop', 0), (5, 'pop', 1)]; hits_in('end5', A, N, 0, e)
    e.append((28 - A, 'win', 0))

# 2 the contract arrives
def s2(e):
    A, N = 80, 62
    for i in range(N):
        im = bg(); framed(im, phone('end5', A + i), PH_X, PH_Y)
        pop_lines(im, [[('구단에서', WHITE)], [('계약서', ORANGE), ('가 도착', WHITE)]], i, y0=110, size=104)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1)]

# 3 or keep playing
def s3(e):
    A, N = 8, 52
    for i in range(N):
        im = bg(); framed(im, field('sign7', A + i), 0, FY)
        pop_lines(im, [[('바로 서명? ', WHITE), ('더 뛰기?', ORANGE)]], i, y0=170, size=100)
        if i >= 16: sub(im, [('최고 기록을 넘길수록 인지도가 커져요', MUTE)], 1560, 46)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0)]; hits_in('sign7', A, N, 0, e); e.append((21 - A, 'win', 0))

# 4 seven wins: +14, then sign with a stamp
def s4(e):
    A, N = 94, 108
    for i in range(N):
        f = A + i; im = bg(); framed(im, phone('sign7', f), PH_X, PH_Y); tap_rings(im, 'sign7', f, A)
        if f < 165:
            pop_lines(im, [[('7승', ORANGE), ('에 서명하면', WHITE)], [('인지도 ', WHITE), ('+14', ORANGE)]], i, y0=110, size=104)
        else:
            j = f - 165
            pop_lines(im, [[('쾅! ', ORANGE), ('서명 완료', WHITE)]], j, y0=170, size=110)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1), (165 - A, 'stamp', 0)]

# 5 a new season starts from scratch
def s5(e):
    A, N = 200, 64
    for i in range(N):
        im = bg(); framed(im, field('sign7', A + i), 0, FY)
        pop_lines(im, [[('2번째 시즌', ORANGE), (' 개막', WHITE)], [('관중도 코인도 처음부터', WHITE)]], i, y0=150, size=96)
        if i >= 14: sub(im, [('대신 모든 수입 ', MUTE), ('×1.7', ORANGE), (' 로 출발', MUTE)], 1560, 48)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1)]; hits_in('sign7', A, N, 0, e)

# 6 the 인지도 tree
def s6(e):
    A, N = 14, 216
    for i in range(N):
        f = A + i; im = bg(); framed(im, phone('tree', f), PH_X, PH_Y); tap_rings(im, 'tree', f, A)
        if f < 80: pop_lines(im, [[('인지도로 사는', WHITE)], [('영구 강화 ', WHITE), ('트리', ORANGE)]], f - A, y0=110, size=104)
        elif f < 128: pop_lines(im, [[('계약할수록', WHITE)], [('?', ORANGE), (' 칸이 열리고', WHITE)]], f - 80, y0=110, size=104)
        else: pop_lines(im, [[('갈래 끝엔 ', WHITE), ('★', ORANGE)], [('타격왕', ORANGE), (' 홈런 확률 +10%p', WHITE)]], f - 128, y0=110, size=96)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1), (80 - A, 'pop', 2), (128 - A, 'pop', 3)]
    for tf, sel, r in ev('tree')['taps']:
        if A <= tf < A + N:
            k = 'buy' if sel == '#t-buy' else 'tick'
            if sel == '#t-buy' and tf == 195: k = 'star'
            e.append((tf - A, k, 0))

# 7 seasons go further
ROWS = [('1번째 시즌', 7, '52분'), ('2번째 시즌', 10, '50분'), ('3번째 시즌', 12, '50분')]
def s7(e):
    N = 96
    for i in range(N):
        im = bg(); d = ImageDraw.Draw(im)
        pop_lines(im, [[('시즌을 거듭할수록', WHITE)], [('더 멀리', ORANGE)]], i, y0=210, size=110)
        for r, (lab, wins, t) in enumerate(ROWS):
            st = 14 + r * 16
            if i < st: continue
            y = 720 + r * 300
            d.rounded_rectangle((60, y, 1020, y + 240), 18, fill=(22, 37, 63))
            rich(d, 230, y + 30, [(lab, WHITE)], 50, stroke=0, bold=True)
            rich(d, 230, y + 100, [(f'약 {t}', MUTE)], 40, stroke=0, bold=True)
            k = min(wins, int((i - st) / 1.2))
            for n in range(12):
                cx, cy = 440 + (n % 6) * 72, y + 70 + (n // 6) * 80
                col = ORANGE if n < k else (40, 58, 92)
                d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=col)
            if k >= wins: rich(d, 920, y + 150, [(f'{wins}승', YELLOW)], 54, stroke=6)
        if i > 60: sub(im, [('탭 적당히 · 효율 좋게 샀을 때 시뮬레이션', MUTE)], 1700, 38)
        yield im
    e += [(0, 'whoosh', 0), (0, 'pop', 0), (5, 'pop', 1)]
    for r, (lab, wins, t) in enumerate(ROWS):
        st = 14 + r * 16
        for n in range(wins): e.append((st + int(n * 1.2) + 1, 'dot', n))

# 8 end card: play link
def s8(e):
    base = phone('tree', 230).resize((W, int(1920 * W / 842)))
    base = ImageEnhance.Brightness(base.crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(16))).enhance(.3)
    for i in range(100):
        im = base.copy(); d = ImageDraw.Draw(im)
        s = ease_pop(i / 10)
        rich(d, W / 2, 470 + (1 - s) * 40, [('베어', WHITE), ('볼', RED)], 180 * s, stroke=14)
        if i >= 10: rich(d, W / 2, 740, [('이제 누구나 플레이!', WHITE)], 80, stroke=10)
        if i >= 18:
            d.rounded_rectangle((90, 880, 990, 1000), 22, fill=ORANGE)
            rich(d, W / 2, 905, [('alstjr4171.github.io/BearBall', (29, 15, 0))], 50, stroke=0, bold=True)
        if i >= 30:
            tag(im, '다음 편', W / 2, 1150, size=50, center=True)
            rich(d, W / 2, 1260, [('스타 선수 ', ORANGE), ('입단 테스트', WHITE)], 76, stroke=9)
        yield im
    e += [(0, 'jingle', 0)]

SCENES = [('s1', s1), ('s2', s2), ('s3', s3), ('s4', s4), ('s5', s5), ('s6', s6), ('s7', s7), ('s8', s8)]

def stamp(mx, t):
    mx.add(osc('sine', 120, .25, 40) * env(int(.25 * SR), .001, .08) * .9, t)
    mx.add(lp(noise(.12), 4) * env(int(.12 * SR), .001, .04) * .6, t)
    for q, f in enumerate([523, 659, 784, 1047]):
        mx.add(osc('square', f, .14) * env(int(.14 * SR), .002, .08) * .06, t + .35 + q * .08)
def star(mx, t):
    for q, f in enumerate([784, 988, 1175, 1568]):
        mx.add(osc('square', f, .18) * env(int(.18 * SR), .002, .1) * .07, t + q * .07)
        mx.add(osc('tri', f * 2, .25) * env(int(.25 * SR), .002, .12) * .04, t + q * .07)
def winjingle(mx, t):
    for f, d, l in [(523, 0, .1), (659, .1, .1), (784, .2, .1), (1047, .3, .3)]:
        mx.add(osc('square', f, l) * env(int(l * SR), .002, l * .6) * .06, t + d)

def audio(starts, total):
    mx = Mix(total / FPS); end = starts['s8'] / FPS
    music(mx, 0, end - .1, gain=.75)
    for name, evs in SND:
        t0 = starts[name]
        for x in evs:
            f, kind = x[0], x[1]; arg = x[2] if len(x) > 2 else 0; t = (t0 + f) / FPS
            if kind == 'pop': blip(mx, t, [659, 784, 1047, 1319][arg % 4])
            elif kind == 'tick': blip(mx, t, 1175, .7)
            elif kind == 'dot': blip(mx, t, 880 + arg * 40, .45)
            elif kind == 'whoosh': whoosh(mx, t, .8)
            elif kind == 'hit': crack(mx, t, .5)
            elif kind == 'hr': crack(mx, t, .7); hr_ding(mx, t, .6)
            elif kind == 'win': winjingle(mx, t)
            elif kind == 'stamp': stamp(mx, t)
            elif kind == 'buy': buy(mx, t)
            elif kind == 'star': buy(mx, t); star(mx, t + .1)
            elif kind == 'jingle': jingle(mx, t + .3)
    mx.write(f'{OUT}/audio.wav')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        os.makedirs(f'{OUT}/stills', exist_ok=True)
        picks = {'s1': [40], 's2': [40], 's3': [30], 's4': [40, 80], 's5': [40], 's6': [60, 100, 200], 's7': [90], 's8': [80]}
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
        mux(f'{OUT}/video.mp4', f'{OUT}/audio.wav', f'{ROOT}/bearball-devlog-04.mp4')
        print('done', tot / FPS)
