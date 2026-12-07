"""Dev-log #6: the intro comic (12/7, v0.5.0). 1080x1920, 30 fps, about 35 s.
Hand-edited look on purpose: meme-style captions (Black Han Sans, thick outline, slight tilt, pop-in),
no fixed title template. Inputs: tools/gpt/sources/story/intro_6panel.png, shorts6/cap/ (cap6.py).
usage: python3 short6.py  ->  shorts6/devlog6.mp4"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import Scene, Mix, SR, osc, env, noise, lp, hp, whoosh, blip, tok, tok_hr, gold_on, hr_ding, pad_music, mux, W, H, FPS

ROOT = '/home/claude/bearball'; OUT = ROOT + '/shorts6'
BHS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'BlackHanSans-Regular.ttf')
BG = (10, 16, 30); YEL = (255, 210, 63); WHITE = (255, 255, 255); INK = (8, 10, 18)
_f = {}
def F(s):
    if s not in _f: _f[s] = ImageFont.truetype(BHS, s)
    return _f[s]

SRC = Image.open(ROOT + '/tools/gpt/sources/story/intro_6panel.png').convert('RGB')
XS = [(14, 495), (517, 1018), (1040, 1522)]; YS = [(16, 503), (520, 1007)]
def panel(n):
    x0, x1 = XS[(n - 1) % 3]; y0, y1 = YS[(n - 1) // 3]; return SRC.crop((x0 + 2, y0 + 2, x1 - 2, y1 - 2))
PANELS = {n: panel(n) for n in range(1, 7)}

def caption(lines, size=96):
    """lines: list of lines; each line is a string where [word] is yellow. Returns an RGBA image."""
    f = F(size); st = max(6, size // 9); lh = int(size * 1.18)
    parsed = []
    for ln in lines:
        parts, cur, hl = [], '', False
        for ch in ln:
            if ch in '[]':
                if cur: parts.append((cur, hl)); cur = ''
                hl = ch == '['
            else: cur += ch
        if cur: parts.append((cur, hl))
        parsed.append(parts)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    widths = [sum(d0.textlength(t, font=f) for t, _ in p) for p in parsed]
    w = int(max(widths)) + st * 4; h = lh * len(lines) + st * 4
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    for i, p in enumerate(parsed):
        x = (w - widths[i]) / 2; y = st * 2 + i * lh
        for t, hl in p:
            d.text((x, y), t, font=f, fill=YEL if hl else WHITE, stroke_width=st, stroke_fill=INK)
            x += d0.textlength(t, font=f)
    return im

def pop_scale(k):
    """0..1 frames-in progress -> scale with a small overshoot."""
    if k >= 1: return 1.0
    if k < .6: return .5 + .6 * (k / .6)
    return 1.1 - .1 * (k - .6) / .4

def put_caption(im, cap, cx, cy, t_in, t, tilt):
    k = (t - t_in) / 0.22
    if k < 0: return
    s = pop_scale(k)
    c = cap.rotate(tilt, resample=Image.BICUBIC, expand=True)
    c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BICUBIC)
    im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

def bgframe():
    im = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(13, 21, 38, 255))
    return im

def ease_out_back(k):
    k = min(1, max(0, k)); c = 1.4; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------------- timeline ----------------
T_HOOK, T_COMIC, PAN = 0.0, 3.2, 3.5
T_GAME = T_COMIC + 6 * PAN          # 24.2
T_PLAY = T_GAME + 4.6               # 28.8
T_END = T_PLAY + 4.2                # 33.0
DUR = T_END + 2.8                   # 35.8
FROM = {1: (0, -900, -6), 2: (1100, 0, 5), 3: (0, 0, 0), 4: (0, 1100, 4), 5: (-1100, 0, -5), 6: (0, 0, 0)}
CAPS = {1: (['원래 구장 [마스코트] 알바생'], -2),
        2: (['근데 꼬마한테', '[파울볼]이 날아옴'], 2),
        3: (['장난감 배트로 쳤더니', '[장외홈런]'], -2),
        4: (['감독님 (진짜 곰)', '"곰은 원래 [거포]지"'], 1.5),
        5: (['벗으려는데', '[지퍼]가 안 열림'], -2.5),
        6: (['그렇게 [곰 선수]가 됨'], 1.5)}
random.seed(6)
CAPIM = {n: caption(l, 92) for n, (l, _) in CAPS.items()}
HOOK1 = caption(['우리 게임 곰 타자'], 100); HOOK2 = caption(['사실 [사람]임'], 170)
GAME1 = caption(['게임 처음 켜면', '[이 만화]부터 나옴'], 90); GAME2 = caption(['그리고 오늘도 출근'], 92)
END1 = caption(['다음 편'], 70); END2 = caption(['[업적 43개] 만든 썰'], 104)
INTRO_END = Image.open(OUT + '/cap/intro_end.png').convert('RGBA')
GFRAMES = sorted(os.listdir(OUT + '/cap/game'))
BAT = Image.open(ROOT + '/sprites/batter.png').convert('RGBA')

def shake(t, t0, amp=18, dur=.28):
    if not (t0 <= t < t0 + dur): return 0, 0
    k = 1 - (t - t0) / dur; return int(math.sin(t * 90) * amp * k), int(math.cos(t * 70) * amp * .6 * k)

def frame(t):
    im = bgframe()
    if t < T_COMIC:                                  # hook
        if t < 1.55:
            p = PANELS[6]; s = 2.3 + t * .06; pw = int(p.width * s)
            pi = p.resize((pw, int(p.height * s)), Image.LANCZOS)
            im.paste(pi, ((W - pw) // 2, 620 - pi.height // 2 + 300))
            put_caption(im, HOOK1, W / 2, 300, .15, t, -2)
        else:
            p = PANELS[5]; z = p.crop((318, 0, 497, 170)); s = 1000 / z.width * (1 + (t - 1.55) * .04)
            zi = z.resize((int(z.width * s), int(z.height * s)), Image.LANCZOS)
            dx, dy = shake(t, 1.55, 24)
            im.paste(zi, ((W - zi.width) // 2 + dx, 860 - zi.height // 2 + dy))
            put_caption(im, HOOK2, W / 2, 1560, 1.6, t, 3)
    elif t < T_GAME:                                 # comic panels
        n = int((t - T_COMIC) // PAN) + 1; lt = t - T_COMIC - (n - 1) * PAN
        p = PANELS[n]; base = 1000 / p.width
        kb = 1 + lt * .018
        fx, fy, rot = FROM[n]
        if n in (3, 6):
            k = min(1, lt / .22); s = base * kb * (1.6 - .6 * ease_out_back(k) if n == 3 else .55 + .45 * ease_out_back(min(1, lt / .32)))
            ox = oy = 0; r = 0
        else:
            k = ease_out_back(min(1, lt / .34)); s = base * kb; ox = fx * (1 - k); oy = fy * (1 - k); r = rot * (1 - k)
        pi = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS).convert('RGBA')
        fr = Image.new('RGBA', (pi.width + 16, pi.height + 16), (243, 239, 226, 255)); fr.alpha_composite(pi, (8, 8))
        if r: fr = fr.rotate(r, resample=Image.BICUBIC, expand=True)
        dx, dy = shake(t, T_COMIC + 2 * PAN, 22) if n == 3 else (shake(t, T_COMIC + 4 * PAN + .9, 12) if n == 5 else (0, 0))
        px, py = int(W / 2 - fr.width / 2 + ox + dx), int(820 - fr.height / 2 + oy + dy)
        im.alpha_composite(fr, (px, py))
        if n == 3 and lt < .2:
            im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(230 * (1 - lt / .2)))))
        if n == 5 and .9 <= lt < 1.4:                # paw stamp burst
            k = (lt - .9) / .5; d = ImageDraw.Draw(im); R = int(60 + 140 * k); a = int(255 * (1 - k))
            cx, cy = px + 8 + pi.width * .44, py + 8 + pi.height * .86
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 90, 74, a), width=14)
        cap, tilt = CAPS[n]; put_caption(im, CAPIM[n], W / 2, 1460, T_COMIC + (n - 1) * PAN + .3, t, tilt)
    elif t < T_PLAY:                                 # the real in-game page
        lt = t - T_GAME; sc = .8
        g = INTRO_END.resize((int(W * sc), int(H * sc)), Image.LANCZOS)
        gx, gy = (W - g.width) // 2, 360
        d = ImageDraw.Draw(im); d.rounded_rectangle((gx - 14, gy - 14, gx + g.width + 14, gy + g.height + 14), 40, fill=(30, 34, 44, 255))
        im.alpha_composite(g, (gx, gy))
        put_caption(im, GAME1, W / 2, 185, T_GAME + .25, t, -1.5)
        tp = T_PLAY - .9                             # tap on PLAY BALL
        if t >= tp:
            k = (t - tp) / .5; d = ImageDraw.Draw(im); cx, cy = W / 2, gy + 1782 * sc
            R = int(40 + 110 * min(1, k)); a = int(255 * max(0, 1 - k))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255, a), width=10)
            if k < .35: d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(255, 255, 255, 170))
    elif t < T_END:                                  # gameplay right after
        lt = t - T_PLAY; i = min(len(GFRAMES) - 1, int(lt * 13.3))
        g = Image.open(f'{OUT}/cap/game/{GFRAMES[i]}').convert('RGBA'); im.alpha_composite(g)
        if lt < .25: im.alpha_composite(Image.new('RGBA', (W, H), (10, 16, 30, int(255 * (1 - lt / .25)))))
        put_caption(im, GAME2, W / 2, 1180, T_PLAY + .5, t, 2)
    else:                                            # next time
        lt = t - T_END
        fr = int(t * 8) % 8; b = BAT.crop((fr * 80, 0, fr * 80 + 80, 54)).resize((80 * 9, 54 * 9), Image.NEAREST)
        im.alpha_composite(b, ((W - b.width) // 2 + 40, 520))
        put_caption(im, END1, W / 2, 1190, T_END + .15, t, -2)
        put_caption(im, END2, W / 2, 1320, T_END + .4, t, 1.5)
    return im.convert('RGB')

def stamp(mx, t):
    mx.add(osc('sine', 120, .18, 45) * env(int(.18 * SR), .001, .06) * .55, t)
    mx.add(lp(noise(.07), 6) * env(int(.07 * SR), .001, .02) * .4, t)
    mx.add(osc('square', 523, .12) * env(int(.12 * SR), .002, .05) * .05, t + .3)
    mx.add(osc('square', 784, .25) * env(int(.25 * SR), .002, .1) * .05, t + .42)

def audio(path):
    mx = Mix(DUR)
    pad_music(mx, 0, DUR, gain=.55)
    blip(mx, .15, 784); blip(mx, .28, 988)
    mx.add(osc('sine', 90, .5, 40) * env(int(.5 * SR), .001, .2) * .5, 1.55); hr_ding(mx, 1.45, 1.4)
    for n in range(1, 7):
        t0 = T_COMIC + (n - 1) * PAN
        if n not in (3, 6): whoosh(mx, t0 - .08, 1.3)
        if n == 2: blip(mx, t0 + .5, 1175); blip(mx, t0 + .62, 1175)
        if n == 3: tok_hr(mx, t0); mx.add(osc('sine', 70, .6, 35) * env(int(.6 * SR), .001, .25) * .5, t0)
        if n == 4: gold_on(mx, t0 + .3)
        if n == 5: stamp(mx, t0 + .9)
        if n == 6: whoosh(mx, t0 - .1, .8); hr_ding(mx, t0, 1.2)
    whoosh(mx, T_GAME - .1, 1.0); tok(mx, T_PLAY - .9, 1.0)
    for k in range(6): tok(mx, T_PLAY + .6 + k * .55, .7)
    tok_hr(mx, T_PLAY + 2.3)
    blip(mx, T_END + .15, 659); blip(mx, T_END + .4, 988)
    mx.write(path, fade=1.0)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sc = Scene(OUT + '/v6.mp4'); n = int(DUR * FPS)
    for i in range(n): sc.add(frame(i / FPS))
    sc.close(); audio(OUT + '/a6.wav'); mux(OUT + '/v6.mp4', OUT + '/a6.wav', OUT + '/devlog6.mp4')
    for t, name in ((0.9, 'f_hook1'), (2.4, 'f_hook2'), (T_COMIC + 2.1, 'f_p1'), (T_COMIC + 2 * PAN + 1.5, 'f_p3'), (T_COMIC + 4 * PAN + 1.2, 'f_p5'),
                    (T_GAME + 2, 'f_game'), (T_PLAY + 2, 'f_play'), (T_END + 1.5, 'f_end')):
        frame(t).save(f'{OUT}/{name}.png')
    print('frames', n, 'dur', DUR)
