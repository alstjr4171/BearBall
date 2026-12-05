import math, econ
from econ import Game, fmt
def reward(best,w,media):
    if w<5: return 0
    base=w-3; rec=sum(2*(k-4) for k in range(max(best,4)+1,w+1))
    return math.floor((base+rec)*(1+.1*media))
def run(G=1.5, seasons=60, label=''):
    c={'total':0,'bank':0,'cl':{},'best':4}; cum=0; out=[]
    for s in range(1,seasons+1):
        g=Game(c,G); rows=[]
        for w in range(5,31):
            g.run_until(w); rows.append((w,g.t,reward(c['best'],w,g.CL('media')),sum(g.own.values())))
            if g.t>2*3600: break
        w,t,o,crowd=max(rows,key=lambda r:r[2]/(r[1]+120)); cum+=t; c['best']=max(c['best'],w)
        c['total']+=o; c['bank']+=o; econ.spend(c); out.append((s,w,t,o,c['total'],cum,crowd,sum(c['cl'].values()),c['cl'].get('raise',0)))
    print(label)
    for r in out:
        s,w,t,o,T,cum,crowd,tl,ra=r
        if s in (1,2,3,4,5,6,8,10,12,15,20,25,30,40,50,60): print(f'  S{s:2d} {w:2d}승 {fmt(t)} +{o:3d} 통산{T:5d} 누적{fmt(cum)} 관중{crowd:4d} 트리Lv{tl:3d}/113 몸값{ra}')
if __name__=="__main__": run(1.5,label="탭 적당히 (G=1.5)")
if __name__=="__main__": run(1.0,seasons=30,label="방치 (G=1.0)")
