"""GPT sprite sheet -> game-resolution frames. The source has no exact pixel grid (its 'pixels' are 7-10px),
so each frame is resampled on an 8px grid (median of each cell's centre), snapped to a shared palette,
magenta keyed to transparent, then a clean 1px outline is restored."""
import numpy as np, json, sys
from PIL import Image
SRC = '/home/claude/bearball/gpt/sheet_src.png'
a = np.asarray(Image.open(SRC).convert('RGB')).astype(int)
mag = (a[:, :, 0] > 190) & (a[:, :, 1] < 90) & (a[:, :, 2] > 190)
BANDS = [(59, 405), (471, 846)]
COLS = [[(94, 346), (541, 790), (946, 1225), (1391, 1675)], [(107, 355), (490, 846), (975, 1317), (1397, 1666)]]
CELL = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0

def sample(x0, x1, y0, y1):
    # grid anchored at the frame's bottom edge so feet land on the same row in every frame
    h = int(round((y1 - y0) / CELL)); w = int(round((x1 - x0) / CELL))
    out = np.zeros((h, w, 3), int); alpha = np.zeros((h, w), bool)
    for j in range(h):
        for i in range(w):
            cy0 = y1 - (h - j) * CELL; cx0 = x0 + i * CELL
            ya, yb = int(cy0 + CELL * .25), int(cy0 + CELL * .75) + 1
            xa, xb = int(cx0 + CELL * .25), int(cx0 + CELL * .75) + 1
            m = mag[ya:yb, xa:xb]; c = a[ya:yb, xa:xb]
            if m.size == 0 or m.mean() > .5: continue
            alpha[j, i] = True; out[j, i] = np.median(c[~m], axis=0)
    return out, alpha

frames = []
for bi, (y0, y1) in enumerate(BANDS):
    for (x0, x1) in COLS[bi]:
        sub = ~mag[y0:y1, x0:x1]
        ys = np.where(sub.any(1))[0]; xs = np.where(sub.any(0))[0]
        frames.append(sample(x0 + xs[0], x0 + xs[-1] + 1, y0 + ys[0], y0 + ys[-1] + 1))

# shared palette: k-means over all opaque cells
px = np.concatenate([f[0][f[1]] for f in frames]).astype(float)
K = int(sys.argv[2]) if len(sys.argv) > 2 else 16
rng = np.random.default_rng(1); cen = px[rng.choice(len(px), K, replace=False)]
for _ in range(30):
    d = ((px[:, None] - cen[None]) ** 2).sum(2); lab = d.argmin(1)
    for k in range(K):
        if (lab == k).any(): cen[k] = px[lab == k].mean(0)
dark = cen.sum(1).argmin(); OUTL = cen[dark].round().astype(int)
pal = cen.round().astype(int)

def snap(img, al):
    h, w, _ = img.shape; o = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            if al[j, i]:
                k = ((pal - img[j, i]) ** 2).sum(1).argmin(); o[j, i, :3] = pal[k]; o[j, i, 3] = 255
    # restore a closed 1px outline where the resample left a colour touching transparency
    src = o.copy()
    for j in range(h):
        for i in range(w):
            if src[j, i, 3] and any(not (0 <= j + dy < h and 0 <= i + dx < w) or not src[j + dy, i + dx, 3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[j, i, :3] = OUTL
    return o

out = [snap(*f) for f in frames]
# place every frame in a common cell, feet on the bottom row, centred on the feet
CW, CH = 80, 54
sheet = Image.new('RGBA', (CW * 8, CH), (0, 0, 0, 0)); meta = []
for n, o in enumerate(out):
    h, w = o.shape[:2]; im = Image.fromarray(o, 'RGBA')
    feet = np.where(o[-4:, :, 3].any(0))[0]; fx = int((feet[0] + feet[-1]) / 2)
    ox = CW // 2 - fx; oy = CH - h
    sheet.paste(im, (n * CW + ox, oy), im); meta.append((w, h))
sheet.save('/home/claude/bearball/gpt/batter_frames.png')
print('frames', meta, 'palette', len(pal))
big = sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST)
bg = Image.new('RGB', big.size, (15, 26, 46)); bg.paste(big, (0, 0), big); bg.save('/home/claude/bearball/gpt/batter_frames_x6.png')
