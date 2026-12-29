import sys,re;sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr,pytesseract,numpy as np
from PIL import Image,ImageOps
def ocr_tpk(p,minw=16):
    d=open(p,'rb').read();out=[]
    for i,m in enumerate(re.finditer(b'MIG.00.1PSP',d)):
        try:im,inf=gimr.render(d,m.start())
        except Exception:continue
        a=np.asarray(im)
        if im.width<minw or (a[...,3]>60).sum()<20:continue
        # text candidates: small number of opaque px
        if (a[...,3]>60).mean()>0.6:continue
        bg=Image.new('RGBA',im.size,(255,255,255,255) if a[...,:3][a[...,3]>60].mean()<110 else (0,0,0,255));bg.alpha_composite(im)
        g=bg.convert('L');g=g.resize((g.width*4,g.height*4),Image.LANCZOS)
        if np.asarray(g).mean()<128:g=ImageOps.invert(g)
        g=ImageOps.expand(g,30,255)
        t=' '.join(pytesseract.image_to_string(g,config='--psm 7').split())
        out.append((i,im.size,inf[0],t))
    return out
if __name__=='__main__':
    for r in ocr_tpk(sys.argv[1]):print(*r)
