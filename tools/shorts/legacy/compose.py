"""Compose the Bearball dev-log short (1080x1920, 30fps) from captured gameplay frames."""
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
G = 'frames/g_{:04d}.jpg'
EV = json.load(open('events.json'))
BLACK_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
PX = 'fontpkg/node_modules/@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2'

def kr_index(path):
    for i in range(12):
        try:
            f = ImageFont.truetype(path, 20, index=i)
            if 'KR' in ' '.join(f.getname()) and 'Mono' not in ' '.join(f.getname()):
                return i
        except Exception:
            break
    return 0
KI_BLACK, KI_BOLD = kr_index(BLACK_TTC), kr_index(BOLD_TTC)
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(BOLD_TTC if bold else BLACK_TTC, size, index=KI_BOLD if bold else KI_BLACK)
    return _fc[k]

ORANGE, WHITE, NAVY, YELLOW = (255, 154, 60), (255, 255, 255), (15, 26, 46), (255, 210, 63)

def rich(d, cx, y, parts, size, stroke=12, bold=False):
    """Draw one centered line made of (text, colour) parts with a thick dark outline."""
    f = font(size, bold)
    widths = [d.textlength(t, font=f) for t, _ in parts]
    x = cx - sum(widths) / 2
    for (t, col), w in zip(parts, widths):
        d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=(6, 12, 24))
        x += w

def caption(img, lines, y=470, size=88, pop=1.0):
    """Big two-line caption over the stands, with a soft dark band behind for contrast."""
    band = Image.new('RGBA', (W, len(lines) * int(size * 1.3) + 70), (6, 12, 24, 150))
    img.paste(band, (0, y - 35), band)
    d = ImageDraw.Draw(img)
    s = int(size * pop)
    for i, parts in enumerate(lines):
        rich(d, W / 2, y + i * int(size * 1.3) + (size - s) / 2, parts, s)

def ease_pop(k):  # 0..1 -> overshoot scale for caption entrances
    if k >= 1: return 1.0
    return 0.7 + 0.3 * k + 0.25 * math.sin(k * math.pi)

def tap_rings(img, f, events, scale=3, life=9, color=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for e in events:
        k = f - e[0]
        if 0 <= k < life:
            x, y = e[-2] * scale, e[-1] * scale
            r = 30 + k * 9
            a = 1 - k / life
            w = max(3, int(10 * a))
            d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=w)
            if k < 3:
                d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=color)

def tag(img, text, y=130, bg=ORANGE, fg=(29, 15, 0), size=54):
    d = ImageDraw.Draw(img)
    f = font(size)
    w = d.textlength(text, font=f)
    x0 = W / 2 - w / 2 - 34
    d.rectangle((x0, y, x0 + w + 68, y + size + 40), fill=bg)
    d.text((x0 + 34, y + 12), text, font=f, fill=fg)

def game(f):
    return Image.open(G.format(f)).convert('RGB')

# ---------------- scenes: each returns a list of PIL frames generator ----------------
def s1_hook():
    for i in range(75):
        im = ImageEnhance.Brightness(game(i)).enhance(0.45)
        k = min(1, i / 8)
        d = ImageDraw.Draw(im)
        rich(d, W / 2, 470, [('베어볼 개발일지 #1', YELLOW)], 56, stroke=8, bold=True)
        sc = ease_pop(k)
        rich(d, W / 2, 610 + (1 - sc) * 60, [('클릭 게임을', WHITE)], int(118 * sc))
        if i >= 6:
            k2 = min(1, (i - 6) / 8); sc2 = ease_pop(k2)
            rich(d, W / 2, 770 + (1 - sc2) * 60, [('방치형', ORANGE), ('으로', WHITE)], int(118 * sc2))
        if i >= 12:
            k3 = min(1, (i - 12) / 8); sc3 = ease_pop(k3)
            rich(d, W / 2, 930 + (1 - sc3) * 60, [('갈아엎었다', WHITE)], int(118 * sc3))
        yield im

def phone(path, h=1440):
    p = Image.open(path).convert('RGB')
    w = int(p.width * h / p.height)
    p = p.resize((w, h), Image.LANCZOS)
    m = Image.new('L', p.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 46, fill=255)
    return p, m

def s2_before_after():
    bg = Image.new('RGB', (W, H), NAVY)
    before, bm = phone('/mnt/user-data/uploads/258e5afa-image.png', 1420)
    after, am = phone('/mnt/user-data/uploads/5e6a74ab-image.jpg', 1420)
    def card(p, m, label, col, sub):
        im = bg.copy()
        x = (W - p.width) // 2
        im.paste(p, (x, 330), m)
        tag(im, label, y=110, bg=col, fg=(29, 15, 0) if col == ORANGE else WHITE)
        d = ImageDraw.Draw(im)
        rich(d, W / 2, 1790, [(sub, WHITE)], 52, stroke=8, bold=True)
        return im
    A = card(before, bm, 'BEFORE · 오늘 아침', (90, 75, 156), '보라 레트로 · 클릭해서 치는 게임')
    B = card(after, am, 'AFTER · 오늘 저녁', ORANGE, '네이비 테마 · 곰이 알아서 친다')
    for i in range(120):
        if i < 54: yield A.copy()
        elif i < 66:
            k = (i - 54) / 12
            # wipe from left to right
            im = A.copy(); cut = int(W * k)
            im.paste(B.crop((0, 0, cut, H)), (0, 0)) if cut > 0 else None
            ImageDraw.Draw(im).rectangle((cut - 6, 0, cut + 6, H), fill=ORANGE)
            yield im
        else: yield B.copy()

def s_game(f0, f1, cap):
    taps = EV['taps']; buys = EV['buys']
    for f in range(f0, f1):
        im = game(f)
        tap_rings(im, f, taps)
        tap_rings(im, f, buys, life=12, color=ORANGE)
        c = cap(f)
        if c:
            lines, start = c
            caption(im, lines, pop=ease_pop(min(1, (f - start) / 8)))
        yield im

MAXF = 346
def cap3(f): return ([[('곰이 ', WHITE), ('알아서', ORANGE), (' 친다', WHITE)], [('방치해도 코인이 쌓여요', WHITE)]], 75)
def cap4(f):
    if f < MAXF: return ([[('필드를 ', WHITE), ('탭', ORANGE), ('하면', WHITE)], [('투지', ORANGE), ('가 차오른다', WHITE)]], 150)
    return ([[('투지 MAX', (255, 107, 94))], [('스윙 속도 ', WHITE), ('2배', ORANGE), ('!', WHITE)]], MAXF)
def cap5(f):
    if f < 480: return ([[('업그레이드로', WHITE)], [('스윙은 더 ', WHITE), ('빠르게', ORANGE)]], 390)
    return ([[('멀티볼', ORANGE), (' 구매', WHITE)], [('한 번에 공 ', WHITE), ('4개', ORANGE), ('!', WHITE)]], 480)

def s6_end():
    base = game(569).filter(ImageFilter.GaussianBlur(14))
    base = ImageEnhance.Brightness(base).enhance(0.35)
    for i in range(90):
        im = base.copy(); d = ImageDraw.Draw(im)
        sc = ease_pop(min(1, i / 10))
        rich(d, W / 2, 560 + (1 - sc) * 40, [('베어', WHITE), ('볼', (224, 69, 58))], int(190 * sc), stroke=14)
        if i >= 10:
            rich(d, W / 2, 820, [('곰 타자 vs 펭귄 수비팀', WHITE)], 62, stroke=8, bold=True)
        if i >= 22:
            tag(im, '다음 편', y=1010, size=50)
            rich(d, W / 2, 1110, [('누구나 플레이할 수 있게', WHITE)], 70, stroke=9)
            rich(d, W / 2, 1210, [('웹에 ', WHITE), ('배포', ORANGE), ('하기', WHITE)], 70, stroke=9)
        yield im

SCENES = [
    ('s1', s1_hook),
    ('s2', s2_before_after),
    ('s3', lambda: s_game(75, 150, cap3)),
    ('s4', lambda: s_game(150, 390, cap4)),
    ('s5', lambda: s_game(390, 570, cap5)),
    ('s6', s6_end),
]

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    if mode == 'stills':
        picks = {'s1': [20], 's2': [30, 60, 100], 's3': [20], 's4': [60, 230], 's5': [40, 150], 's6': [60]}
        os.makedirs('stills', exist_ok=True)
        for name, fn in SCENES:
            for i, im in enumerate(fn()):
                if i in picks[name]:
                    im.save(f'stills/{name}_{i}.jpg', quality=88)
                if i >= max(picks[name]): break
    else:
        name = mode
        fn = dict(SCENES)[name]
        os.makedirs(f'out/{name}', exist_ok=True)
        n = 0
        for i, im in enumerate(fn()):
            im.save(f'out/{name}/{i:04d}.jpg', quality=92); n += 1
        print(name, n)
