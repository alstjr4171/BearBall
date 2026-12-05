"""Golden ball check: an attentive player catches every golden ball (x3 for 30 s every 2-5 min, mean 3.5 min),
which works out to x(1 + 2*30/210) = x1.29 average income. Compares season pacing with and without it."""
import shop, newbal
from shop import ShopGame
ShopGame.F=8.0
base_income=ShopGame.income
for label,boost in [('황금 공 없음',1.0),('황금 공 다 잡음 (평균 ×1.29)',1+2*30/210)]:
    ShopGame.income=lambda s,lv=None,own=None,up=None,b=boost:tuple(v*b for v in base_income(s,lv,own,up))
    g=ShopGame({'total':0,'bank':0,'cl':{}},1.5);pts=[]
    for w in (1,3,5,7):g.run_until(w);pts.append(f'{w}승 {newbal.fmt(g.t)}')
    print(label,'S1',' · '.join(pts))
    newbal.run(1.5,seasons=6,label='  '+label)
