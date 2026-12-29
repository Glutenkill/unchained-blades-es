import sys,glob,os,re
sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr,pytesseract
from PIL import Image,ImageOps
from multiprocessing import Pool
W='/home/claude/w/';D=W+'iso/PSP_GAME/USRDIR/data/'
PAT=re.compile(r'peat|auto-|uto-b|battle',re.I)
def job(p):
    try:d=open(p,'rb').read()
    except:return
    for i,m in enumerate(re.finditer(b'MIG.00.1PSP',d)):
        try:im,inf=gimr.render(d,m.start())
        except Exception:continue
        if im.width<24 or im.height<8 or im.width*im.height>256*256 or 'EVE_BG' in p:continue
        for bgc in ((30,30,50,255),(235,235,235,255)):
            bg=Image.new('RGBA',im.size,bgc);bg.alpha_composite(im)
            g=bg.convert('L');g=g.resize((g.width*3,g.height*3),Image.LANCZOS);g=ImageOps.expand(g,20,int(g.getpixel((0,0))))
            try:t=pytesseract.image_to_string(g,config='--psm 6')
            except Exception:continue
            if PAT.search(t):
                open('/tmp/hits.txt','a').write('%s #%d %s %s\n'%(p.replace(W,''),i,im.size,' '.join(t.split())[:60]));break
if __name__=='__main__':
    ps=[f for f in glob.glob(D+'**/*',recursive=True)+glob.glob(W+'tx/ex_*/**/*',recursive=True) if os.path.isfile(f) and f.lower().endswith(('.tpk','.gim'))]
    ps=[f for f in ps if not re.search(r'(EFF_|ENE_|Chara|mon\d|WORLD_BG)',f)]
    open('/tmp/hits.txt','w').write('');open('/tmp/n.txt','w').write(str(len(ps)))
    with Pool(4) as pl:pl.map(job,ps,chunksize=2)
    open('/tmp/done.txt','w').write('ok')
