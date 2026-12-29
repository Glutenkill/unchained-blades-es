import sys,re;sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr,numpy as np
from PIL import Image,ImageDraw
def labsheet(p,save,maxw=1300,only=None,textonly=True):
    d=open(p,'rb').read();items=[]
    for i,m in enumerate(re.finditer(b'MIG.00.1PSP',d)):
        if only is not None and i not in only:continue
        try:im,inf=gimr.render(d,m.start())
        except Exception:continue
        a=np.asarray(im)[...,3]
        if textonly:
            if (a>60).sum()<15 or (a>60).mean()>0.5 or im.width<16:continue
        items.append((i,im))
    x=y=rh=0;pos=[]
    for i,im in items:
        w,h=im.size;w=max(w,22)
        if x+w>maxw:x=0;y+=rh+14;rh=0
        pos.append((x,y));x+=w+6;rh=max(rh,im.height+10)
    S=Image.new('RGBA',(maxw,y+rh+14),(70,90,130,255));dr=ImageDraw.Draw(S)
    for (i,im),(x,y) in zip(items,pos):
        S.alpha_composite(im,(x,y+10));dr.text((x,y),str(i),fill=(255,255,0,255))
    S.convert('RGB').save(save);return len(items)
if __name__=='__main__':print(labsheet(sys.argv[1],sys.argv[2]))
