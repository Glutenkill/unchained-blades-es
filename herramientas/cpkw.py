import struct,sys
sys.path.insert(0,'/home/claude/w/ub_tools')
import cpk
def layout(raw,toc):
    base=toc+0x10;t=raw[base+8:]
    rows_off,str_off,data_off,name_off,ncols,rowlen,nrows=struct.unpack('>IIIIHHI',t[0:24])
    p=24;q=0;cols={}
    sz={0:1,1:1,2:2,3:2,4:4,5:4,6:8,7:8,8:4,9:8,10:4,11:8}
    for i in range(ncols):
        fl=raw[base+8+p];p+=1;nm_o=struct.unpack('>I',raw[base+8+p:base+8+p+4])[0];p+=4
        st=fl>>4;ty=fl&15
        if st==3:p+=sz[ty]
        elif st==5:cols[nm_o]=(q,ty);q+=sz[ty]
    # names
    strs=raw[base+8+str_off:]
    def S(o):return strs[o:strs.index(b'\0',o)].decode()
    return base+8+rows_off,rowlen,nrows,{S(k):v for k,v in cols.items()}
def replace(raw,repl):
    """repl: {name: bytes} -> new cpk bytes (uncompressed entries appended)."""
    _,h,files=cpk.parse_raw(raw) if hasattr(cpk,'parse_raw') else (None,None,None)
def patch(path_in,repl):
    raw=open(path_in,'rb').read()
    d,h,files=cpk.parse(path_in)
    toc=h['TocOffset'];ro,rl,nr,cols=layout(raw,toc)
    new=bytearray(raw);fmt={0:'>B',2:'>H',4:'>I',6:'>Q'}
    base=min(h['ContentOffset'],toc)
    n=0;import bisect
    offs=sorted(set(x[1] for x in files)|{h['EtocOffset']} if h.get('EtocOffset') else set(x[1] for x in files))
    for i,(nm,o,sz,ex) in enumerate(files):
        if nm not in repl:continue
        raw_d=repl[nm]
        data=cpk.comp(raw_d,1500) if d[o:o+8]==b'CRILAYLA' else raw_d
        cap=offs[bisect.bisect_right(offs,o)]-o if bisect.bisect_right(offs,o)<len(offs) else 0
        if len(data)<=cap:
            pos=o;new[o:o+len(data)]=data
        else:
            print('append',nm,len(data),cap)
            while len(new)%2048:new+=b'\0'
            pos=len(new);new+=data
        q=ro+i*rl
        for col,val in (('FileSize',len(data)),('ExtractSize',len(raw_d)),('FileOffset',pos-base)):
            off,ty=cols[col];f=fmt[ty];struct.pack_into(f,new,q+off,val)
        n+=1
    while len(new)%2048:new+=b'\0'
    return bytes(new),n
