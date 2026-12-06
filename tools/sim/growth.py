"""7-day growth curve (12/6): same idea as the Cookie Clicker growth plot. One player plays non-stop for DAYS days with
the current game (special shop v2, golden balls caught, 3 taps/s), signs each contract at the win count that pays the
most fame per minute (+2 min for the contract screen), spends fame greedily on the tree. Records coins held and coins
earned over time, then draws the plots to OUT."""
import sys, math, time
import econ, newbal, shop2
from shop2 import G2

DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 7
OUT = sys.argv[2] if len(sys.argv) > 2 else 'growth'
END = DAYS * 86400
SIGN_GAP = 120  # seconds spent on the contract screen between seasons

T, HELD, EARN, FAME, SEASON = [], [], [], [], []
REC_DT = 20.0


class Rec(G2):
    clock0 = 0.0
    earned0 = 0.0
    log = None

    def step(s, dt):
        inc = super().step(dt)
        if s.log is not None:
            now = s.clock0 + s.t
            if not s.log or now - s.log[-1][0] >= REC_DT:
                s.log.append((now, s.coins, s.earned0 + s.total))
        return inc

    def run_until(s, wins):
        while s.wins < wins:
            sc, cost, kind, k = s.cands(); inc = sum(s.income())
            ta = max(0, (cost - s.coins) / inc); ti = (s.target() - s.prog) / inc
            if ti < ta:
                s.step(ti); s.prog = 0; s.inning += 1
                if s.inning > 9: s.inning = 1; s.wins += 1
            else:
                s.step(ta); s.prog += inc * ta; s.coins -= cost
                if s.log is not None: s.log.append((s.clock0 + s.t, s.coins, s.earned0 + s.total))  # the dip after a buy
                if kind == 't': s.lv[k] += 1
                elif kind == 's': s.sb.add(k)
                else: s.own[k] += 1
                s.bulk(kind, k)
        return s

    def items(s):
        out = shop2.G2.items(s)
        for p, c in _PL:
            b = BASEP[p]
            for k, n in enumerate(_MS):
                id = TIER_ID[p][k]
                if id in s.sb: continue
                if s.own[p] >= n: out.append((id, math.ceil(float(os.environ.get('UPF', 8)) * b * 1.15 ** n * .95 ** s.CL('scout')), True))
                break
        return out

    def bulk(s, kind, k):
        # like the in-game Max button: keep buying the same thing while one more costs under 5% of the coins on hand
        if kind == 'p':
            b = BASEP[k]; pd = .95 ** s.CL('scout')
            while True:
                cost = math.ceil(b * 1.15 ** s.own[k] * pd)
                if cost > .05 * s.coins: break
                s.coins -= cost; s.own[k] += 1
        elif kind == 't':
            b, gr, mx = TR[k]; td = .95 ** s.CL('trainer')
            while s.lv[k] < mx:
                cost = math.ceil(b * gr ** s.lv[k] * td)
                if cost > .05 * s.coins: break
                s.coins -= cost; s.lv[k] += 1


from econ import tier as _tier
_PL = [(p, c) for p, c, b in econ.PL]
BASEP = {p: b for p, c, b in econ.PL}
TR = {k: (b, g, mx) for k, b, g, mx in econ.TRAIN}
_SN = dict(shop2.SNACKS)
_TAP = [id for id, _, _ in shop2.TAPG]


import bisect
import os
FAMEB = float(os.environ.get('FAME', .05)); WINB = float(os.environ.get('WINB', .3)); GLOBAL = os.environ.get('GLOBAL', '1') == '1'
CBRT = float(os.environ.get('CBRT', 0))
ANA_NEW = os.environ.get('ANA', '1') == '1'
BK = float(os.environ.get('BK', 1)); ECON = float(os.environ.get('ECON', .3)); IDLE = os.environ.get('IDLE', '0') == '1'; BEXP = os.environ.get('BEXP', '0') == '1'
_MS = [int(x) for x in os.environ.get('MS', '1,5,25,50,100,200').split(',')]
TIER_ID = {p: [f't_{p}_{k}' for k in range(6)] for p, c in _PL}


def _prep(s):
    # career-side numbers are fixed for a whole season: work them out once
    CL = s.c['cl'].get
    s._k = dict(fs=CL('fs', 0), raise_=CL('raise', 0), fullhouse=CL('fullhouse', 0), trust=CL('trust', 0), fanclub=CL('fanclub', 0),
                batking=CL('batking', 0), dbl=CL('dbl', 0), hrb=CL('hrb', 0), nation=CL('nation', 0))
    k = s._k
    s._cm = (1 + (FAMEB * 1.6 if k['fs'] else FAMEB) * s.c['total']) * (1 + .25 * k['raise_'])
    s._MB = 2.5 if k['nation'] else 2


def _income(s, lv=None, own=None, sb=None):
    lv = lv or s.lv; own = own or s.own; sb = s.sb if sb is None else sb
    if not hasattr(s, '_k'): _prep(s)
    k = s._k; MB = s._MB
    tot = 0; ts = {}; g = 99
    for p, c in _PL:
        n = own[p]; tot += n; t = 0
        while t < 6 and TIER_ID[p][t] in sb: t += 1
        ts[p] = t
        if t < g: g = t
    ch = (tot >= 150) + (tot >= 300) + (tot >= 450) + (tot >= 600)
    m = (1 + (WINB + WINB / 6 * k['trust']) * s.wins) * s._cm * (1 + .05 * k['fullhouse'] * ch) * ECON
    for id in sb:
        if id in _SN: m *= 1 + _SN[id] / 100
    fan = (1 + .25 * k['fanclub']) * (MB ** g if GLOBAL else 1) * m
    pm = {}
    for id, a, b in shop2.PAIRS:
        if id in sb: pm[a] = pm.get(a, 1) * 2; pm[b] = pm.get(b, 1) * (1 + .01 * own[a])
    cps = 0.0
    for p, c in _PL:
        n = own[p]
        if n: cps += n * c * MB ** ts[p] * fan * pm.get(p, 1)
    bp = BK * (1 + lv['bat']) * (2 ** (lv['bat'] // 10) if BEXP else 1) * m
    si = max(.4, 2 * .92 ** lv['speed']); ei = max(.25, si / s.G); gb = max(1, .25 / (si / s.G)); balls = 1 + lv['multi']
    an = cps * econ.AN_K * min(10, lv['analyst']) * ei / balls
    h = .03 + .012 * lv['coach'] + .1 * k['batking']; d = .15 + .02 * lv['eye'] + .03 * k['dbl']; hm = 10 + 2 * lv['power'] + 4 * k['hrb']
    avg = h * hm + d * 2 + (1 - h - d)
    if ANA_NEW:
        ak = 25 - 2 * min(10, lv['analyst']) if lv['analyst'] else 0
        avgA = avg + ((hm - avg) / (ak * balls) if ak else 0)
        auto = (bp * avgA + an) * balls / ei * gb
    else:
        auto = (bp + an) * avg * balls / ei * gb; avgA = avg
    tp = 0
    for id in _TAP:
        if id in sb: tp += .01
    tap = shop2.TAPS * ((bp * avgA + an + cps * tp) if ANA_NEW else (bp + an + cps * tp) * avg) * gb
    f = 2 ** (('lucky7' in sb) + ('charm' in sb)); gm = 1 + 2 * (60 if 'gglove' in sb else 30) / (210 / f)
    if IDLE: gm = 1; tap = 0
    s._tap = tap * gm
    return cps * gm, (auto + tap) * gm


Rec.income = _income


def main():
    c = {'total': 0, 'bank': 0, 'cl': {}, 'best': 4}
    clock, earned, season = 0.0, 0.0, 0
    seasons = []
    t0 = time.time()
    while clock < END:
        season += 1
        # play the season once, win by win; remember the state at each win and stop once more wins stop paying
        g = Rec(c, 1.5); g.clock0 = clock; g.earned0 = earned; g.log = [(clock, g.coins, earned)]
        snaps, best = {}, None
        for w in range(5, 31):
            g.run_until(w)
            if CBRT: fame = max(0, math.floor((1 + .1 * g.CL('media')) * ((c.get('earned', 0) + g.total) / CBRT) ** (1 / 3)) - c.get('fameall', 0))
            else: fame = newbal.reward(c['best'], w, g.CL('media'))
            r = fame / (g.t + SIGN_GAP)
            snaps[w] = (g.t, fame, len(g.log), c['tapE'], c['gb'], set(c['ul']), g.total)
            if fame < 1: continue                      # no contract without fame: keep playing
            if best is None or r > best[0]: best = (r, w)
            elif r < .7 * best[0]: break
            if g.t > 2 * 3600: break
        if best is None:                                   # never earned fame within 30 wins: stop the run here
            for tt, held, er in g.log:
                if tt > END: break
                T.append(tt / 3600); HELD.append(max(held, 1)); EARN.append(max(er, 1)); FAME.append(c['total']); SEASON.append(season)
            print(f'  no fame by 30 wins in season {season}'); break
        w = best[1]; tw, fame, n, c['tapE'], c['gb'], c['ul'], total = snaps[w]
        for tt, held, er in g.log[:n]:
            if tt > END: break
            T.append(tt / 3600); HELD.append(max(held, 1)); EARN.append(max(er, 1)); FAME.append(c['total']); SEASON.append(season)
        clock += tw; earned += total
        if clock > END: break
        T.append(clock / 3600); HELD.append(1); EARN.append(max(earned, 1)); FAME.append(c['total']); SEASON.append(season)
        c['earned'] = c.get('earned', 0) + total; c['fameall'] = c.get('fameall', 0) + fame
        c['best'] = max(c['best'], w); c['total'] += fame; c['bank'] += fame; econ.spend(c)
        seasons.append((season, clock / 3600, w, tw, fame, c['total']))
        clock += SIGN_GAP
        if season % 100 == 0: print(f'  ... S{season} {clock/3600:.1f}h fame {c["total"]} ({time.time()-t0:.0f}s)', flush=True)
    return seasons, earned


def plot(seasons):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(T, HELD, lw=1.2, color='#1f77b4', label='Coins held')
    ax.set_yscale('log'); ax.set_xlabel('Elapsed time (hours)'); ax.set_ylabel('Coins held (log scale)')
    ax.set_title(f'BearBall growth simulation ({DAYS:g} days)'); ax.grid(alpha=.3); ax.legend(loc='upper left')
    fig.tight_layout(); fig.savefig(OUT + '_held.png', dpi=110); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(T, EARN, lw=2.4, color='#1f77b4', label='Total coins earned (all seasons)')
    ax.plot(T, HELD, lw=.9, color='#ff7f0e', alpha=.7, label='Coins currently held')
    ax.set_yscale('log'); ax.set_xlabel('Elapsed time (hours)'); ax.set_ylabel('Coins (log scale)')
    ax.set_title(f'BearBall growth curve ({DAYS:g} days)'); ax.grid(alpha=.3)
    ax2 = ax.twinx(); ax2.plot(T, FAME, lw=1.6, color='#2ca02c', label='Fame (career)'); ax2.set_ylabel('Fame')
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1 + h2, l1 + l2, loc='upper left')
    fig.tight_layout(); fig.savefig(OUT + '_total.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    seasons, earned = main()
    print(f'seasons {len(seasons)}, total earned {earned:.3g}, fame {seasons[-1][5] if seasons else 0}')
    for s in seasons:
        if s[0] in (1, 2, 3, 4, 5, 10, 20, 50, 100, 200, 500) or s is seasons[-1]:
            print(f'  S{s[0]:4d} at {s[1]:6.2f}h  {s[2]:2d}승 {s[3]/60:5.1f}분  +{s[4]} 인지도 → {s[5]}')
    plot(seasons)
