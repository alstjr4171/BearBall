"""First-season pacing with the current settings: python3 season1.py (MS, ANK, UPF, CBRT … env vars as in growth.py)."""
import os,sys
os.environ.update(GLOBAL='0',WINB='.1',FAME='.02',CBRT=os.environ.get('CBRT','1e9'),MS=os.environ.get('MS','1,50,100,200,300,400'),ANK=os.environ.get('ANK','.05'))
sys.path.insert(0,'.')
import growth
from growth import Rec
g=Rec({'total':0,'bank':0,'cl':{},'best':4},1.5);g.log=None;pts=[]
for w in (1,3,5,7,10):
    g.run_until(w);f=int((g.total/float(os.environ['CBRT']))**(1/3));pts.append(f'{w}승 {g.t/60:.0f}분(인지도 {f})')
print(' · '.join(pts),'| 관중',sum(g.own.values()),'단계',sum(1 for x in g.sb if x.startswith('t_')))
