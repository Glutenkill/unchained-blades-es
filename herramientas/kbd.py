import struct,re
def parse(d):
    """devuelve lista de (off_bytes_texto, L, bytes_texto_sin_nul, tipo, off_campoL)"""
    W=struct.unpack('<%dH'%(len(d)//2),d[:len(d)//2*2]);out=[]
    i=0
    while i<len(W)-3:
        if W[i] in(0x34,4):
            if W[i]==0x34:
                ok=i+3<len(W) and W[i+2]<=3;L=W[i+3] if ok else 0;o=4
            else:
                ok=True;L=W[i+1];o=2
            if ok and 1<=L<400 and i+o+L<=len(W):
                t=d[(i+o)*2:(i+o+L)*2]
                z=t.find(b'\0')
                if z>=1 and z>=len(t)-2 and t[z:]==b'\0'*(len(t)-z):
                    s=t[:z]
                    try:
                        s.decode('utf-8')
                        if all(c>=32 or c==10 for c in s.decode('utf-8').encode()) :
                            out.append(((i+o)*2,L,s,W[i],(i+o-1)*2));i+=o+L;continue
                    except:pass
        i+=1
    return out
