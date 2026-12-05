"""GPT icon sheet (2x2, magenta bg) -> 48x48 transparent PNGs. Each icon is resampled on its own grid so its
longest side becomes BOX px (median colour of each cell's centre), colours snapped to a per-icon palette,
magenta keyed out, outline closed, then centred on a 48x48 canvas."""
import sys, numpy as np
from PIL import Image
src, outdir, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
BOX = int(sys.argv[4]) if len(sys.argv) > 4 else 42
DARK = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
DESPECKLE = int(sys.argv[6]) if len(sys.argv) > 6 else 0   # off by default
a = np.asarray(Image.open(src).convert('RGB')).astype(int)
H, W, _ = a.shape
mag = (a[:, :, 0] > 170) & (a[:, :, 1] < 110) & (a[:, :, 2] > 170)
# find the icons as blobs (not fixed quadrants: a wide icon may cross the sheet's midline).
# Dilate so sparkles/strokes join their icon, keep the 4 biggest blobs, order them Z-wise by centre.
import scipy.ndimage as ndi
fgall = ~mag
want = sum(1 for n_ in names if n_ != '-')
for frac in (.02, .015, .01, .007, .004):          # shrink the join radius until the icons separate
    blob, n = ndi.label(ndi.binary_dilation(fgall, iterations=max(1, int(W * frac))))
    sizes = ndi.sum(fgall, blob, range(1, n + 1))
    keep = [i + 1 for i in np.argsort(sizes)[::-1][:want] if sizes[i] > fgall.sum() * .02]
    if len(keep) >= want: break
boxes = []
for L in keep:
    ys, xs = np.where((blob == L) & fgall)
    boxes.append((ys.min(), ys.max() + 1, xs.min(), xs.max() + 1, L))
boxes.sort(key=lambda b: (int(((b[0] + b[1]) / 2) // (H / 2)), (b[2] + b[3]) / 2))
for idx, name in enumerate(names):
    if name == '-' or idx >= len(boxes): continue
    y0, y1, x0, x1, L = boxes[idx]
    own = (blob == L)
    cell = max(y1 - y0, x1 - x0) / BOX
    h, w = int(round((y1 - y0) / cell)), int(round((x1 - x0) / cell))
    img = np.zeros((h, w, 3), int); al = np.zeros((h, w), bool)
    for j in range(h):
        for i in range(w):
            ya, yb = int(y0 + (j + .25) * cell), int(y0 + (j + .75) * cell) + 1
            xa, xb = int(x0 + (i + .25) * cell), int(x0 + (i + .75) * cell) + 1
            m = mag[ya:yb, xa:xb] | ~own[ya:yb, xa:xb]
            if m.size == 0 or m.mean() > .5: continue
            al[j, i] = True; img[j, i] = np.median(a[ya:yb, xa:xb][~m], axis=0)
            # thin dark lines (eyes, mouths, outlines) are narrower than a cell: keep them if they cover enough of it
            fy0, fy1, fx0, fx1 = int(y0 + j * cell), int(y0 + (j + 1) * cell), int(x0 + i * cell), int(x0 + (i + 1) * cell)
            full = a[fy0:fy1, fx0:fx1][own[fy0:fy1, fx0:fx1]].reshape(-1, 3); dk = full[full.sum(1) < 170]
            if len(full) and len(dk) / len(full) > DARK and img[j, i].sum() >= 170: img[j, i] = np.median(dk, axis=0)
    px = img[al].astype(float); K = 14
    cen = px[np.random.default_rng(2).choice(len(px), K, replace=False)]
    for _ in range(25):
        lab = ((px[:, None] - cen[None]) ** 2).sum(2).argmin(1)
        for k in range(K):
            if (lab == k).any(): cen[k] = px[lab == k].mean(0)
    pal = cen.round().astype(int); outl = pal[pal.sum(1).argmin()]
    o = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            if al[j, i]: o[j, i, :3] = pal[((pal - img[j, i]) ** 2).sum(1).argmin()]; o[j, i, 3] = 255
    # despeckle: a pixel with no same-coloured neighbour, sitting in a patch that is mostly one other colour,
    # takes that colour (removes resampling noise; real details like eyes are 2+ pixels or touch their own colour)
    for _ in range(DESPECKLE):
        src = o.copy()
        for j in range(h):
            for i in range(w):
                if not src[j, i, 3]: continue
                nb = [tuple(src[j + dy, i + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                      if (dx or dy) and 0 <= j + dy < h and 0 <= i + dx < w]
                me = tuple(src[j, i])
                if me in nb: continue
                opaque = [c for c in nb if c[3]]
                if not opaque: continue
                best = max(set(opaque), key=opaque.count)
                if opaque.count(best) >= 5: o[j, i] = best
    s = o.copy()
    for j in range(h):
        for i in range(w):
            if s[j, i, 3] and any(not (0 <= j + dy < h and 0 <= i + dx < w) or not s[j + dy, i + dx, 3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[j, i, :3] = outl
    canvas = Image.new('RGBA', (48, 48), (0, 0, 0, 0)); im = Image.fromarray(o, 'RGBA')
    canvas.paste(im, ((48 - w) // 2, (48 - h) // 2), im); canvas.save(f'{outdir}/{name}.png')
    print(name, 'src cell %.1fpx' % cell, 'size', w, 'x', h)
