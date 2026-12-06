"""Rough economy simulation of Bearball (greedy buyer) to check pacing per season."""
import math, sys, os
TRAIN=[('bat',10,float(os.environ.get('BATG',1.55)),999),('speed',25,1.65,20),('eye',250,2.2,15),('coach',400,2.6,10),('power',600,2.8,int(os.environ.get('PMAX',20))),('multi',8000,6,9),('analyst',8000,5,10)]
PL=[('kid',.2,15),('student',1,100),('worker',8,1100),('family',47,12000),('mascot',120,5e4),('leader',260,1.3e5),('band',700,5e5),('season',1400,1.4e6),('vip',7800,2e7),('ufo',44000,3.3e8)]
MS=[25,50,100,200,300,400]
import os
AN_K=float(os.environ.get('ANK',.05))
tier=lambda n:sum(n>=m for m in MS)
NODES={'hrb':(1,1.6,10),'trainer':(1,1.6,10),'dbl':(3,1.8,5),'spring':(4,2,4),'clutch':(5,2,4),'batking':(30,1,1),
 'raise':(1,1.5,20),'camp':(2,2.5,5),'idle':(2,2,5),'media':(3,1.6,10),'trust':(4,1.8,6),'fs':(40,1,1),
 'scout':(1,1.6,10),'fanclub':(2,1.6,10),'regular':(3,2,5),'fullhouse':(5,2,3),'cheer':(3,1.8,5),'nation':(35,1,1)}
BR={'실력':['hrb','trainer','dbl','spring','clutch'],'브랜드':['raise','camp','idle','media','trust'],'팬덤':['scout','fanclub','regular','fullhouse','cheer']}
STAR={'실력':'batking','브랜드':'fs','팬덤':'nation'}
PAR={'hrb':'c','trainer':'hrb','dbl':'hrb','spring':'trainer','clutch':'dbl','raise':'c','camp':'raise','idle':'raise','media':'raise','trust':'media','scout':'c','fanclub':'scout','regular':'scout','fullhouse':'scout','cheer':'fullhouse'}

class Game:
    def __init__(s,career,G=1.5):
        s.c=career; s.G=G; s.reset()
    def CL(s,k): return s.c['cl'].get(k,0)
    def reset(s):
        s.coins=10**(2+s.CL('camp')) if s.CL('camp') else 0; s.total=0; s.wins=0; s.inning=1; s.prog=0; s.t=0
        s.lv={k[0]:0 for k in TRAIN}; s.own={p[0]:0 for p in PL}
        if s.CL('spring'): s.lv['bat']=5*s.CL('spring'); s.lv['speed']=min(25,5*s.CL('spring'))
        if s.CL('regular'): s.own['kid']=10*s.CL('regular'); s.own['student']=5*s.CL('regular')
    def MB(s): return 2.5 if s.CL('nation') else 2
    def cheerN(s): t=sum(s.own.values()); return sum(t>=v for v in (150,300,450,600))
    def mult(s):
        cm=(1+(.08 if s.CL('fs') else .05)*s.c['total'])*(1+.25*s.CL('raise'))*(1+.05*s.CL('fullhouse')*s.cheerN())
        return (1+(.3+.05*s.CL('trust'))*s.wins)*cm
    def income(s,lv=None,own=None):
        lv=lv or s.lv; own=own or s.own; m=s.mult(); MB=s.MB()
        g=min(tier(own[p[0]]) for p in PL)
        cps=sum(own[p]*c*MB**tier(own[p])*MB**g*m*(1+.25*s.CL('fanclub')) for p,c,b in PL)
        bp=2*(1+lv['bat'])*2**(lv['bat']//10)*m
        si=max(.4,2*.92**lv['speed']); ei=max(.25,si/s.G); gb=max(1,.25/(si/s.G))
        balls=1+lv['multi']
        an=cps*AN_K*min(10,lv['analyst'])*ei/balls
        h=.03+.012*lv['coach']+.1*s.CL('batking'); d=.15+.02*lv['eye']+.03*s.CL('dbl'); hm=10+2*lv['power']+4*s.CL('hrb')
        avg=h*hm+d*2+(1-h-d)
        auto=(bp+an)*avg*balls/ei*gb
        return cps,auto
    def target(s): return 1000*1.23**(s.wins*9+s.inning-1)
    def cands(s):
        inc=sum(s.income()); td=.95**s.CL('trainer'); pd=.95**s.CL('scout'); out=[]
        for k,b,g,mx in TRAIN:
            if s.lv[k]>=mx: continue
            cost=math.ceil(b*g**s.lv[k]*td); lv=dict(s.lv); lv[k]+=1; d=sum(s.income(lv=lv))-inc
            if d>0: out.append((max(0,cost-s.coins)/inc+cost/d,cost,'t',k))
        for k,c,b in PL:
            cost=math.ceil(b*1.15**s.own[k]*pd); own=dict(s.own); own[k]+=1; d=sum(s.income(own=own))-inc
            if d>0: out.append((max(0,cost-s.coins)/inc+cost/d,cost,'p',k))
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
                else: s.own[k]+=1
        return s
    def offer(s): return math.floor(math.cbrt(max(0,s.total)/1e6)*(1+.1*s.CL('media')))

def open_(c,n):
    if n in STAR.values():
        br=[b for b,v in STAR.items() if v==n][0]; return all(c['cl'].get(m,0)>=3 for m in BR[br])
    p=PAR[n]; return p=='c' or c['cl'].get(p,0)>=1
def spend(c):
    while True:
        opts=[]
        for n,(b,g,mx) in NODES.items():
            l=c['cl'].get(n,0)
            if l<mx and open_(c,n):
                cost=round(b*g**l)
                if cost<=c['bank']: opts.append((cost+(0 if n in ('raise',) else .5),cost,n))
        if not opts: return
        _,cost,n=min(opts); c['bank']-=cost; c['cl'][n]=c['cl'].get(n,0)+1

def fmt(t):
    return f'{t/60:5.1f}m' if t<3600 else f'{t/3600:5.2f}h'
if __name__=='__main__':
    G=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
    policy=sys.argv[2] if len(sys.argv)>2 else 'best'
    c={'total':0,'bank':0,'cl':{}}; cum=0
    print(f'G={G} policy={policy}')
    for season in range(1,21):
        best=None; rows=[]
        g=Game(c,G)
        for w in range(5,13):
            g.run_until(w); rows.append((w,g.t,g.offer(),sum(g.own.values()),dict(g.lv)))
        if policy=='five': pick=rows[0]
        else: pick=max(rows,key=lambda r:r[2]/r[1])
        w,t,o,crowd,lv=pick; cum+=t
        c['total']+=o; c['bank']+=o; spend(c)
        print(f'S{season:2d} sign@{w}승 {fmt(t)} (누적 {fmt(cum)}) 인지도 +{o:4d} 통산 {c["total"]:5d} 관중 {crowd:5d} bat{lv["bat"]} spd{lv["speed"]} multi{lv["multi"]} an{lv["analyst"]} | 5승 {fmt(rows[0][1])}/{rows[0][2]}  8승 {fmt(rows[3][1])}/{rows[3][2]}')
    print('nodes', c['cl'])
