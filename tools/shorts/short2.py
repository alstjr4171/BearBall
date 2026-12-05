"""Bearball dev-log #2: every sprite swapped for GPT-drawn pixel art.  usage: python3 short2.py [stills|render]"""
import sys, os
from common import *

OUT = f'{HERE}/out2'; os.makedirs(OUT, exist_ok=True)
FULL = (25, 0, 295, 200)          # 270x200 of the 320x200 canvas, x4 -> 1080x800
PURPLE = (90, 75, 156)
SND = []                          # (absolute frame, kind, arg)

def hits_in(clip, a, n, s, out):
    for h in hits(clip):
        if a <= h['f'] < a + n: out.append((s + h['f'] - a, 'hr' if h['hr'] else 'hit'))

def label(im, before, y):
    tag(im, 'BEFORE' if before else 'AFTER', 40, y + 30, bg=PURPLE if before else ORANGE, fg=WHITE if before else (29, 15, 0), size=44)

def sub(im, parts, y=1700, size=56):
    rich(ImageDraw.Draw(im), W / 2, y, parts, size, stroke=8, bold=True)

# ---------------- S1 hook: whole field, before -> after ----------------
def s1(ev):
    N, Y = 102, 640
    for i in range(N):
        im = bg()
        b = canvas(C('before', 40 + min(i, 40)), FULL, 4); a = canvas(C('after', 40 + i), FULL, 4)
        if i < 36: p = b
        elif i < 48: p = wipe(b, a, (i - 36) / 12)
        else: p = a
        im.paste(p, (0, Y)); label(im, i < 42, Y)
        pop_lines(im, [[('도트를 전부', WHITE)], [('갈아엎었다', ORANGE)]], i, y0=170, size=120,
                  small=[('베어볼 개발일지 #2', YELLOW)])
        sub(im, [('어제: 직접 찍은 도트', MUTE)] if i < 42 else [('오늘: ', WHITE), ('GPT', ORANGE), (' 스프라이트', WHITE)], 1520)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1), (36, 'whoosh', 0)]

# ---------------- S2 pipeline: sheet -> frames -> in game ----------------
SHEET = Image.open(f'{ROOT}/gpt/sheet_src.png').convert('RGB')
SHEET = SHEET.resize((1000, int(1000 * SHEET.height / SHEET.width)), Image.LANCZOS)
STRIP = Image.open(f'{ROOT}/sprites/batter.png').convert('RGBA')
def s2(ev):
    N = 150
    for i in range(N):
        im = bg(); d = ImageDraw.Draw(im)
        if i < 50:
            k = ease(i / 10); y = 700 + int((1 - k) * 80)
            frame_border(im, 40, y, 1000, SHEET.height); im.paste(SHEET, (40, y))
            pop_lines(im, [[('GPT', ORANGE), ('가 그린', WHITE)], [('스프라이트 시트', WHITE)]], i, y0=200)
            sub(im, [('마젠타 배경 · 8프레임 스윙', MUTE)], 1300)
        elif i < 100:
            j = i - 50
            pop_lines(im, [[('게임 해상도로', WHITE)], [('80×54', ORANGE), (' 도트 변환', WHITE)]], j, y0=200)
            for n in range(8):
                if j < 4 + n * 3: continue
                r, c = divmod(n, 3); cols = 3 if r < 2 else 2
                x = (W - (cols * 320 + (cols - 1) * 20)) // 2 + c * 340; y = 560 + r * 236
                d.rectangle((x, y, x + 319, y + 215), fill=(24, 38, 64))
                fr = STRIP.crop((n * 80, 0, n * 80 + 80, 54)).resize((320, 216), Image.NEAREST)
                im.paste(fr, (x, y), fr)
                d.text((x + 10, y + 6), str(n + 1), font=font(30, True), fill=MUTE)
            sub(im, [('잔점 없이 색만 정리해서 그대로', MUTE)], 1330)
        else:
            j = i - 100
            p = sq(C('after', 55 + j), 138, 173, 27); im.paste(p, (0, 560))
            pop_lines(im, [[('그대로', ORANGE), (' 타석에 투입', WHITE)]], j, y0=300)
            sub(im, [('흔들림 없이 발 위치 고정', MUTE)], 1700)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1), (50, 'whoosh', 0), (50, 'pop', 0), (55, 'pop', 1), (100, 'whoosh', 0), (100, 'pop', 2)]
    ev += [(50 + 4 + n * 3, 'tick', n) for n in range(8)]
    hits_in('after', 55, 50, 100, ev)

# ---------------- S3 characters, one by one ----------------
CHARS = [  # name, sub, before (cx,cy,R,start), after (cx,cy,R,start)
    ('곰 타자', '스윙 8프레임', (140, 164, 36, 10), (138, 173, 27, 50)),
    ('펭귄 투수', '와인드업 4프레임', (161, 140, 36, 50), (162, 130, 36, 75)),
    ('포수 · 심판', '홈플레이트 뒤 2인조', (170, 170, 30, 40), (172, 172, 28, 40)),
    ('펭귄 수비수', '달리기 · 포구 모션', (113, 124, 30, 70), (80, 115, 30, 92)),
]
def s3(ev):
    Y = 560
    for c, (name, sb, B, A) in enumerate(CHARS):
        s0 = c * 90
        for i in range(90):
            im = bg()
            b = sq(C('before', min(149, B[3] + min(i, 39))), B[0], B[1], B[2])
            a = sq(C('after', min(149, A[3] + max(0, i - 33))), A[0], A[1], A[2])
            p = b if i < 33 else wipe(b, a, (i - 33) / 12) if i < 45 else a
            im.paste(p, (0, Y)); label(im, i < 39, Y)
            pop_lines(im, [[(name, WHITE)]], i, y0=250, size=120, small=[(f'캐릭터 교체 {c + 1}/4', YELLOW)])
            sub(im, [(sb, ORANGE if i >= 39 else MUTE)], 1700)
            yield im
        ev += [(s0, 'pop', c), (s0 + 33, 'whoosh', 0)]
        hits_in('before', B[3], 33, s0, ev)
        hits_in('after', A[3], 45, s0 + 45, ev)

# ---------------- S4 stadium ----------------
def s4(ev):
    Y = 640
    for i in range(90):
        im = bg()
        b = canvas(C('before', 100 + min(i, 40)), FULL, 4); a = canvas(C('after', 100 + min(i, 49)), FULL, 4)
        p = b if i < 30 else wipe(b, a, (i - 30) / 12) if i < 42 else a
        im.paste(p, (0, Y)); label(im, i < 36, Y)
        pop_lines(im, [[('경기장도', WHITE)], [('통째로 ', WHITE), ('새로', ORANGE)]], i, y0=190)
        sub(im, [('관중석 · 전광판 · 조명탑', ORANGE if i >= 36 else MUTE)], 1520)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1), (30, 'whoosh', 0)]

# ---------------- S5 icons ----------------
LIST = (0, 870, 1080, 1920)
def s5(ev):
    Y = 560
    for i in range(120):
        im = bg(); part = i // 60; j = i % 60
        bn, an = ('before_ui', 'after_ui') if part == 0 else ('before_ui2', 'after_ui2')
        b = Image.open(P(bn, 1)).convert('RGB').crop(LIST); a = Image.open(P(an, 1)).convert('RGB').crop(LIST)
        p = b if j < 18 else wipe(b, a, (j - 18) / 12) if j < 30 else a
        p = p.crop((0, 0, 1080, 1050))
        im.paste(p, (0, Y)); label(im, j < 24, Y - 90)
        if part == 0:
            pop_lines(im, [[('훈련 아이콘도', WHITE)], [('48px', ORANGE), ('로 새로', WHITE)]], j, y0=190)
        else:
            pop_lines(im, [[('선수 영입 → ', WHITE), ('관중', ORANGE)]], j, y0=250, size=110)
        yield im
    ev += [(0, 'pop', 0), (5, 'pop', 1), (18, 'whoosh', 0), (60, 'pop', 2), (78, 'whoosh', 0)]

# ---------------- S6 end card ----------------
def s6(ev):
    base = canvas(C('after', 120), FULL, 4).resize((int(1080 * 1920 / 800), 1920)).crop((0, 0, 1080, 1920))
    base = ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(14))).enhance(0.35)
    for i in range(90):
        im = base.copy(); d = ImageDraw.Draw(im)
        s = ease_pop(i / 10)
        rich(d, W / 2, 560 + (1 - s) * 40, [('베어', WHITE), ('볼', RED)], 190 * s, stroke=14)
        if i >= 10: rich(d, W / 2, 820, [('곰 타자 vs 펭귄 수비팀', WHITE)], 62, stroke=8, bold=True)
        if i >= 22:
            tag(im, '다음 편', W / 2, 1010, size=50, center=True)
            rich(d, W / 2, 1120, [('텅 빈 관중석을', WHITE)], 76, stroke=9)
            rich(d, W / 2, 1225, [('채워보자', ORANGE)], 76, stroke=9)
        yield im
    ev += [(0, 'jingle', 0)]

SCENES = [('s1', s1), ('s2', s2), ('s3', s3), ('s4', s4), ('s5', s5), ('s6', s6)]

def audio(starts, total):
    mx = Mix(total / FPS)
    end = starts['s6'] / FPS
    music(mx, 0, end - .1, gain=.8)
    for name, evs in SND:
        t0 = starts[name]
        for f, kind, arg in evs if False else [(e[0], e[1], e[2] if len(e) > 2 else 0) for e in evs]:
            t = (t0 + f) / FPS
            if kind == 'pop': blip(mx, t, [659, 784, 1047][arg % 3])
            elif kind == 'tick': blip(mx, t, 1319 + arg * 40, .5)
            elif kind == 'whoosh': whoosh(mx, t)
            elif kind == 'hit': crack(mx, t, .8)
            elif kind == 'hr': crack(mx, t); hr_ding(mx, t)
            elif kind == 'jingle': jingle(mx, t + .3)
    mx.write(f'{OUT}/audio.wav')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        os.makedirs(f'{OUT}/stills', exist_ok=True)
        picks = {'s1': [20, 90], 's2': [30, 80, 130], 's3': [20, 70, 160, 250, 340], 's4': [70], 's5': [50, 110], 's6': [60]}
        for name, fn in SCENES:
            for i, im in enumerate(fn([])):
                if i in picks[name]: im.save(f'{OUT}/stills/{name}_{i}.jpg', quality=85)
                if i >= max(picks[name]): break
    else:
        starts, files, tot = {}, [], 0
        for name, fn in SCENES:
            ev = []; sc = Scene(f'{OUT}/{name}.mp4')
            for im in fn(ev): sc.add(im)
            starts[name] = tot; tot += sc.close(); files.append(f'{OUT}/{name}.mp4'); SND.append((name, ev))
            print(name, tot, flush=True)
        concat(files, f'{OUT}/video.mp4'); audio(starts, tot)
        mux(f'{OUT}/video.mp4', f'{OUT}/audio.wav', f'{ROOT}/bearball-devlog-02.mp4')
        print('done', tot / FPS)
