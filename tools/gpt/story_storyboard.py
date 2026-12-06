import math, random
from PIL import Image, ImageDraw
R='/home/claude/bearball/sprites/'
BAT=Image.open(R+'batter.png').convert('RGBA'); FLD=Image.open(R+'fielder.png').convert('RGBA')
PIT=Image.open(R+'pitcher.png').convert('RGBA'); STAD=Image.open(R+'stadium.png').convert('RGBA')
W,H=160,120; INK=(15,26,46,255)
bear=lambda n:BAT.crop((n*80,0,n*80+80,54))
peng=lambda n,flip=False:(lambda im:im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im)(FLD.crop((n*32,182,n*32+32,216)))
random.seed(3)
def px(d,x,y,c): d.point((x,y),fill=c)
def stars(d,n,top=40):
    for _ in range(n):
        x,y=random.randrange(W),random.randrange(top); c=(220,230,255,255); px(d,x,y,c)
        if random.random()<.3: [px(d,x+dx,y+dy,c) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))]
def dugout(im,night=True):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,H),fill=(11,23,54,255) if night else (126,190,240,255))
    if night: stars(d,28)
    else:
        for i,c in enumerate([(255,214,140),(255,188,120),(255,160,110)]): d.rectangle((0,60+i*6,W,66+i*6),fill=c+(255,))
    # light tower
    d.rectangle((128,14,146,22),fill=(70,80,110,255)); d.rectangle((135,22,138,70),fill=(60,70,100,255))
    for i in range(4): d.rectangle((130+i*4,16,132+i*4,20),fill=(180,190,220,255) if not night else (90,100,130,255))
    # dugout box
    d.rectangle((0,30,112,H),fill=(43,53,80,255)); d.rectangle((0,24,118,30),fill=(74,85,120,255)); d.line((0,30,118,30),fill=INK)
    d.rectangle((8,34,104,40),fill=(30,38,60,255))
    # bench
    d.rectangle((6,92,108,97),fill=(160,100,52,255)); d.line((6,92,108,92),fill=(200,140,80,255)); d.rectangle((6,97,108,99),fill=INK)
    for x in (12,100): d.rectangle((x,99,x+3,112),fill=(110,70,40,255))
    # bats leaning
    for x in (2,7): d.line((x,60,x+4,96),fill=(220,180,110,255),width=2)
    d.rectangle((0,112,W,H),fill=(36,44,66,255))
    return d
def paste(im,sp,x,y): im.alpha_composite(sp,(int(x),int(y)))
def puff(d,x,y,r=4):
    for dx,dy,rr in ((0,0,r),(r,1,r-1),(-r+1,2,r-2)): d.ellipse((x+dx-rr,y+dy-rr,x+dx+rr,y+dy+rr),fill=(255,255,255,255),outline=INK)
def sweat(d,x,y):
    d.polygon([(x,y),(x-3,y+5),(x,y+7),(x+3,y+5)],fill=(120,190,255,255),outline=INK)
def bang(d,x,y,c=(255,214,63,255)):
    d.rectangle((x,y,x+2,y+6),fill=c,outline=INK); d.rectangle((x,y+8,x+2,y+10),fill=c,outline=INK)
def spark(d,x,y,c=(255,240,160,255)):
    for dx,dy in ((0,-3),(0,3),(-3,0),(3,0)): d.line((x,y,x+dx,y+dy),fill=c)
def zipper(d,cx,cy,s=1):
    d.line((cx,cy-12*s,cx,cy+12*s),fill=(90,95,110,255),width=3*s)
    for k in range(-11*s,12*s,3*s): d.line((cx-2*s,cy+k,cx+2*s,cy+k),fill=(200,205,215,255))
    d.rectangle((cx-3*s,cy-2*s,cx+3*s,cy+6*s),fill=(225,190,80,255),outline=INK)
panels=[]
# 1 tired at night
im=Image.new('RGBA',(W,H)); d=dugout(im); paste(im,bear(0),20,46); puff(d,58,40); panels.append(im)
# 2 zipper stuck
im=Image.new('RGBA',(W,H)); d=dugout(im); paste(im,bear(0),10,46); sweat(d,54,50); bang(d,60,38,(255,90,90,255))
d.ellipse((96,44,150,98),fill=(245,236,220,255),outline=INK,width=2); zipper(d,123,71,2)
for a in (-60,-20,200,240): r=a*math.pi/180; d.line((123+12*math.cos(r),71+12*math.sin(r),123+20*math.cos(r),71+20*math.sin(r)),fill=(255,140,40,255),width=2)
d.line((70,70,96,70),fill=INK); panels.append(im)
# 3 asleep till sunrise
im=Image.new('RGBA',(W,H)); d=dugout(im,night=False); d.rectangle((0,0,W,23),fill=(255,170,110,255)); d.ellipse((60,4,84,28),fill=(255,226,120,255))
d.rectangle((0,24,118,30),fill=(74,85,120,255))
lb=bear(0).rotate(90,expand=True); paste(im,lb,28,52)
for i,(x,y,r) in enumerate(((72,52,2),(78,44,3),(86,34,4))): d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,255),outline=INK)
panels.append(im)
# 4 penguins find him
im=Image.new('RGBA',(W,H)); d=dugout(im,night=False); d.rectangle((0,0,W,23),fill=(150,205,245,255)); d.rectangle((0,24,118,30),fill=(74,85,120,255))
paste(im,lb,28,52)
for i,(x,y,f) in enumerate(((2,62,False),(90,60,True),(112,72,True),(66,70,True))):
    paste(im,peng(0,f),x,y); spark(d,x+16,y-4) if i%2 else bang(d,x+15,y-10)
panels.append(im)
# 5 the swing
im=STAD.crop((80,80,240,200)).copy(); d=ImageDraw.Draw(im)
paste(im,PIT.crop((96,0,144,44)),58,6)
paste(im,bear(6),12,64)
pts=[(66,82)]
for t in range(1,16): pts.append((66+t*6,82-t*t*0.38-t*2))
for i in range(len(pts)-1): d.line(pts[i]+pts[i+1],fill=(255,255,255,255),width=2)
x,y=pts[-1]; d.ellipse((x-3,y-3,x+3,y+3),fill=(255,255,255,255),outline=INK)
for (x,y) in ((24,30),(118,40),(136,70)): paste(im,peng(3,x>80),x,y); bang(d,x+15,y-11)
panels.append(im)
# 6 contract
im=Image.new('RGBA',(W,H)); d=dugout(im,night=False); d.rectangle((0,0,W,23),fill=(150,205,245,255)); d.rectangle((0,24,118,30),fill=(74,85,120,255))
paste(im,bear(0),8,46)
paste(im,peng(0,True),104,64); paste(im,peng(0,True),124,70)
d.rectangle((72,62,104,98),fill=(245,236,215,255),outline=INK)
for k in range(6): d.line((76,67+k*4,100-(k%3)*4,67+k*4),fill=(150,150,160,255))
d.ellipse((90,88,99,97),outline=(220,50,60,255),width=2)
d.line((60,78,74,74),fill=(40,40,60,255),width=2)
# thought bubble: zipper + clock
d.ellipse((50,2,104,40),fill=(255,255,255,255),outline=INK,width=2)
for x,y,r in ((54,44,3),(50,50,2)): d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,255),outline=INK)
zipper(d,66,21,1)
d.ellipse((78,10,98,30),fill=(255,236,150,255),outline=INK); d.line((88,20,88,13),fill=INK,width=2); d.line((88,20,94,20),fill=INK,width=2)
for k in range(3): d.ellipse((101+k*0,12+k*6,103,14+k*6),fill=INK)
panels.append(im)
S=4; G=6
for i,p in enumerate(panels): p.resize((W*S,H*S),Image.NEAREST).save(f'/home/claude/scratch/story/p{i+1}.png')
sheet=Image.new('RGBA',(2*W*S+3*G*S//2,3*H*S+4*G*S//2),(8,14,30,255))
for i,p in enumerate(panels):
    c,r=i%2,i//2; sheet.paste(p.resize((W*S,H*S),Image.NEAREST),(G*S//2+c*(W*S+G*S//2),G*S//2+r*(H*S+G*S//2)))
sheet.save('/home/claude/scratch/story/storyboard.png'); print(sheet.size)
