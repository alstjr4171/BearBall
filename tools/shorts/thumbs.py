"""YouTube Shorts thumbnails (1080x1920) for dev-log #1-#5, one shared layout. usage: python3 thumbs.py [n ...]"""
import os
from common import *

OUT = f'{ROOT}/thumbs'; os.makedirs(OUT, exist_ok=True)

def cover(img, cx, cy, w=W, h=H):
    """Nearest-scale a 320x200 canvas frame so a w x h window centred on (cx,cy) is filled."""
    s = h / 200 if w / h < 320 / 200 else w / 320
    sw, sh = w / s, h / s; x0 = min(max(0, cx - sw / 2), 320 - sw); y0 = min(max(0, cy - sh / 2), 200 - sh)
    return img.crop((round(x0), round(y0), round(x0 + sw), round(y0 + sh))).resize((w, h), Image.NEAREST)

def shade(im, top=.85, mid=.0, bot=.55, h0=760):
    """Darken the top (for the title) and bottom (for the logo) with soft bands."""
    a = Image.new('L', im.size, 0); d = ImageDraw.Draw(a)
    for y in range(im.height):
        if y < h0: v = top * (1 - y / h0) ** 1.2
        elif y > im.height - 420: v = bot * ((y - (im.height - 420)) / 420)
        else: v = mid
        d.line((0, y, im.width, y), fill=int(255 * v))
    return Image.composite(Image.new('RGB', im.size, (6, 12, 24)), im, a)

def title(im, n, lines, y=150, size=150):
    d = ImageDraw.Draw(im)
    tag(im, f'베어볼 개발일지 #{n}', W / 2, y - 105, bg=YELLOW, fg=(29, 15, 0), size=48, center=True)
    for i, parts in enumerate(lines):
        rich(d, W / 2, y + 20 + i * int(size * 1.18), parts, size, stroke=16)

def logo(im, y=1730):
    rich(ImageDraw.Draw(im), W / 2, y, [('베어', WHITE), ('볼', RED)], 110, stroke=12)

def label(im, text, x, y, bg, fg=WHITE, size=56):
    tag(im, text, x, y, bg=bg, fg=fg, size=size, center=True)

def crop_to(path, cx, cy, w, h, out_w, out_h):
    """Nearest-scale a w x h window of a canvas frame (clamped inside 320x200) to out_w x out_h."""
    x0 = min(max(0, cx - w / 2), 320 - w); y0 = min(max(0, cy - h / 2), 200 - h)
    return Image.open(path).convert('RGB').crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((out_w, out_h), Image.NEAREST)

# #1 click game -> idle game: the old bear, big, mid home-run swing
def t1():
    im = cover(Image.open(C('before', 27)).convert('RGB'), 160, 100)
    im = ImageEnhance.Brightness(im).enhance(.55)
    im = shade(im, top=.9, bot=.6, h0=900)
    bear = crop_to(C('before', 27), 140, 162, 80, 76, 1080, 1026)
    im.paste(bear, (0, 640))
    im = shade(im, top=.0, bot=.75, h0=1)
    title(im, 1, [[('클릭 게임을', WHITE)], [('방치형', ORANGE), ('으로', WHITE)], [('갈아엎었다', WHITE)]], y=150, size=140)
    label(im, '곰이 알아서 친다', W / 2, 1560, ORANGE, (29, 15, 0), 60)
    logo(im); return im

# #2 every sprite redrawn: before | after, each bear filling its half
def t2():
    b = crop_to(C('before', 27), 140, 162, 46, 76, 540, 892)
    a = crop_to(C('after', 27), 136, 176, 30, 50, 540, 892)
    im = bg(); im.paste(b, (0, 620)); im.paste(a, (540, 620))
    im = shade(im, top=.0, bot=.7, h0=1)
    d = ImageDraw.Draw(im); d.rectangle((534, 620, 546, 1512), fill=ORANGE)
    title(im, 2, [[('도트를 전부', WHITE)], [('갈아엎었다', ORANGE)]], y=200, size=150)
    label(im, 'BEFORE', 270, 1560, (90, 75, 156)); label(im, 'AFTER', 810, 1560, ORANGE, (29, 15, 0))
    logo(im, 1745); return im

# #3 empty stands -> full stands, the stands alone, big
def t3():
    Z = (112, 47, 208, 87)                        # 96x40 of stands, x11.25 -> 1080x450
    e = Image.open(C('empty', 30)).convert('RGB').crop(Z).resize((1080, 450), Image.NEAREST)
    f = Image.open(C('t1800', 60)).convert('RGB').crop(Z).resize((1080, 450), Image.NEAREST)
    im = bg(); im.paste(Image.blend(e, Image.new('RGB', e.size, (6, 12, 24)), .3), (0, 600)); im.paste(f, (0, 1200))
    d = ImageDraw.Draw(im)
    d.polygon([(W / 2 - 80, 1070), (W / 2 + 80, 1070), (W / 2, 1170)], fill=ORANGE, outline=INK, width=6)
    title(im, 3, [[('텅 빈 관중석', WHITE)], [('꽉 채우기', ORANGE)]], y=170, size=150)
    label(im, '관중 0명', W / 2, 960, (40, 58, 92), size=60); label(im, '관중 1,800명', W / 2, 1560, RED, size=60)
    logo(im, 1745); return im

# #4 the contract: stamped paper, big +14
def t4():
    ph = Image.open(P('sign7', 178)).convert('RGB')
    paper = ph.crop((30, 40, 1050, 1300)).resize((826, 1020), Image.LANCZOS)
    base = cover(Image.open(C('t600', 40)).convert('RGB'), 160, 100)
    base = ImageEnhance.Brightness(base.filter(ImageFilter.GaussianBlur(10))).enhance(.45)
    im = shade(base, top=.9, bot=.6, h0=820)
    pr = paper.rotate(-4, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0))
    mask = Image.new('L', paper.size, 255).rotate(-4, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGB', pr.size, (0, 0, 0)); im.paste(sh, ((W - pr.width) // 2 + 18, 640 + 18), mask)
    im.paste(pr, ((W - pr.width) // 2, 640), mask)
    title(im, 4, [[('시즌이 끝나면', WHITE)], [('계약서', ORANGE), ('가 온다', WHITE)]], y=190, size=140)
    d = ImageDraw.Draw(im)
    rich(d, 860, 1520, [('+14', YELLOW)], 150, stroke=16)
    logo(im, 1745); return im

# #5 the two-deck stadium, whole field in view, and the golden ball
def t5():
    ph = Image.open(P('full', 40)).convert('RGB')
    st = ph.crop((0, 363, 1080, 1038))                      # the whole 320x200 canvas as shown on the phone
    im = bg(); im.paste(st.resize((1080, 675), Image.LANCZOS), (0, 560))
    d = ImageDraw.Draw(im)
    for x0, x1 in [(6, 372), (708, 1074)]: d.rectangle((x0, 560 + int(14 * 3.375) - 6, x1, 560 + int(46 * 3.375) + 6), outline=ORANGE, width=10)
    im = shade(im, top=.0, bot=.7, h0=1)
    gb = Image.open(f'{ROOT}/sprites/golden_ball.png').convert('RGBA'); cw = gb.width // 4
    ball = gb.crop((0, 0, cw, gb.height)).resize((cw * 22, gb.height * 22), Image.NEAREST)
    bb = ball.getbbox(); cx, cy = 110 + (bb[0] + bb[2]) // 2, 1270 + (bb[1] + bb[3]) // 2; r = (bb[2] - bb[0]) // 2 + 26
    glow = Image.new('RGB', im.size, (255, 210, 63)); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=70)
    im = Image.composite(glow, im, m)
    im.paste(ball, (110, 1270), ball)
    d = ImageDraw.Draw(im)
    rich(d, 700, 1330, [('황금 공', YELLOW)], 110, stroke=12); rich(d, 700, 1460, [('수입 ', WHITE), ('×3', YELLOW)], 110, stroke=12)
    title(im, 5, [[('경기장이', WHITE)], [('2층', ORANGE), ('으로!', WHITE)]], y=170, size=150)
    logo(im, 1745); return im

if __name__ == '__main__':
    import sys
    want = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5]
    ims = []
    for n, fn in enumerate([t1, t2, t3, t4, t5], 1):
        if n not in want: continue
        im = fn(); im.save(f'{OUT}/bearball-devlog-{n:02d}-thumb.png'); ims.append(im)
    sheet = Image.new('RGB', (len(ims) * 370 + 10, 640 + 20), (20, 20, 20))
    for i, im in enumerate(ims): sheet.paste(im.resize((360, 640), Image.LANCZOS), (10 + i * 370, 10))
    sheet.save('/tmp/thumbs.jpg', quality=90); print('ok')
