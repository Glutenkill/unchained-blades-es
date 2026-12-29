import sys,glob,os,re,json
sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr,pytesseract
from PIL import Image,ImageOps
from multiprocessing import Pool
D='/home/claude/w/iso/PSP_GAME/USRDIR/data/'
def job(p):
    out=[]
    try:d=open(p,'rb').read()
    except:return out
    for i,m in enumerate(re.finditer(b'MIG.00.1PSP',d)):
        try:im,inf=gimr.render(d,m.start())
        except Exception:continue
        if im.width<16 or im.height<8 or im.width*im.height>600*600:continue
        bg=Image.new('RGBA',im.size,(40,40,60,255));bg.alpha_composite(im)
        g=bg.convert('L');g=g.resize((g.width*3,g.height*3),Image.LANCZOS)
        g=ImageOps.expand(g,20,0)
        try:t=pytesseract.image_to_string(g,config='--psm 6').strip()
        except Exception:continue
        w=re.findall(r'[A-Za-z]{3,}',t)
        if w:out.append((p,i,list(im.size),inf[0],' '.join(t.split())[:80]))
    return out
if __name__=='__main__':
    ps=[]
    for src in ['ex_all','ex_warAll','ex_MI','ex_gameover']:
        ps+=[f for f in glob.glob(src+'/**/*',recursive=True) if os.path.isfile(f) and f.lower().endswith(('.tpk','.gim'))]
    ps+=glob.glob(D+'hata/director/**/*.tpk',recursive=True)+glob.glob(D+'isozaki/director/*.tpk')+glob.glob(D+'hata/*/*.gim')
    ps=[f for f in ps if not re.search(r'/(EFF_|ENE_|B_BACK|BURSTCUT|CITY|TOWN\.|Chara|GLAP|WORLD_BG)',f)]
    print(len(ps),flush=True)
    with Pool(2) as pl:r=pl.map(job,ps,chunksize=4)
    res=[x for y in r for x in y]
    json.dump(res,open('ocr.json','w'),ensure_ascii=False)
    print(len(res))
