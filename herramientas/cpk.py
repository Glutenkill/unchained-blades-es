import struct,sys,os
def utf(buf,base=0):
    assert buf[base:base+4]==b'@UTF'
    size=struct.unpack('>I',buf[base+4:base+8])[0]
    t=buf[base+8:base+8+size]
    rows_off,str_off,data_off,name_off,ncols,rowlen,nrows=struct.unpack('>IIIIHHI',t[0:24])
    strs=t[str_off:data_off if False else len(t)]
    def S(o):
        e=strs.index(b'\0',o); return strs[o:e].decode('utf-8','replace')
    p=24;cols=[]
    sizes={0:1,1:1,2:2,3:2,4:4,5:4,6:8,7:8,8:4,9:8,10:8,11:8}
    for i in range(ncols):
        fl=t[p];p+=1
        nm=S(struct.unpack('>I',t[p:p+4])[0]);p+=4
        st=fl>>4;ty=fl&15
        const=None
        if st==3 or st==1 and False: pass
        if st&1 and st!=1: pass
        if st==3 or st==1:
            pass
        if st in(3,):  # constant
            const,p=rd(t,ty,p,S,data_off)
        cols.append((nm,st,ty,const))
    rows=[]
    for r in range(nrows):
        q=rows_off+r*rowlen;row={}
        for nm,st,ty,const in cols:
            if st==3: row[nm]=const
            elif st==5: v,q=rd(t,ty,q,S,data_off);row[nm]=v
            else: row[nm]=None
        rows.append(row)
    return rows
def rd(t,ty,p,S,data_off):
    f={0:'>B',1:'>b',2:'>H',3:'>h',4:'>I',5:'>i',6:'>Q',7:'>q',8:'>f',9:'>d'}
    if ty in f:
        n=struct.calcsize(f[ty]);return struct.unpack(f[ty],t[p:p+n])[0],p+n
    if ty==10: return S(struct.unpack('>I',t[p:p+4])[0]),p+4
    if ty==11:
        o,s=struct.unpack('>II',t[p:p+8]);return (data_off+o,s),p+8
def decomp(d):
    assert d[:8]==b'CRILAYLA'
    usz,hdr=struct.unpack('<II',d[8:16])
    out=bytearray(usz+0x100)
    out[0:0x100]=d[16+hdr:16+hdr+0x100]
    src=16+hdr-1;dst=usz+0x100-1
    bits=0;bc=0
    def get(n):
        nonlocal src,bits,bc
        v=0
        for _ in range(n):
            if bc==0:
                bits=d[src] if src>=0 else 0;src-=1;bc=8
            bc-=1;v=(v<<1)|((bits>>bc)&1)
        return v
    lens=[2,3,5,8]
    while dst>=0x100:
        if get(1):
            off=get(13)+3;ln=3
            for l in lens:
                x=get(l);ln+=x
                if x!=(1<<l)-1:break
            else:
                while True:
                    x=get(8);ln+=x
                    if x!=255:break
            for _ in range(ln):
                out[dst]=out[dst+off] if dst+off<len(out) else 0;dst-=1
        else:
            out[dst]=get(8);dst-=1
    return bytes(out)
def parse(path):
    d=open(path,'rb').read()
    hdr=utf(d,0x10)[0]
    toc=hdr.get('TocOffset');ct=hdr.get('ContentOffset')
    assert d[toc:toc+4]==b'TOC '
    rows=utf(d,toc+0x10)
    files=[]
    for r in rows:
        files.append(((r.get('DirName') or '')+'/'+r['FileName'] if r.get('DirName') else r['FileName'],min(ct,toc)+r["FileOffset"],r['FileSize'],r['ExtractSize']))
    return d,hdr,files
if __name__=='__main__':
    p,out=sys.argv[1],sys.argv[2]
    d,hdr,files=parse(p)
    print(len(files),'files', {k:hdr[k] for k in ('TocOffset','ContentOffset','Align','Files') if k in hdr})
    for n,o,s,x in files:
        b=d[o:o+s]
        if b[:8]==b"CRILAYLA": b=decomp(b)
        fp=os.path.join(out,n);os.makedirs(os.path.dirname(fp),exist_ok=True);open(fp,'wb').write(b)

def comp(data,chain=48):
    """CRILAYLA compressor (greedy, reverse LZ). data: full uncompressed bytes (>0x100)."""
    n=len(data);body=data[0x100:];r=body[::-1];m=len(r)
    bits=[]
    def put(v,k):
        for i in range(k-1,-1,-1):bits.append((v>>i)&1)
    head={};prev=[-1]*m
    def ins(i):
        if i+2<m:
            h=r[i]|(r[i+1]<<8)|(r[i+2]<<16);prev[i]=head.get(h,-1);head[h]=i
    i=0
    while i<m:
        bl=0;bo=0
        if i+2<m:
            h=r[i]|(r[i+1]<<8)|(r[i+2]<<16);c=head.get(h,-1);k=0
            while c>=0 and k<chain:
                off=i-c
                if off>8194:break
                if off>=3:
                    l=3
                    mx=m-i
                    while l<mx and r[c+l]==r[i+l]:l+=1
                    if l>bl:bl=l;bo=off
                    if l>=mx:break
                c=prev[c];k+=1
        if bl>=3:
            bits.append(1);put(bo-3,13);ln=bl-3
            for L in (2,3,5,8):
                mxv=(1<<L)-1
                if ln<mxv:put(ln,L);ln=-1;break
                put(mxv,L);ln-=mxv
            if ln>=0:
                while ln>=255:put(255,8);ln-=255
                put(ln,8)
            for j in range(bl):ins(i+j)
            i+=bl
        else:
            bits.append(0);put(r[i],8);ins(i);i+=1
    while len(bits)%8:bits.append(0)
    by=bytearray()
    for k in range(0,len(bits),8):
        v=0
        for b in bits[k:k+8]:v=(v<<1)|b
        by.append(v)
    stream=bytes(by[::-1])
    return b'CRILAYLA'+struct.pack('<II',n-0x100,len(stream))+stream+data[:0x100]
