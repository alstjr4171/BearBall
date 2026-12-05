"""Special shop check: per-type milestone x2 becomes a bought upgrade (unlocks at MS[k] owned, costs F x the price of
unit MS[k]). Compares season pacing with the automatic milestones (F=None)."""
import math, sys, econ, newbal
from econ import Game, PL, MS, tier, fmt
class ShopGame(Game):
    F=None
    def reset(s):
        super().reset(); s.up={p[0]:0 for p in PL}
    def mt(s,k,own): return tier(own) if s.F is None else s.up[k]
    def income(s,lv=None,own=None,up=None):
        lv=lv or s.lv; own=own or s.own; up=up or getattr(s,'up',{p[0]:0 for p in PL}); m=s.mult(); MB=s.MB()
        g=min(tier(own[p[0]]) for p in PL)
        t=(lambda k:tier(own[k])) if s.F is None else (lambda k:up[k])
        cps=sum(own[p]*c*MB**t(p)*MB**g*m*(1+.25*s.CL('fanclub')) for p,c,b in PL)
        bp=2*(1+lv['bat'])*2**(lv['bat']//10)*m
        si=max(.4,2*.92**lv['speed']); ei=max(.25,si/s.G); gb=max(1,.25/(si/s.G)); balls=1+lv['multi']
        an=cps*econ.AN_K*min(10,lv['analyst'])*ei/balls
        h=.03+.012*lv['coach']+.1*s.CL('batking'); d=.15+.02*lv['eye']+.03*s.CL('dbl'); hm=10+2*lv['power']+4*s.CL('hrb')
        return cps,(bp+an)*(h*hm+d*2+(1-h-d))*balls/ei*gb
    def cands(s):
        best=super().cands()
        if s.F is None: return best
        inc=sum(s.income()); pd=.95**s.CL('scout'); out=[best]
        for k,c,b in PL:
            n=s.up[k]
            if n<len(MS) and s.own[k]>=MS[n]:
                cost=math.ceil(s.F*b*1.15**MS[n]*pd); up=dict(s.up); up[k]+=1; d=sum(s.income(up=up))-inc
                if d>0: out.append((max(0,cost-s.coins)/inc+cost/d,cost,'u',k))
        return min(out)
    def run_until(s,wins):
        while s.wins<wins:
            sc,cost,kind,k=s.cands(); inc=sum(s.income())
            ta=max(0,(cost-s.coins)/inc); ti=(s.target()-s.prog)/inc
            if ti<ta:
                dt=ti; s.t+=dt; s.coins+=inc*dt; s.total+=inc*dt; s.prog=0; s.inning+=1
                if s.inning>9: s.inning=1; s.wins+=1
            else:
                dt=ta; s.t+=dt; s.coins+=inc*dt; s.total+=inc*dt; s.prog+=inc*dt; s.coins-=cost
                if kind=='t': s.lv[k]+=1
                elif kind=='u': s.up[k]+=1
                else: s.own[k]+=1
        return s
newbal.Game=ShopGame
econ.Game=ShopGame
if __name__=='__main__':
  for F in [None]+[float(x) for x in sys.argv[1:]]:
      ShopGame.F=F
      # season 1 checkpoints
      g=ShopGame({'total':0,'bank':0,'cl':{}},1.5); pts=[]
      for w in (1,3,5,7): g.run_until(w); pts.append(f'{w}승 {fmt(g.t)}')
      print(f'F={F}: S1 '+' · '.join(pts)+f' | 산 업그레이드 {sum(g.up.values())}개')
      newbal.run(1.5,seasons=12,label=f'  F={F} 시즌 진행 (탭 적당히)')
