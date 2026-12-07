"""Dev-log #7: achievements (12/7). Told as a chat between a friend (left, gray) and me (right, yellow),
over the real records-tab grid: tiles light up, hidden ones flip open. 1080x1920, 30 fps.
Inputs: shorts7/cap/{none,all}.png + tiles.json (cap7.py).  usage: python3 short7.py -> shorts7/devlog7.mp4"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from common import Scene, Mix, SR, osc, env, noise, lp, blip, gold_chime, hr_ding, pad_music, mux, font, W, H, FPS

ROOT = '/home/claude/bearball'; OUT = ROOT + '/shorts7'; CAP = OUT + '/cap'
BG = (11, 17, 31); CHAT_BG = (16, 23, 40)
NONE = Image.open(CAP + '/none.png').convert('RGB'); ALL = Image.open(CAP + '/all.png').convert('RGB')
TJ = json.load(open(CAP + '/tiles.json')); SC = TJ['scale']; Y0 = TJ['y0']
TILES = {t[0]: (int(t[1] * SC), int((t[2] - Y0) * SC), int(t[3] * SC), int(t[4] * SC), t[5]) for t in TJ['tiles']}
ORDER = [t[0] for t in TJ['tiles']]
VISIBLE = [k for k in ORDER if not TILES[k][4]]
NT = len(ORDER)

# ---------------- script ----------------
F, M = 'F', 'M'
MSGS = [(.3, F, '게임에 업적 넣었다며'), (1.3, M, f'ㅇㅇ {NT}개'),
        (4.9, F, '다 깨면 뭐 줌?'), (5.9, M, '하나당 수입 +1%'),
        (7.3, F, '근데 저 ??? 는 뭐임'), (8.5, M, '숨은 업적 7개'),
        (9.7, F, '뭔데 알려줘'), (10.7, M, '3개만 알려줌'),
        (11.9, M, '1. 엄청 빠르게 100번 연타'), (14.3, M, '2. 새벽 2~5시에 켜 두기'), (16.7, M, '3. 탭 한 번도 안 하고 5승'),
        (19.1, F, '나머지 4개는?'), (20.1, M, '직접 찾아 ㅋㅋ'),
        (21.7, F, '근데 지퍼는 왜 ㅋㅋ'), (22.8, M, '곰 타자가 사실 탈 쓴 사람임'),
        (24.6, F, '다음엔 뭐 만듦?'), (25.6, M, '스타 선수 영입')]
LIGHT0, LIGHT_DT = 1.8, .068
REVEAL = [(12.3, 'h_zip', '지퍼가 좀…'), (14.7, 'h_night', '밤샘 야구'), (17.1, 'h_notap', '손 놓고 보기')]
ZOOM_IN, ZOOM_OUT = 7.7, 20.5
DUR = 28.4

# ---------------- chat ----------------
FT = font(46, True); FS = font(30, True)
def bubble(who, text):
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); tw = d0.textlength(text, font=FT)
    w, h = int(tw + 64), 96
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    if who == M: d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=(255, 210, 63)); col = (40, 28, 0)
    else: d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=(44, 54, 78)); col = (236, 240, 250)
    d.text((32, h / 2), text, font=FT, fill=col, anchor='lm'); return im
BUB = [bubble(w, t) for _, w, t in MSGS]
TYPING = bubble(F, '• • •')
GAP = 22; CHAT_TOP, CHAT_BOT = 70, 640

def chat(im, t):
    shown = [i for i, (tt, _, _) in enumerate(MSGS) if t >= tt]
    typing = next((i for i, (tt, w, _) in enumerate(MSGS) if w == F and tt - .55 <= t < tt), None)
    items = [(BUB[i], MSGS[i][1], MSGS[i][0]) for i in shown]
    if typing is not None: items.append((TYPING, F, None))
    hs = [b.height + GAP for b, _, _ in items]; total = sum(hs)
    # smooth scroll: target offset keeps the newest bubble inside the area
    over = max(0, total - (CHAT_BOT - CHAT_TOP))
    y = CHAT_TOP - over
    if items:   # ease the last push
        last_t = items[-1][2]
        if last_t is not None and t - last_t < .18 and over > 0: y += int(hs[-1] * (1 - (t - last_t) / .18))
    for (b, who, tt), hh in zip(items, hs):
        k = 1 if tt is None else min(1, (t - tt) / .16)
        s = .8 + .2 * k
        bb = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.BICUBIC) if k < 1 else b
        x = 60 if who == F else W - 60 - bb.width
        if y + bb.height > CHAT_TOP - 40: im.alpha_composite(bb, (x, int(y + (b.height - bb.height) / 2 + (1 - k) * 20)))
        y += hh
    # fade the top edge so old bubbles slide away under it
    fade = Image.new('RGBA', (W, 70)); fd = ImageDraw.Draw(fade)
    for i in range(70): fd.line((0, i, W, i), fill=CHAT_BG + (int(255 * (1 - i / 70)),))
    im.alpha_composite(fade, (0, 0))

# ---------------- grid ----------------
def lit_count(t): return 0 if t < LIGHT0 else min(len(VISIBLE), int((t - LIGHT0) / LIGHT_DT) + 1)
def grid(t):
    g = NONE.copy(); n = lit_count(t)
    for k in VISIBLE[:n]:
        x, y, w, h, _ = TILES[k]; g.paste(ALL.crop((x - 6, y - 6, x + w + 6, y + h + 6)), (x - 6, y - 6))
    for rt, k, _ in REVEAL:
        if t < rt: continue
        x, y, w, h, _ = TILES[k]; lt = t - rt
        if lt < .3:      # flip: shrink the ??? tile, grow the real one
            src = NONE if lt < .15 else ALL; ph = lt / .15 if lt < .15 else (lt - .15) / .15
            sx = (1 - ph) if lt < .15 else ph
            g.paste(BG_TILE(w, h), (x - 6, y - 6))
            tile = src.crop((x - 6, y - 6, x + w + 6, y + h + 6)); tw = max(1, int(tile.width * sx))
            g.paste(tile.resize((tw, tile.height)), (x - 6 + (tile.width - tw) // 2, y - 6))
        else: g.paste(ALL.crop((x - 6, y - 6, x + w + 6, y + h + 6)), (x - 6, y - 6))
    d = ImageDraw.Draw(g); hit = n + sum(1 for rt, _, _ in REVEAL if t >= rt)
    d.rectangle((30, 20, 1000, 120), fill=(16, 27, 48))
    pulse = 5.9 <= t < 7.0
    d.text((42, 70), f'업적 {hit}/{NT} · 모든 수입 +{hit}%', font=font(44 if not pulse else 50, True), fill=(255, 210, 63) if pulse else (143, 160, 196), anchor='lm')
    return g
def BG_TILE(w, h): return Image.new('RGB', (w + 12, h + 12), (16, 27, 48))

def ease(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)
XS0 = min(TILES[k][0] for k in ORDER); XS1 = max(TILES[k][0] + TILES[k][2] for k in ORDER)
GCX = (XS0 + XS1) / 2; SB = 1000 / (XS1 - XS0 + 40)
HID = [k for k in ORDER if TILES[k][4]]
HY0 = min(TILES[k][1] for k in HID); HY1 = max(TILES[k][1] + TILES[k][3] for k in HID)
RH_ = H - 680
TOP = RH_ / 2 / SB                       # view centre that shows the header at the top
BOT = NONE.height - RH_ / 2 / SB
FULL = min(1000 / (XS1 - XS0 + 40), RH_ / (NONE.height + 40))
def _follow(t):
    n = lit_count(t)
    if n == 0: return TOP
    x, y, w, h, _ = TILES[VISIBLE[n - 1]]
    return max(TOP, min(BOT, y + h / 2 - RH_ / 2 / SB + 260))
LIGHT1 = LIGHT0 + len(VISIBLE) * LIGHT_DT
KEYS = [(0, SB, GCX, TOP), (LIGHT1 + .3, SB, GCX, None), (5.3, SB, GCX, TOP),
        (ZOOM_IN, SB, GCX, TOP), (ZOOM_IN + .6, SB * 1.25, GCX, (HY0 + HY1) / 2),
        (ZOOM_OUT, SB * 1.25, GCX, (HY0 + HY1) / 2), (ZOOM_OUT + .7, FULL, GCX, NONE.height / 2)]
def camera(t):
    s, x, y = _camera(t); h = RH_ / 2 / s
    return s, x, max(h - 10, min(NONE.height - h + 10, y))
def _camera(t):
    if t < LIGHT1 + .3: return SB, GCX, _follow(t)
    for (t0, s0, x0, y0), (t1, s1, x1, y1) in zip(KEYS, KEYS[1:]):
        if t0 <= t < t1:
            y0 = _follow(LIGHT1) if y0 is None else y0; k = ease((t - t0) / max(.01, min(t1 - t0, .7)))
            return s0 + (s1 - s0) * k, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    _, s1, x1, y1 = KEYS[-1]; return s1, x1, y1

RX0, RY0, RW, RH = 0, 680, W, H - 680
def view(im, t):
    g = grid(t); s, cx, cy = camera(t)
    sw, sh = RW / s, RH / s; box = (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2)
    canvas = Image.new('RGB', (int(sw) + 2, int(sh) + 2), (16, 27, 48))
    canvas.paste(g, (int(-box[0]), int(-box[1])))
    v = canvas.resize((RW, RH), Image.LANCZOS)
    im.paste(v, (RX0, RY0))
    d = ImageDraw.Draw(im, 'RGBA')
    for rt, k, name in REVEAL:           # ring + name tag on the revealed tile
        if not (rt <= t < rt + 2.2): continue
        x, y, w, h, _ = TILES[k]; lt = t - rt
        px = RX0 + (x + w / 2 - box[0]) * s; py = RY0 + (y + h / 2 - box[1]) * s; r = w * s * .62
        if lt < .6:
            rr = r * (1 + lt * 1.6); a = int(255 * (1 - lt / .6)); d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=(255, 210, 63, a), width=10)
        if lt > .25:
            f = font(48, True); tw = d.textlength(name, font=f)
            bx0, by0 = max(20, min(W - tw - 60, px - tw / 2 - 20)), py - r - 110
            d.rounded_rectangle((bx0, by0, bx0 + tw + 40, by0 + 76), 18, fill=(255, 210, 63, 245))
            d.text((bx0 + 20, by0 + 38), name, font=f, fill=(40, 28, 0), anchor='lm')
    d.line((0, RY0, W, RY0), fill=(40, 52, 80), width=3)

def frame(t):
    im = Image.new('RGBA', (W, H), CHAT_BG + (255,))
    view(im, t); chat(im, t)
    if t > DUR - 1.4:   # last beat: bear at bat
        k = min(1, (t - (DUR - 1.4)) / .3); ov = Image.new('RGBA', (W, H), BG + (int(235 * k),)); im.alpha_composite(ov)
        bat = Image.open(ROOT + '/sprites/batter.png').convert('RGBA'); fr = int(t * 8) % 8
        b = bat.crop((fr * 80, 0, fr * 80 + 80, 54)).resize((640, 432), Image.NEAREST); b.putalpha(b.getchannel('A').point(lambda a: int(a * k)))
        im.alpha_composite(b, ((W - 640) // 2 + 30, 640))
        d = ImageDraw.Draw(im); d.text((W / 2, 1200), '베어볼', font=font(90), fill=(255, 210, 63, int(255 * k)), anchor='mm')
    return im.convert('RGB')

def pop(mx, t, g=1.0):
    mx.add(osc('sine', 1250, .07, 900) * env(int(.07 * SR), .002, .03) * .22 * g, t)
def audio(path):
    mx = Mix(DUR); pad_music(mx, 0, DUR, gain=.45)
    for tt, who, _ in MSGS: pop(mx, tt, 1 if who == M else .8)
    for i in range(len(VISIBLE)): blip(mx, LIGHT0 + i * LIGHT_DT, 660 + i * 22, .5)
    for rt, _, _ in REVEAL: gold_chime(mx, rt + .15)
    hr_ding(mx, DUR - 1.6, 1.3)
    mx.write(path, fade=1.0)

if __name__ == '__main__':
    sc = Scene(OUT + '/v7.mp4'); n = int(DUR * FPS)
    for i in range(n): sc.add(frame(i / FPS))
    sc.close(); audio(OUT + '/a7.wav'); mux(OUT + '/v7.mp4', OUT + '/a7.wav', OUT + '/devlog7.mp4')
    for t, nm in ((1.0, 'f_a'), (4.6, 'f_b'), (6.3, 'f_c'), (9.0, 'f_d'), (13.2, 'f_e'), (17.8, 'f_f'), (23.5, 'f_g'), (27.9, 'f_h')):
        frame(t).save(f'{OUT}/{nm}.png')
    print('frames', n)
