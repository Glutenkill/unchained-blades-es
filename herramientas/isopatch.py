import struct,sys
S=2048
def be32(v):return struct.pack('<I',v)+struct.pack('>I',v)
class Iso:
    def __init__(s,path):
        s.f=open(path,'r+b');s.f.seek(0,2);s.size=s.f.tell()
        s.f.seek(16*S);pvd=s.f.read(S);assert pvd[1:6]==b'CD001'
        s.root=pvd[156:190]
        s.recs={}  # path -> (dir_extent_lba, offset_in_dir_extent_data, lba, size)
        s._walk(struct.unpack('<I',s.root[2:6])[0],struct.unpack('<I',s.root[10:14])[0],'')
    def _walk(s,lba,size,pre):
        s.f.seek(lba*S);d=s.f.read(size);p=0
        while p<size:
            n=d[p]
            if n==0:
                p=(p//S+1)*S;continue
            nm=d[p+33:p+33+d[p+32]];fl=d[p+25]
            l=struct.unpack('<I',d[p+2:p+6])[0];sz=struct.unpack('<I',d[p+10:p+14])[0]
            if nm not in(b'\0',b'\1'):
                name=nm.decode().split(';')[0];path=pre+'/'+name
                s.recs[path]=(lba,p,l,sz)
                if fl&2:s._walk(l,sz,path)
            p+=n
    def read(s,path):
        _,_,l,sz=s.recs[path];s.f.seek(l*S);return s.f.read(sz)
    def replace(s,path,data):
        dl,off,l,sz=s.recs[path]
        secs=(sz+S-1)//S
        if len(data)<=secs*S:
            nl=l
        else:
            nl=(s.size+S-1)//S;s.size=(nl+(len(data)+S-1)//S)*S
        s.f.seek(nl*S);s.f.write(data+b'\0'*((-len(data))%S))
        s.f.seek(dl*S+off+2);s.f.write(be32(nl));s.f.write(be32(len(data)))
        s.recs[path]=(dl,off,nl,len(data))
    def close(s):
        tot=(s.size+S-1)//S;s.f.seek(0,2)
        if s.f.tell()<tot*S:s.f.write(b'\0'*(tot*S-s.f.tell()))
        s.f.seek(16*S+80);s.f.write(be32(tot));s.f.close()
