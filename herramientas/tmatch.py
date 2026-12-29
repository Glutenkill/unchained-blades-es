import sys,glob,os,re
sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr,numpy as np,cv2
from texdb import load,W
from multiprocessing import Pool
D=W+'iso/PSP_GAME/USRDIR/data/'
def mosaic(path):
    tp=load(path);img=np.zeros((256,512),np.uint8)
    for k in range(8):
        t=tp.info(k);img[(k//4)*128:(k//4+1)*128,(k%4)*128:(k%4+1)*128]=cv2.cvtColor(t['pal'][tp.idx(k)][...,:3],cv2.COLOR_RGB2GRAY)
    return img
TPL=None
def wmask(rgba):
    return ((rgba[...,:3].min(2)>200)&(rgba[...,3]>200)).astype(np.float32)
def job(p):
    global TPL
    if TPL is None:
        g=cv2.imread('/home/claude/w/shots2/NPUH10123_00009.jpg')[...,::-1]
        g=cv2.resize(g,(480,272),interpolation=cv2.INTER_AREA)
        TPL=cv2.cvtColor(g,cv2.COLOR_RGB2GRAY)[146:164,395:410]
    try:d=open(p,'rb').read()
    except:return
    for i,m in enumerate(re.finditer(b'MIG.00.1PSP',d)):
        try:im,inf=gimr.render(d,m.start())
        except Exception:continue
        if im.width<TPL.shape[1] or im.height<TPL.shape[0] or im.width*im.height>1024*1024:continue
        a_=np.array(im.convert('RGBA')).astype(np.float32);w=(a_[...,:3]*(a_[...,3:]/255)+128*(1-a_[...,3:]/255)).mean(2).astype(np.uint8)
        r=cv2.matchTemplate(w,TPL,cv2.TM_CCOEFF_NORMED);v=r.max()
        if v>0.7:open('/tmp/tm.txt','a').write('%s #%d %s %.2f\n'%(p.replace(W,''),i,im.size,v))
if __name__=='__main__':
    ps=[f for f in glob.glob(D+'**/*',recursive=True)+glob.glob(W+'tx/ex_*/**/*',recursive=True) if os.path.isfile(f) and f.lower().endswith(('.tpk','.gim'))]
    open('/tmp/tm.txt','w').write('')
    with Pool(4) as pl:pl.map(job,ps,chunksize=4)
    open('/tmp/tmdone.txt','w').write('ok')
