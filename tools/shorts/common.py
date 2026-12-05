"""Shared drawing, encoding and sound helpers for the Bearball shorts (1080x1920, 30 fps)."""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BLACK_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
ORANGE, WHITE, NAVY, YELLOW, RED, MUTE = (255, 154, 60), (255, 255, 255), (15, 26, 46), (255, 210, 63), (224, 69, 58), (150, 165, 195)
INK = (6, 12, 24)

def _kr(path):
    for i in range(12):
        try:
            f = ImageFont.truetype(path, 20, index=i)
            if 'KR' in ' '.join(f.getname()) and 'Mono' not in ' '.join(f.getname()): return i
        except Exception: break
    return 0
KI = {False: _kr(BLACK_TTC), True: _kr(BOLD_TTC)}
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(BOLD_TTC if bold else BLACK_TTC, size, index=KI[bold])
    return _fc[k]

def rich(d, cx, y, parts, size, stroke=12, bold=False):
    f = font(max(8, int(size)), bold)
    ws = [d.textlength(t, font=f) for t, _ in parts]
    x = cx - sum(ws) / 2
    for (t, c), w in zip(parts, ws):
        d.text((x, y), t, font=f, fill=c, stroke_width=stroke, stroke_fill=INK); x += w

def ease_pop(k):
    if k >= 1: return 1.0
    k = max(0, k); return 0.7 + 0.3 * k + 0.25 * math.sin(k * math.pi)
def ease(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)

def pop_lines(im, lines, i, y0=150, size=104, gap=1.25, delay=5, start=0, small=None):
    """Caption lines that pop in one after another; small=(text parts) drawn above in a smaller size."""
    d = ImageDraw.Draw(im); y = y0
    if small:
        rich(d, W / 2, y, small, 50, stroke=8, bold=True); y += 90
    for n, parts in enumerate(lines):
        k = (i - start - n * delay) / 7
        if k >= 0:
            s = ease_pop(k)
            rich(d, W / 2, y + (1 - s) * 40 + (size - size * s) / 2, parts, size * s)
        y += int(size * gap)

def tag(im, text, x, y, bg=ORANGE, fg=(29, 15, 0), size=46, center=False):
    d = ImageDraw.Draw(im); f = font(size); w = d.textlength(text, font=f)
    if center: x = x - (w + 56) / 2
    d.rectangle((x, y, x + w + 56, y + size + 34), fill=bg)
    d.text((x + 28, y + 10), text, font=f, fill=fg)

def canvas(path, box, scale):
    im = Image.open(path).convert('RGB').crop(box)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)

def sq(path, cx, cy, R, size=1080):
    """Square crop of a 320x200 canvas frame around (cx,cy), radius R, nearest-scaled to size."""
    im = Image.open(path).convert('RGB').crop((cx - R, cy - R, cx + R, cy + R))
    return im.resize((size, size), Image.NEAREST)

def frame_border(im, x, y, w, h, col=(40, 58, 92), wd=8):
    ImageDraw.Draw(im).rectangle((x - wd, y - wd, x + w + wd - 1, y + h + wd - 1), outline=col, width=wd)

def wipe(a, b, k, col=ORANGE):
    """Left-to-right wipe from a to b (same-size images), k in 0..1, with a bright seam."""
    k = ease(k); cut = int(a.width * k); im = a.copy()
    if cut > 0: im.paste(b.crop((0, 0, cut, b.height)), (0, 0))
    if 0 < k < 1: ImageDraw.Draw(im).rectangle((cut - 6, 0, cut + 6, im.height), fill=col)
    return im

def bg():
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(13, 23, 41))
    return im

class Scene:
    """Pipe frames straight into one H.264 file; renamed into place only when ffmpeg succeeds."""
    def __init__(self, path):
        self.path = path; self.tmp = path[:-4] + '.tmp.mp4'; self.n = 0
        self.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                   '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                                   '-pix_fmt', 'yuv420p', '-r', str(FPS), self.tmp], stdin=subprocess.PIPE)
    def add(self, im):
        assert im.size == (W, H), im.size
        self.p.stdin.write(im.convert('RGB').tobytes()); self.n += 1
    def close(self):
        self.p.stdin.close(); assert self.p.wait() == 0; os.replace(self.tmp, self.path); return self.n

# ---------------- sound ----------------
SR = 44100
class Mix:
    def __init__(self, dur):
        self.N = int(SR * dur); self.L = np.zeros(self.N); self.R = np.zeros(self.N); self.rng = np.random.default_rng(3)
    def add(self, sig, t, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= self.N or i < 0: return
        j = min(self.N, i + len(sig)); s = sig[:j - i] * gain
        self.L[i:j] += s * min(1, 1 - pan); self.R[i:j] += s * min(1, 1 + pan)
    def write(self, path, peak=0.89, fade=0.6):
        m = np.stack([self.L, self.R], 1)
        f = int(fade * SR); m[-f:] *= np.linspace(1, 0, f)[:, None]
        m /= max(1e-9, np.abs(m).max()) / peak
        import wave
        with wave.open(path, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes())

def env(n, a=0.002, decay=None):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) if a > 0 else np.ones(n)
    if decay: e = e * np.exp(-t / decay)
    return e
def osc(kind, f, dur, f2=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f if f2 is None else f * (f2 / f) ** (t / dur)
    ph = np.cumsum(2 * np.pi * fr / SR)
    if kind == 'square': return np.sign(np.sin(ph))
    if kind == 'pulse': return np.where((ph / (2 * np.pi)) % 1 < .25, 1.0, -1.0)
    if kind == 'tri': return 2 / np.pi * np.arcsin(np.sin(ph))
    return np.sin(ph)
_rng = np.random.default_rng(5)
def noise(dur): return _rng.uniform(-1, 1, int(dur * SR))
def hp(x): return np.diff(np.concatenate([[0], x]))
def lp(x, n): return np.convolve(x, np.ones(n) / n, 'same')
def band(x, lo, hi):
    """Crude band-pass by FFT masking."""
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); F[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(F, len(x))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)

LEAD = [[67,72,76,72,79,0,76,0],[69,72,76,72,81,0,79,76],[77,0,76,74,72,0,69,72],[74,0,71,74,79,0,0,0],
 [67,72,76,72,79,0,84,0],[81,79,76,79,81,0,76,0],[77,76,74,72,74,76,79,0],[84,0,79,0,72,0,0,0],
 [72,0,77,0,81,0,77,76],[74,0,79,0,83,0,79,77],[76,0,79,0,83,81,79,76],[81,0,0,79,76,0,72,0],
 [77,77,0,77,81,0,77,0],[79,79,0,79,83,0,86,0],[84,0,79,76,72,76,79,84],[83,0,79,0,74,0,71,0]]
ROOTS = [36,33,41,43,36,33,[41,43],36,41,43,40,33,41,43,36,43]
BASS = [0,12,0,12,0,12,7,12]

def music(mx, t0, t1, bpm=138, gain=0.9, lead=True):
    t = t0; i = 0; e = 60 / bpm / 2
    while t < t1:
        bar, pos = (i // 8) % 16, i % 8
        n = LEAD[bar][pos]
        if n and lead:
            nx = LEAD[bar][pos + 1] if pos < 7 else 1
            d = e * (.9 if nx else 1.8)
            s = osc('pulse', mtof(n), d) * env(int(d * SR), .003, d * .6) * .05
            mx.add(s, t, gain, -.15); mx.add(s * .35, t + e * 1.5, gain, .2)
        r = ROOTS[bar]; r = (r[0] if pos < 4 else r[1]) if isinstance(r, list) else r
        mx.add(osc('tri', mtof(r + BASS[pos]), e * .85) * env(int(e * .85 * SR), .003, e * .5) * .16, t, gain)
        if pos in (0, 4): mx.add(osc('sine', 150, .13, 45) * env(int(.13 * SR), .001, .05) * .45, t, gain)
        if pos in (2, 6): mx.add(hp(noise(.11)) * env(int(.11 * SR), .001, .03) * .12, t, gain)
        mx.add(hp(noise(.03)) * env(int(.03 * SR), .001, .01) * (.03 if pos % 2 else .05), t, gain)
        t += e; i += 1

def crack(mx, t, g=1.0):
    """The game's new hit sound: a short crack + low thump."""
    mx.add(hp(noise(.06)) * env(int(.06 * SR), .001, .015) * .5 * g, t)
    mx.add(osc('sine', 170, .2, 40) * env(int(.2 * SR), .001, .06) * .5 * g, t)
    mx.add(band(noise(.09), 500, 1200) * env(int(.09 * SR), .001, .03) * .5 * g, t)
def hr_ding(mx, t, g=1.0):
    mx.add(osc('tri', 659, .35) * env(int(.35 * SR), .003, .15) * .12 * g, t + .18)
    mx.add(osc('tri', 988, .5) * env(int(.5 * SR), .003, .2) * .1 * g, t + .3)
def whoosh(mx, t, g=1.0):
    w = lp(noise(.45), 8); mx.add(w * np.sin(np.linspace(0, np.pi, len(w))) * .22 * g, t)
def blip(mx, t, f=784, g=1.0):
    mx.add(osc('square', f, .09) * env(int(.09 * SR), .001, .04) * .06 * g, t)
def buy(mx, t, g=1.0):
    mx.add(osc('square', 988, .06) * env(int(.06 * SR), .001, .03) * .07 * g, t)
    mx.add(osc('square', 1319, .14) * env(int(.14 * SR), .001, .06) * .07 * g, t + .06)
def jingle(mx, t):
    for f, d, l in [(392, 0, .12), (523, .14, .12), (659, .28, .12), (784, .42, .3), (659, .78, .12), (784, .92, .6)]:
        mx.add(osc('square', f, l) * env(int(l * SR), .002, l * .6) * .07, t + d)
        mx.add(osc('tri', f / 2, l) * env(int(l * SR), .002, l * .6) * .12, t + d)

def mux(video, audio, out):
    tmp = out[:-4] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', tmp], check=True)
    os.replace(tmp, out)

def concat(files, out):
    lst = out + '.txt'
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
    tmp = out[:-4] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', tmp], check=True)
    os.replace(tmp, out)

def hits(clip):
    return json.load(open(f'{HERE}/cap/{clip}/events.json'))['hits']
def C(clip, f): return f'{HERE}/cap/{clip}/c_{f:04d}.png'
def P(clip, f): return f'{HERE}/cap/{clip}/p_{f:04d}.jpg'

# ---------------- 12/6 game sounds (used from dev-log #5 on) ----------------
def _tone(kind, f, dur, vol, f2=None):
    """The game's tone(): instant attack, exponential fall to silence over dur."""
    n = int(dur * SR); return osc(kind, f, dur, f2) * vol * np.exp(-np.arange(n) / SR / (dur / 7))
def _bnoise(dur, vol, lo, hi):
    n = int(dur * SR); return band(noise(dur), lo, hi) * vol * 3 * np.exp(-np.arange(n) / SR / (dur / 7))
def tok(mx, t, v=.8):
    """New hit sound: soft wooden 'tok' (two falling sines + a tiny click)."""
    mx.add(_tone('sine', 900, .05, .18 * v, 600), t); mx.add(_tone('sine', 330, .07, .2 * v, 220), t)
    mx.add(_bnoise(.015, .12 * v, 1200, 2400), t)
def tok_hr(mx, t):
    tok(mx, t, 1.1); mx.add(_tone('sine', 170, .2, .3, 40), t); mx.add(_bnoise(.09, .18, 600, 1100), t)
    mx.add(_tone('tri', 659, .35, .04), t + .18); mx.add(_tone('tri', 988, .5, .035), t + .3)
def old_tick(mx, t, v=.4):
    """The old hit sound (before 12/6) for before/after: highpass hiss + square drop."""
    n = int(.06 * SR); mx.add(hp(hp(noise(.06))) * .6 * v * np.exp(-np.arange(n) / SR / .009), t)
    mx.add(_tone('square', 240, .09, .14 * v, 80), t)
def gold_chime(mx, t):
    for q, f in enumerate([523, 659, 784, 1047, 1319, 1568, 2093]): mx.add(_tone('square', f, .12, .06), t + q * .045)
def gold_on(mx, t):
    mx.add(_tone('tri', 1568, .12, .12), t); mx.add(_tone('tri', 1568, .2, .12), t + .18)

CALM = [[79,0,0,76,0,0,74,76],[72,0,0,0,0,0,69,72],[77,0,0,76,0,0,72,0],[74,0,0,0,71,0,74,0],
 [79,0,0,76,0,0,79,81],[84,0,0,81,0,0,79,0],[77,0,76,0,74,0,71,0],[72,0,0,0,0,0,0,0],
 [69,0,72,0,77,0,0,76],[74,0,71,0,74,0,0,79],[76,0,0,0,71,0,0,0],[72,0,0,76,0,0,74,72],
 [69,0,72,0,77,0,76,74],[74,0,0,79,0,0,77,76],[76,0,0,72,0,0,79,0],[74,0,0,0,0,0,0,0]]
CHORD = {0: [0, 4, 7, 11], 9: [0, 3, 7, 10], 5: [0, 4, 7, 11], 7: [0, 4, 7, 9], 4: [0, 3, 7, 10]}
def _chord(r):
    b = r + 24
    while b > 62: b -= 12
    return [b + x for x in CHORD[r % 12]]
def _soft(kind, f, dur, vol, att):
    n = int(dur * SR); t = np.arange(n) / SR
    return osc(kind, f, dur) * vol * np.minimum(1, t / att) * np.exp(-np.maximum(0, t - att) / (dur / 6))
def _pad(f, dur, vol):
    n = int((dur + .8) * SR); t = np.arange(n) / SR; a = min(.4, dur * .3)
    e = np.where(t < a, t / a, np.where(t < dur * .7, 1, np.exp(-(t - dur * .7) / (dur * .12))))
    return osc('tri', f, dur + .8) * vol * e
def pad_music(mx, t0, t1, gain=1.0, bpm=72):
    """New background music: calm pad chords, slow sine bass, sparse sine melody with a long echo, no drums."""
    e = 60 / bpm / 2; t = t0; i = 0; dl = 60 / bpm * .75
    while t < t1:
        bar, pos = (i // 8) % 16, i % 8; r0 = ROOTS[bar]; split = isinstance(r0, list)
        n = CALM[bar][pos]
        if n and pos in (0, 3, 4):
            s = _soft('sine', mtof(n), e * 3, .06, .06)
            for k in range(4): mx.add(s * (1 if k == 0 else .35 * .4 ** (k - 1)), t + k * dl, gain, (-.2, .2)[k % 2] if k else 0)
        if pos == 0 or (split and pos == 4):
            r = (r0[0] if pos < 4 else r0[1]) if split else r0; d = e * (4 if split else 8)
            for m in _chord(r): mx.add(_pad(mtof(m), d + e * .5, .03), t, gain)
            mx.add(_soft('sine', mtof(r + 12), d, .1, .08), t, gain)
        t += e; i += 1
