import struct,json,sys
sys.path.insert(0,'/home/claude/w/ub_tools')
BASE=0xa0
def patch(src,trans,pool,allow_new=True):
    """trans: {pool_index: bytes}. returns (bytes, stats)"""
    d=bytearray(open(src,'rb').read())
    phoff,=struct.unpack_from('<I',d,28);phn,=struct.unpack_from('<H',d,44)
    phs=[list(struct.unpack_from('<8I',d,phoff+i*32)) for i in range(phn)]
    rel=[p for p in phs if p[0]==0x700000a0][0];ro,rs=rel[1],rel[4]
    ents=[]  # (entry file pos, a, b)
    for i in range(0,rs-7,8):
        a,b=struct.unpack_from('<II',d,ro+i);ents.append((ro+i,a,b))
    seg1=phs[1];s1off=seg1[1]
    ptr={}  # va -> list of entry positions
    for pos,a,b in ents:
        if b&0xff==2 and ((b>>8)&0xff) in (0,1) and ((b>>16)&0xff)==0:
            fo=(s1off if ((b>>8)&0xff)==1 else phs[0][1])+a
            v=struct.unpack_from('<I',d,fo)[0];ptr.setdefault(v,[]).append((pos,fo))
    # HI16/LO16 pairs (code in seg0)
    s0=phs[0][1]
    hilo={};curhi={}
    def imm(p):return struct.unpack_from('<I',d,p)[0]&0xffff
    for pos,a,b in ents:
        t=b&0xff;ob=(b>>8)&0xff;ab=(b>>16)&0xff
        if ob!=0 or ab!=0:continue
        if t==5:curhi[ab]=(pos,a)
        elif t==6 and ab in curhi:
            hp,ha=curhi[ab]
            lo=imm(s0+a);lo=lo-0x10000 if lo&0x8000 else lo
            tgt=(imm(s0+ha)<<16)+lo
            hilo.setdefault(tgt,[]).append((hp,ha,pos,a))
    hiuse={}
    for tgt,L in hilo.items():
        for hp,ha,lp,la in L:hiuse.setdefault(ha,set()).add(tgt)
    offs=sorted(o for o,_ in pool)
    nxt={o:(offs[i+1] if i+1<len(offs) else o+64) for i,o in enumerate(offs)}
    allptr=sorted(set(ptr)|set(hilo))
    import bisect
    SK=[];new=bytearray();inplace=moved=skipped=0
    for i,tb in trans.items():
        o,s=pool[i];va=o-BASE;L=len(s)+1
        slot=nxt[o]-o
        tb=tb+b'\0'
        refs=ptr.get(va);hl=[x for x in hilo.get(va,[]) if len(hiuse[x[1]])==1]
        if hilo.get(va) and len(hl)!=len(hilo[va]):skipped+=1;SK.append(i);continue
        if not refs and not hl:
            if len(tb)<=slot and not hilo.get(va):
                d[o:o+slot]=tb+b'\0'*(slot-len(tb));inplace+=1;continue
            skipped+=1;SK.append(i);continue
        # interior pointers?
        k=bisect.bisect_right(allptr,va)
        if k<len(allptr) and allptr[k]<va+L:skipped+=1;SK.append(i);continue
        if len(tb)<=slot or not allow_new:
            if len(tb)>slot:skipped+=1;SK.append(i);continue
            d[o:o+slot]=tb+b'\0'*(slot-len(tb));inplace+=1
        else:
            while len(new)%4:new+=b'\0'
            no=len(new);new+=tb
            for hp,ha,lp,la in hl:
                hi=((no+0x8000)>>16)&0xffff;lo=no&0xffff
                w=struct.unpack_from('<I',d,s0+ha)[0];struct.pack_into('<I',d,s0+ha,(w&0xffff0000)|hi)
                w=struct.unpack_from('<I',d,s0+la)[0];struct.pack_into('<I',d,s0+la,(w&0xffff0000)|lo)
                for q in (hp,lp):
                    b=struct.unpack_from('<I',d,q+4)[0];struct.pack_into('<I',d,q+4,(b&0xff00ffff)|(2<<16))
            for pos,a in (refs or []):
                struct.pack_into('<I',d,a,no)
                b=struct.unpack_from('<I',d,pos+4)[0]
                struct.pack_into('<I',d,pos+4,(b&0xff00ffff)|(2<<16))
            moved+=1
    if new:
        while len(d)%16:d+=b'\0'
        so=len(d);d+=new
        vend=seg1[2]+seg1[5];vaddr=(vend+0xf)&~0xf
        phs.insert(2,[1,so,vaddr,0,len(new),len(new),4,16])
        while len(d)%16:d+=b'\0'
        npo=len(d)
        for p in phs:d+=struct.pack('<8I',*p)
        struct.pack_into('<I',d,28,npo);struct.pack_into('<H',d,44,len(phs))
    return bytes(d),dict(inplace=inplace,moved=moved,skipped=skipped,sk=SK,newseg=len(new))
