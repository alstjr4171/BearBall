"""Chiptune soundtrack + game SFX for the short, synthesized to match the game's own music and sounds."""
import json, numpy as np, wave
SR, DUR = 44100, 26.0
N = int(SR * DUR)
mix = np.zeros(N)
rng = np.random.default_rng(1)
ev = json.load(open('events.json'))

def add(sig, t, gain=1.0):
    i = int(t * SR)
    if i >= N: return
    j = min(N, i + len(sig)); mix[i:j] += sig[:j - i] * gain

def env(n, a=0.002, decay=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) if a > 0 else np.ones(n)
    if decay: e *= np.exp(-t / decay)
    return e

def osc(kind, f, dur, f2=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f if f2 is None else f * (f2 / f) ** (t / dur)
    ph = np.cumsum(2 * np.pi * fr / SR)
    if kind == 'square': s = np.sign(np.sin(ph))
    elif kind == 'pulse': s = np.where((ph / (2 * np.pi)) % 1 < .25, 1.0, -1.0)
    elif kind == 'tri': s = 2 / np.pi * np.arcsin(np.sin(ph))
    else: s = np.sin(ph)
    return s

def noise(dur, hp=None):
    s = rng.uniform(-1, 1, int(dur * SR))
    if hp: s = np.diff(np.concatenate([[0], s]))  # crude high-pass
    return s

mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
LEAD=[[67,72,76,72,79,0,76,0],[69,72,76,72,81,0,79,76],[77,0,76,74,72,0,69,72],[74,0,71,74,79,0,0,0],
 [67,72,76,72,79,0,84,0],[81,79,76,79,81,0,76,0],[77,76,74,72,74,76,79,0],[84,0,79,0,72,0,0,0],
 [72,0,77,0,81,0,77,76],[74,0,79,0,83,0,79,77],[76,0,79,0,83,81,79,76],[81,0,0,79,76,0,72,0],
 [77,77,0,77,81,0,77,0],[79,79,0,79,83,0,86,0],[84,0,79,76,72,76,79,84],[83,0,79,0,74,0,71,0]]
ROOTS=[36,33,41,43,36,33,[41,43],36,41,43,40,33,41,43,36,43]
BASS=[0,12,0,12,0,12,7,12]

# ---- music: the game's 16-bar loop; a little faster and an octave up once grit hits MAX (like in game) ----
G0 = 6.5            # video time of game frame 75
def gtime(f): return f / 30 if f < 75 else G0 + (f - 75) / 30
T_MAX = gtime(346)
music = np.zeros(N); t = 0.0; i = 0
while t < DUR - 2.6:          # music stops under the end card, which gets its own jingle
    bpm = 168 if t >= T_MAX else 138
    e = 60 / bpm / 2
    bar, pos = (i // 8) % 16, i % 8
    n = LEAD[bar][pos]
    if n:
        nx = LEAD[bar][pos + 1] if pos < 7 else 1
        d = e * (.9 if nx else 1.8)
        s = osc('pulse', mtof(n + (12 if t >= T_MAX else 0)), d) * env(int(d * SR), .003, d * .6) * .05
        add(s, t); add(s * .35, t + e * 1.5)  # echo
    r = ROOTS[bar]; r = (r[0] if pos < 4 else r[1]) if isinstance(r, list) else r
    add(osc('tri', mtof(r + BASS[pos]), e * .85) * env(int(e * .85 * SR), .003, e * .5) * .16, t)
    if pos in (0, 4): add(osc('sine', 150, .13, 45) * env(int(.13 * SR), .001, .05) * .45, t)
    if pos in (2, 6): add(noise(.11, True) * env(int(.11 * SR), .001, .03) * .12, t)
    add(noise(.03, True) * env(int(.03 * SR), .001, .01) * (.03 if pos % 2 else .05), t)
    t += e; i += 1
mix += music * 0.9

# ---- SFX from the captured events ----
def crack(t, g=1.0):
    add(noise(.06, True) * env(int(.06 * SR), .001, .015) * .55 * g, t)
    add(osc('square', 240, .09, 80) * env(int(.09 * SR), .001, .03) * .12 * g, t)
def hr(t):
    crack(t, 1.2)
    for k, f in enumerate([523, 659, 784, 1047, 784, 1047]):
        add(osc('square', f, .14) * env(int(.14 * SR), .002, .06) * .06, t + .12 + k * .08)
    cr = noise(1.8) ; cr = np.convolve(cr, np.ones(30) / 30, 'same')
    add(cr * env(len(cr), .3, .9) * .5, t + .15)
for h in ev['hits']:
    tt = gtime(h['f'])
    if tt > DUR - 3.1: continue
    if 2.5 <= tt < 6.5: continue
    hr(tt) if h['hr'] else crack(tt)
taps = ev['taps']
for f, x, y in taps:
    k = f - 150
    stage = 0 if k < 0 else min(4, int((k // 4 + 1) * 2 / 25)) if f < 346 else 4
    add(osc('square', 520 + stage * 140, .05) * env(int(.05 * SR), .001, .02) * .035, gtime(f))
for f, key, x, y in ev['buys']:
    t0 = gtime(f)
    add(osc('square', 988, .06) * env(int(.06 * SR), .001, .03) * .08, t0)
    add(osc('square', 1319, .14) * env(int(.14 * SR), .001, .06) * .08, t0 + .06)
# MAX reached: sparkle run
for k, f in enumerate([523, 659, 784, 1047, 1319, 1568, 2093]):
    add(osc('square', f, .12) * env(int(.12 * SR), .001, .05) * .06, T_MAX + k * .045)
# wipe whoosh in before/after
wh = noise(.5); wh = np.convolve(wh, np.ones(8) / 8, 'same')
add(wh * np.sin(np.linspace(0, np.pi, len(wh))) * .25, 2.5 + 52 / 30)
# title hits (S1 text pops)
for k, fr in enumerate([0, 6, 12]):
    add(osc('square', [659, 784, 1047][k], .1) * env(int(.1 * SR), .001, .05) * .07, fr / 30)
# end jingle (the game's win fanfare)
t_end = 23.0
for f, d, l in [(392, 0, .12), (523, .14, .12), (659, .28, .12), (784, .42, .3), (659, .78, .12), (784, .92, .6)]:
    add(osc('square', f, l) * env(int(l * SR), .002, l * .6) * .08, t_end + .3 + d)
    add(osc('tri', f / 2, l) * env(int(l * SR), .002, l * .6) * .12, t_end + .3 + d)

# fade out last 0.6 s, normalize, write stereo 16-bit
fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix /= max(1e-9, np.max(np.abs(mix))) / 0.89
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
st = np.repeat(pcm[:, None], 2, axis=1)
with wave.open('out/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('audio ok', len(mix) / SR)
