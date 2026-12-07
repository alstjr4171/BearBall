"""itch.io page art: banner, embed background, pixel section headers (-> itch/). Hosted on GitHub Pages so the
description HTML can point at https://alstjr4171.github.io/BearBall/itch/<file>."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/itch'; os.makedirs(OUT, exist_ok=True)
PS = ROOT + '/tools/shorts/fonts/PressStart2P-Regular.ttf'
NAVY = (15, 26, 46); INK = (8, 12, 22); ORANGE = (255, 154, 60); YEL = (255, 210, 63); WHITE = (244, 240, 228)

def ptext(parts, px=8, scale=4, outline=1):
    """Crisp pixel text: draw at the font's native size, outline it, then scale up with nearest neighbour."""
    f = ImageFont.truetype(PS, px); w = sum(int(f.getlength(t)) for t, _ in parts) + outline * 2 + 2; h = px + outline * 2 + 2
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); x = outline + 1
    for t, col in parts:
        for dx in range(-outline, outline + 1):
            for dy in range(-outline, outline + 2):
                if dx or dy: d.text((x + dx, outline + 1 + dy), t, font=f, fill=INK)
        d.text((x, outline + 1), t, font=f, fill=col); x += int(f.getlength(t))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)

def ball(scale=5):
    rows = ["..XXXX..", ".XWWWWX.", "XWRWWRWX", "XRWWWWRX", "XRWWWWRX", "XWRWWRWX", ".XWWWWX.", "..XXXX.."]
    col = {'X': INK + (255,), 'W': WHITE + (255,), 'R': (200, 48, 58, 255)}
    im = Image.new('RGBA', (8, 8))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in col: im.putpixel((x, y), col[c])
    return im.resize((8 * scale, 8 * scale), Image.NEAREST)

def banner():
    st = Image.open(ROOT + '/sprites/stadium.png').convert('RGBA')
    bg = st.crop((0, 0, 320, 100)).resize((960, 300), Image.NEAREST)
    bg.alpha_composite(Image.new('RGBA', bg.size, (8, 14, 30, 150)))
    d = ImageDraw.Draw(bg); d.rectangle((0, 292, 960, 300), fill=ORANGE + (255,))
    t = ptext([('BEAR', WHITE), ('BALL', ORANGE)], 16, 4, 1); bg.alpha_composite(t, (40, 62))
    s = ptext([('IDLE BASEBALL CLICKER', YEL)], 8, 3, 1); bg.alpha_composite(s, (46, 158))
    s2 = ptext([('THE BEAR WHO CAN\'T TAKE OFF HIS SUIT', WHITE)], 8, 2, 1); bg.alpha_composite(s2, (48, 212))
    bat = Image.open(ROOT + '/sprites/batter.png').convert('RGBA').crop((0, 0, 80, 54)).resize((320, 216), Image.NEAREST)
    bg.alpha_composite(bat, (640, 80))
    bg.convert('RGB').save(OUT + '/banner.png'); return bg

def embed(h=1080):
    """Game-area background. itch centres it and tiles it, so make it taller than any embed height:
    stadium in the middle, starry night sky above (like the game's #sky), dark ground below."""
    import random
    random.seed(7)
    im = Image.new('RGBA', (960, h), (8, 23, 54, 255)); d = ImageDraw.Draw(im)
    top = (h - 600) // 2
    for _ in range(140):
        x, y = random.randrange(0, 960, 3), random.randrange(0, top + 40, 3)
        c = random.choice([(255, 255, 255), (255, 210, 63), (150, 170, 220)]); sz = random.choice([3, 3, 3, 6])
        d.rectangle((x, y, x + sz - 1, y + sz - 1), fill=c + (random.choice([120, 180, 255]),))
    tw = Image.open(ROOT + '/sprites/sky_towers.png').convert('RGBA'); tw = tw.resize((tw.width * 3, tw.height * 3), Image.NEAREST)
    im.alpha_composite(tw, (0, top - tw.height))
    st = Image.open(ROOT + '/sprites/stadium.png').convert('RGBA').resize((960, 600), Image.NEAREST)
    im.alpha_composite(st, (0, top))
    d.rectangle((0, top + 600, 960, h), fill=(20, 40, 28, 255))
    for y in range(top + 600, h, 24): d.rectangle((0, y, 960, y + 11), fill=(24, 48, 33, 255))
    bat = Image.open(ROOT + '/sprites/batter.png').convert('RGBA').crop((0, 0, 80, 54)).resize((240, 162), Image.NEAREST)
    im.alpha_composite(bat, (360, top + 430))
    im.alpha_composite(Image.new('RGBA', im.size, (6, 10, 22, 110)))
    im.convert('RGB').save(OUT + '/embed_bg.png')

def header(name, text):
    im = Image.new('RGBA', (960, 96), NAVY + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 88, 960, 96), fill=ORANGE + (255,))
    im.alpha_composite(ball(5), (18, 22))
    t = ptext([(text, YEL)], 8, 5, 1); im.alpha_composite(t, (78, (88 - t.height) // 2 + 2))
    im.convert('RGB').save(f'{OUT}/h_{name}.png')

if __name__ == '__main__':
    banner(); embed()
    for n, t in (('story', 'STORY'), ('play', 'HOW TO PLAY'), ('features', 'FEATURES'), ('updates', 'UPDATES')): header(n, t)
    print(sorted(os.listdir(OUT)))
