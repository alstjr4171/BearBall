"""Special shop v2 (12/6 evening): crowd x2 milestones automatic again + tap gear, luck, crowd combos, snacks.
Scoops are left out (2nd season on, random). Golden balls: an attentive player catches every one.
Taps: TAPS per second on top of the grit factor G, each tap is one ball at the auto-swing power.
Compares season pacing with the old game (milestones automatic, golden ball x1.29 on average)."""
import math, sys, econ, newbal
from econ import Game, PL, tier, fmt

TAPS = 3.0
TAPG = [('grip', 1e3, 5e4), ('wrist', 1e5, 5e6), ('donut', 1e7, 5e8), ('spikes', 1e9, 5e10), ('hof', 1e11, 5e12)]
LUCK = [('lucky7', 7, 7777777), ('charm', 27, 777777777), ('gglove', 77, 77777777777)]
PAIRS = [('kidszone', 'kid', 'family'), ('union', 'student', 'leader'), ('company', 'worker', 'season'),
         ('mascotdance', 'mascot', 'band'), ('vipufo', 'vip', 'ufo')]
SNACKS = [('popcorn', 1), ('hotdog', 2), ('slush', 3), ('helmetice', 3), ('tteok', 4), ('squid', 4), ('chicken', 5), ('cake', 5)]
PAIR_N, PAIR_F = 15, 50
BASE = {p: b for p, c, b in PL}


class G2(Game):
    NEW = True

    def reset(s):
        super().reset()
        s.sb = set()
        for k in ('tapE', 'gb'):
            s.c.setdefault(k, 0)
        s.c.setdefault('ul', set())

    def gold(s, sb=None):
        sb = s.sb if sb is None else sb
        f = 2 ** (('lucky7' in sb) + ('charm' in sb)) if s.NEW else 1
        sec = 60 if 'gglove' in sb else 30
        return 1 + 2 * sec / (210 / f), 210 / f  # average multiplier, mean seconds between balls

    def items(s):
        out = []
        for i, (id, need, cost) in enumerate(TAPG): out.append((id, cost, s.c['tapE'] >= need))
        for id, n, cost in LUCK: out.append((id, cost, s.c['gb'] >= n))
        for id, a, b in PAIRS: out.append((id, PAIR_F * BASE[b], s.own[a] >= PAIR_N and s.own[b] >= PAIR_N))
        for k, (id, pc) in enumerate(SNACKS):
            need = 5 * 10 ** (4 + k); out.append((id, need * 20, s.total >= need))
        return out

    def income(s, lv=None, own=None, sb=None):
        lv = lv or s.lv; own = own or s.own; sb = s.sb if sb is None else sb
        m = s.mult(); MB = s.MB()
        if s.NEW:
            for id, pc in SNACKS:
                if id in sb: m *= 1 + pc / 100
        g = min(tier(own[p[0]]) for p in PL)

        def pm(p):
            r = 1
            if not s.NEW: return r
            for id, a, b in PAIRS:
                if id in sb:
                    if p == a: r *= 2
                    elif p == b: r *= 1 + .01 * own[a]
            return r
        cps = sum(own[p] * c * MB ** tier(own[p]) * MB ** g * m * (1 + .25 * s.CL('fanclub')) * pm(p) for p, c, b in PL)
        bp = 2 * (1 + lv['bat']) * 2 ** (lv['bat'] // 10) * m
        si = max(.4, 2 * .92 ** lv['speed']); ei = max(.25, si / s.G); gb = max(1, .25 / (si / s.G)); balls = 1 + lv['multi']
        an = cps * econ.AN_K * min(10, lv['analyst']) * ei / balls
        h = .03 + .012 * lv['coach'] + .1 * s.CL('batking'); d = .15 + .02 * lv['eye'] + .03 * s.CL('dbl'); hm = 10 + 2 * lv['power'] + 4 * s.CL('hrb')
        avg = h * hm + d * 2 + (1 - h - d)
        auto = (bp + an) * avg * balls / ei * gb
        tp = sum(id in sb for id, _, _ in TAPG) * .01 if s.NEW else 0
        tap = TAPS * (bp + an + cps * tp) * avg * gb if s.NEW else 0
        gm = s.gold(sb)[0]
        s._tap = tap * gm
        return cps * gm, (auto + tap) * gm

    def cands(s):
        best = super().cands()
        if not s.NEW: return best
        inc = sum(s.income()); out = [best]
        for id, cost, ok in s.items():
            if id in s.sb or not (ok or id in s.c['ul']): continue
            d = sum(s.income(sb=s.sb | {id})) - inc
            if d > 0: out.append((max(0, cost - s.coins) / inc + cost / d, cost, 's', id))
            elif id in ('lucky7', 'charm', 'gglove') and cost < s.coins * .2: out.append((0, cost, 's', id))
        return min(out)

    def step(s, dt):
        inc = sum(s.income()); s.t += dt; s.coins += inc * dt; s.total += inc * dt
        s.c['tapE'] += s._tap * dt; s.c['gb'] += dt / s.gold()[1]
        if s.NEW:
            for id, cost, ok in s.items():
                if ok: s.c['ul'].add(id)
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
                if kind == 't': s.lv[k] += 1
                elif kind == 's': s.sb.add(k)
                else: s.own[k] += 1
        return s


newbal.Game = G2
econ.Game = G2
if __name__ == '__main__':
    for new in (False, True):
        G2.NEW = new
        c = {'total': 0, 'bank': 0, 'cl': {}}
        g = G2(c, 1.5); pts = []
        for w in (1, 3, 5, 7): g.run_until(w); pts.append(f'{w}승 {fmt(g.t)}')
        lab = '새 상점' if new else '지금(관중 ×2 자동 + 황금 공)'
        print(f'{lab}: S1 ' + ' · '.join(pts) + (f' | 산 것 {sorted(g.sb)} 황금공 {g.c["gb"]:.0f} 탭코인 {g.c["tapE"]:.3g}' if new else ''))
        newbal.run(1.5, seasons=12, label=f'  {lab} 시즌 진행')
