import sys,glob,os,json,shutil,subprocess
sys.path.insert(0,os.path.dirname(__file__));import kbd,isopatch,fontm
W='/home/claude/w'
order=json.load(open(W+'/work/order.json'))
tr={}
for f in sorted(glob.glob(W+'/work/t*.tsv')):
    bf=W+'/work/b'+os.path.basename(f)[1:]
    src={l.split('\t')[0]:l.rstrip('\n').split('\t',1)[1] for l in open(bf)}
    for l in open(f):
        l=l.rstrip('\n')
        if not l:continue
        k,t=l.split('\t',1)
        tr[src[k].replace('\\n','\n')]=t.replace('\\n','\n')
print('traducidas',len(tr))
base=W+'/ub/Unchained Blades (Undub v1.0a)/Unchained Blades (Undub v1.0a).iso'
out=W+'/out/Unchained_Blades_ES.iso'
os.makedirs(W+'/out',exist_ok=True);shutil.copyfile(base,out)
def rebuild(d):
    r=kbd.parse(d)
    if not any(s.decode() in tr for _,_,s,_,_ in r):return None
    o=bytearray();p=0
    for off,L,s,typ,offL in r:
        o+=d[p:offL];t=fontm.enc(tr.get(s.decode(),s.decode())).encode()+b'\0'
        if len(t)%2:t+=b'\0'
        o+=(len(t)//2).to_bytes(2,'little')+t;p=off+L*2
    o+=d[p:]
    return bytes(o)
iso=isopatch.Iso(out);n=0;grow=0
for path in sorted(iso.recs):
    if not path.endswith('.kbd') or '/data/script/' not in path:continue
    d=iso.read(path);r=kbd.parse(d)
    if not any(s.decode() in tr for _,_,s,_,_ in r):continue
    o=bytearray();p=0
    for off,L,s,typ,offL in r:
        o+=d[p:offL];t=fontm.enc(tr.get(s.decode(),s.decode())).encode()+b'\0'
        if len(t)%2:t+=b'\0'
        o+=(len(t)//2).to_bytes(2,'little')+t;p=off+L*2
    o+=d[p:]
    iso.replace(path,bytes(o));n+=1;grow+=len(o)-len(d)
import cpk,struct
cp='/PSP_GAME/USRDIR/data/hata/script/scrAll.cpk'
raw=iso.read(cp);tmp=W+'/work/_scr.cpk';open(tmp,'wb').write(raw)
_,h,files=cpk.parse(tmp);toc=h['TocOffset']
b=toc+0x10;ro=struct.unpack('>I',raw[b+8:b+12])[0];rows=b+8+ro
new=bytearray(raw);nc=0;offs=sorted(set(x[1] for x in files)|{h['TocOffset']});import bisect;nap=0
for i,(nm,o,sz,ex) in enumerate(files):
    if not nm.endswith('.kbd'):continue
    dd=raw[o:o+sz];dd=cpk.decomp(dd) if sz!=ex else dd
    nd=rebuild(dd)
    if nd is None:continue
    nx=offs[bisect.bisect_right(offs,o)]
    if len(nd)<=nx-o:
        pos=o;new[o:o+len(nd)]=nd
    else:
        nap+=1
        while len(new)%2048:new+=b'\0'
        pos=len(new);new+=nd
    q=rows+i*24
    new[q+4:q+8]=struct.pack('>I',len(nd));new[q+8:q+12]=struct.pack('>I',len(nd));new[q+12:q+20]=struct.pack('>Q',pos-2048)
    nc+=1
print('cpk archivos',nc,'apendidos',nap)
iso.replace(cp,bytes(new))
import ebpatch
pool=json.load(open(W+'/eb/pool.json'));ebt={}
for f in sorted(glob.glob(W+'/eb/n*.txt')):
    for l in open(f):
        l=l.rstrip('\n')
        if l:
            i,t=l.split('|',1);ebt[int(i)]=fontm.enc(t.replace('\\n','\n')).encode('latin1')
eb,st=ebpatch.patch(W+'/eb/EBOOT.BIN.dec',ebt,pool);print('eboot',len(ebt),st)
iso.replace('/PSP_GAME/SYSDIR/EBOOT.BIN',eb)
for _n in ('hd_title.tpk','hd_title_menu.tpk'):
    iso.replace('/PSP_GAME/USRDIR/data/isozaki/director/'+_n,open('/home/claude/w/tex/'+_n,'rb').read())
import texdb,cpkw
_ap='/PSP_GAME/USRDIR/data/togawa/all.cpk';_t=W+'/work/_all.cpk';open(_t,'wb').write(iso.read(_ap))
_new,_n=cpkw.patch(_t,texdb.allcpk());iso.replace(_ap,_new);print('all.cpk tex',_n)
_sp='/PSP_GAME/USRDIR/data/hata/script/scrAll.cpk';open(_t,'wb').write(iso.read(_sp))
_new,_n=cpkw.patch(_t,texdb.scr());iso.replace(_sp,_new);print('scr tex',_n)
_gp='/PSP_GAME/USRDIR/data/togawa/gameover.cpk';open(_t,'wb').write(iso.read(_gp))
_new,_n=cpkw.patch(_t,texdb.gameover());iso.replace(_gp,_new);print('gameover',_n)
for _k,_v in texdb.loose().items():iso.replace('/PSP_GAME/USRDIR/data/'+_k,_v)
iso.replace('/PSP_GAME/USRDIR/data/font/logMI.ytfnt',fontm.patched_font())
iso.close();print('archivos',n,'delta bytes',grow)
import sys;sys.exit(0)
import xdelta3
a=open(base,'rb').read();b=open(out,'rb').read()
open(W+'/out/Unchained_Blades_ES.xdelta','wb').write(xdelta3.encode(a,b))
print(os.path.getsize(W+'/out/Unchained_Blades_ES.xdelta'))
