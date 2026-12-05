"""GPT animation sheet (2x2, magenta) -> game-resolution frames at ONE shared scale (so the character keeps its size
between frames). Frames are found as blobs, resampled on CELL-px cells anchored at the feet, colours snapped to a
shared palette, outline closed, then packed into a strip of CWxCH cells with the feet centred on the bottom row."""
import sys, numpy as np, scipy.ndimage as ndi
from PIL import Image
src, out, CELL, CW, CH, nfr = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
import os
DARK = float(os.environ.get("DARK", ".28"))
a = np.asarray(Image.open(src).convert('RGB')).astype(int); H, W, _ = a.shape
mag = (a[:, :, 0] > 170) & (a[:, :, 1] < 110) & (a[:, :, 2] > 170); fg = ~mag
for frac in (.02, .015, .01, .007):
    blob, n = ndi.label(ndi.binary_dilation(fg, iterations=int(W * frac)))
    sizes = ndi.sum(fg, blob, range(1, n + 1))
    keep = [i + 1 for i in np.argsort(sizes)[::-1][:nfr] if sizes[i] > fg.sum() * .03]
    if len(keep) >= nfr: break
boxes = []
for L in keep:
    ys, xs = np.where((blob == L) & fg); boxes.append((ys.min(), ys.max() + 1, xs.min(), xs.max() + 1, L))
boxes.sort(key=lambda b: (int(((b[0] + b[1]) / 2) // (H / 2)), (b[2] + b[3]) / 2))
frames = []
for (y0, y1, x0, x1, L) in boxes:
    own = blob == L
    h, w = int(np.ceil((y1 - y0) / CELL)), int(np.ceil((x1 - x0) / CELL))
    img = np.zeros((h, w, 3), int); al = np.zeros((h, w), bool)
    for j in range(h):
        for i in range(w):
            cy0 = y1 - (h - j) * CELL; cx0 = x0 + i * CELL
            ya, yb = int(cy0 + CELL * .25), int(cy0 + CELL * .75) + 1; xa, xb = int(cx0 + CELL * .25), int(cx0 + CELL * .75) + 1
            m = mag[ya:yb, xa:xb] | ~own[ya:yb, xa:xb]
            if m.size == 0 or m.mean() > .5: continue
            al[j, i] = True; img[j, i] = np.median(a[ya:yb, xa:xb][~m], axis=0)
            fy0, fy1, fx0, fx1 = int(cy0), int(cy0 + CELL), int(cx0), int(cx0 + CELL)
            full = a[max(0, fy0):fy1, max(0, fx0):fx1][own[max(0, fy0):fy1, max(0, fx0):fx1]].reshape(-1, 3); dk = full[full.sum(1) < 170]
            if len(full) and len(dk) / len(full) > DARK and img[j, i].sum() >= 170: img[j, i] = np.median(dk, axis=0)
    frames.append((img, al))
px = np.concatenate([f[0][f[1]] for f in frames]).astype(float); K = 16
cen = px[np.random.default_rng(3).choice(len(px), K, replace=False)]
for _ in range(25):
    lab = ((px[:, None] - cen[None]) ** 2).sum(2).argmin(1)
    for k in range(K):
        if (lab == k).any(): cen[k] = px[lab == k].mean(0)
pal = cen.round().astype(int); outl = pal[pal.sum(1).argmin()]
sheet = Image.new('RGBA', (CW * len(frames), CH), (0, 0, 0, 0)); sizes_ = []
for n_, (img, al) in enumerate(frames):
    h, w = al.shape; o = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            if al[j, i]: o[j, i, :3] = pal[((pal - img[j, i]) ** 2).sum(1).argmin()]; o[j, i, 3] = 255
    s = o.copy()
    for j in range(h):
        for i in range(w):
            if s[j, i, 3] and any(not (0 <= j + dy < h and 0 <= i + dx < w) or not s[j + dy, i + dx, 3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[j, i, :3] = outl
    feet = np.where(o[-3:, :, 3].any(0))[0]; fx = int((feet[0] + feet[-1]) / 2)
    im = Image.fromarray(o, 'RGBA'); sheet.paste(im, (n_ * CW + CW // 2 - fx, CH - h), im); sizes_.append((w, h))
sheet.save(out); print('frames', sizes_)
