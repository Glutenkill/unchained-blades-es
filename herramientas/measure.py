import struct,sys,numpy as np
from PIL import Image
d=open('/home/claude/w/iso/PSP_GAME/USRDIR/data/font/logMI.ytfnt','rb').read()
R={}
for i in range(341+9463):
    r=d[i*12:i*12+12];c=struct.unpack('<H',r[:2])[0]
    if c in R and i<341:continue
    R[c]=r
def M(ch):
    r=R[ord(ch)];bx=r[8]-256 if r[8]>127 else r[8]
    return r[2],bx,struct.unpack('<H',r[10:12])[0]/64
def runs(img,box,color=(85,30,40),tol=70):
    a=np.array(Image.open(img).convert('RGB').crop(box)).astype(int)
    dist=np.abs(a-np.array(color)).sum(axis=2)
    m=dist<tol
    cols=m.any(axis=0);rs=[];s=None
    for x in range(len(cols)):
        if cols[x] and s is None:s=x
        if not cols[x] and s is not None:rs.append((s+box[0],x-1+box[0]));s=None
    return rs,m
def analyze(img,box,text):
    rs,m=runs(img,box)
    starts=[r[0]/3 for r in rs]
    print(img,len(rs),'runs');print([round(s,1) for s in starts])
    # predicted ink start per non-space char
    x=0;pred=[]
    for ch in text:
        if ch==' ':x+=M(' ')[2];continue
        w,bx,adv=M(ch);pred.append((ch,x+bx));x+=adv
    print(''.join(c for c,_ in pred))
    return starts,pred
