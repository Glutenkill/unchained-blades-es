import struct,re,numpy as np
from PIL import Image
def unswz(buf,wbytes,h):
    wb2=(wbytes+15)//16*16;h2=(h+7)//8*8
    a=np.frombuffer(buf,np.uint8)[:wb2*h2]
    if a.size<wb2*h2:a=np.concatenate([a,np.zeros(wb2*h2-a.size,np.uint8)])
    a=a.reshape(h2//8,wb2//16,8,16)
    return a.transpose(0,2,1,3).reshape(h2,wb2)[:h,:wbytes]
def px(buf,fmt,w,h,order):
    bpp={0:2,1:2,2:2,3:4}[fmt]
    wb=w*bpp
    wb2=(wb+15)//16*16
    a=unswz(buf,wb,h) if order else np.frombuffer(buf,np.uint8)[:wb2*h].reshape(h,wb2)[:,:wb]
    a=np.ascontiguousarray(a)
    if bpp==4:return a.reshape(h,w,4)
    v=a.view('<u2').reshape(h,w).astype(np.uint32)
    o=np.zeros((h,w,4),np.uint8)
    if fmt==0:o[...,0]=(v&31)*255//31;o[...,1]=((v>>5)&63)*255//63;o[...,2]=((v>>11)&31)*255//31;o[...,3]=255
    elif fmt==1:o[...,0]=(v&31)*255//31;o[...,1]=((v>>5)&31)*255//31;o[...,2]=((v>>10)&31)*255//31;o[...,3]=(v>>15)*255
    else:
        for k in range(4):o[...,k]=((v>>(4*k))&15)*17
    return o
def blocks(d,o):
    res={}
    def walk(p,end):
        while p<end:
            t,sz=struct.unpack_from('<HxxI',d,p)
            if t in(2,3):walk(p+16,p+sz)
            elif t in(4,5):res.setdefault(t,[]).append((p,sz))
            if sz==0:break
            p+=sz
    walk(o+16,len(d));return res
def render(d,o):
    b=blocks(d,o)
    ip,isz=b[4][0]
    fmt,order,w,h=struct.unpack_from('<HHHH',d,ip+20)
    pix=ip+0x50
    if fmt<=3:return Image.fromarray(px(d[pix:],fmt,w,h,order),'RGBA'),(fmt,order,w,h)
    pp,psz=b[5][0];pf,_,pw,_=struct.unpack_from('<HHHH',d,pp+20)
    pal=px(d[pp+0x50:],pf,pw,1,0).reshape(-1,4)
    if fmt==5:
        s_=(w+15)//16*16
        a=unswz(d[pix:],w,h) if order else np.frombuffer(d[pix:pix+s_*h],np.uint8).reshape(h,s_)[:,:w]
        return Image.fromarray(pal[a],'RGBA'),(fmt,order,w,h)
    if fmt==4:
        wb=w//2
        s_=(wb+15)//16*16
        a=unswz(d[pix:],wb,h) if order else np.frombuffer(d[pix:pix+s_*h],np.uint8).reshape(h,s_)[:,:wb]
        n=np.zeros((h,w),np.uint8);n[:,0::2]=a&15;n[:,1::2]=a>>4
        return Image.fromarray(pal[n],'RGBA'),(fmt,order,w,h)
    raise Exception('fmt%d'%fmt)
def all_in(path):
    d=open(path,'rb').read();out=[]
    for m in re.finditer(b'MIG.00.1PSP',d):
        try:out.append(render(d,m.start()))
        except Exception as e:out.append((None,str(e)))
    return out
def sheet(path,save,maxw=1200):
    ims=[(i,m) for i,m in all_in(path) if i is not None]
    if not ims:return 0
    x=y=rh=0;pos=[]
    for im,m in ims:
        w,h=im.size
        if x+w>maxw:x=0;y+=rh+4;rh=0
        pos.append((x,y));x+=w+4;rh=max(rh,h)
    s=Image.new('RGBA',(maxw,y+rh),(70,90,130,255))
    for (im,m),p in zip(ims,pos):s.alpha_composite(im,p)
    s.convert('RGB').save(save);return len(ims)
