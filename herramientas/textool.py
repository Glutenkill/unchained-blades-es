import re,struct,numpy as np,sys
sys.path.insert(0,'/home/claude/w/ub_tools')
import gimr
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FONTS={'sans':'/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','sansb':'/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
 'dj':'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','djb':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','djbi':'/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf',
 'nar':'/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf','narb':'/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf','djc':'/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf','djcb':'/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',
 'inter':'/usr/share/fonts/opentype/inter/Inter-Medium.otf','interb':'/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'}
def getf(k,sz):
    try:return ImageFont.truetype(FONTS[k],sz)
    except Exception:return ImageFont.truetype(FONTS['dj'],sz)
class Tpk:
    def __init__(s,data):
        s.d=bytearray(data);s.ms=[m.start() for m in re.finditer(b'MIG.00.1PSP',data)]
    def info(s,i):
        o=s.ms[i];b=gimr.blocks(s.d,o);ip=b[4][0][0]
        fmt,order,w,h=struct.unpack_from('<HHHH',s.d,ip+20)
        pal=None
        if 5 in b:
            pp=b[5][0][0];pf,_,pw,_=struct.unpack_from('<HHHH',s.d,pp+20)
            pal=gimr.px(bytes(s.d[pp+0x50:pp+0x50+1024]),pf,pw,1,0).reshape(-1,4).copy()
        return dict(o=o,ip=ip,fmt=fmt,order=order,w=w,h=h,pal=pal,pp=(b[5][0][0] if 5 in b else None))
    def idx(s,i):
        t=s.info(i);w,h=t['w'],t['h'];p=t['ip']+0x50
        if t['fmt']==5:
            if t['order']:return gimr.unswz(bytes(s.d[p:]),w,h).copy()
            st=(w+15)//16*16;return np.frombuffer(bytes(s.d[p:p+st*h]),np.uint8).reshape(h,st)[:,:w].copy()
        if t['fmt']==4:
            wb=w//2
            if t['order']:a=gimr.unswz(bytes(s.d[p:]),wb,h)
            else:
                st=(wb+15)//16*16;a=np.frombuffer(bytes(s.d[p:p+st*h]),np.uint8).reshape(h,st)[:,:wb]
            n=np.zeros((h,w),np.uint8);n[:,0::2]=a&15;n[:,1::2]=a>>4;return n
        raise Exception('fmt')
    def put(s,i,arr):
        t=s.info(i);w,h=t['w'],t['h'];p=t['ip']+0x50
        if t['fmt']==4:
            b=(arr[:,0::2]&15)|((arr[:,1::2]&15)<<4);arr=b;ww=w//2
        else:ww=w
        if t['order']:
            w2=(ww+15)//16*16;h2=(h+7)//8*8;pb=np.zeros((h2,w2),np.uint8);pb[:h,:ww]=arr
            a=pb.reshape(h2//8,8,w2//16,16).transpose(0,2,1,3).reshape(-1)
            s.d[p:p+len(a)]=a.tobytes()
        else:
            st=(ww+15)//16*16
            buf=np.zeros((h,st),np.uint8);buf[:,:ww]=arr
            s.d[p:p+st*h]=buf.tobytes()
    def rgba(s,i):
        im,_=gimr.render(bytes(s.d),s.ms[i]);return im
def fitrender(text,w,h,font='sans',align='auto',orig_bbox=None,maxsz=None,pad=1):
    """returns L mask (h,w) float 0..1 for text, fitted."""
    best=None
    for sz in range(maxsz or h,5,-1):
        f=getf(font,sz);bb=f.getbbox(text)
        tw,th=bb[2]-bb[0],bb[3]-bb[1]
        if tw<=w-2*pad and th<=h-1:best=(sz,f,bb);break
    if best is None:best=(6,getf(font,6),getf(font,6).getbbox(text))
    sz,f,bb=best
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    if align=='center' or (align=='auto' and orig_bbox and abs((orig_bbox[0]+orig_bbox[2])/2-w/2)<=3):x=(w-tw)/2-bb[0]
    else:x=(orig_bbox[0] if orig_bbox else pad)-bb[0]
    if orig_bbox:cy=(orig_bbox[1]+orig_bbox[3])/2
    else:cy=h/2
    y=cy-th/2-bb[1]
    m=Image.new('L',(w*4,h*4),0);dr=ImageDraw.Draw(m)
    f4=getf(font,sz*4);bb4=f4.getbbox(text)
    dr.text((x*4+ (bb4[0]-bb[0]*4)*0 ,y*4),text,font=f4,fill=255)
    m=m.resize((w,h),Image.LANCZOS)
    return np.asarray(m,np.float32)/255,sz
def bbox_of(im):
    a=np.asarray(im)[...,3]>40
    ys,xs=np.where(a)
    if len(xs)==0:return None
    return (xs.min(),ys.min(),xs.max()+1,ys.max()+1)
def bands(A,thr=60,gap=3):
    rows=(A>thr).any(1);b=[];st=None;last=None
    for y,v in enumerate(rows):
        if v:
            if st is None:st=y
            elif y-last>gap:b.append((st,last+1));st=y
            last=y
    if st is not None:b.append((st,last+1))
    return b
def _mask_line(text,w,y0,y1,x0,font,align,maxsz,H,pad=1,vspan=None):
    Ho=y1-y0;avail=w-x0-pad if align!='center' else w-2*pad
    best=None
    for sz in range(maxsz or Ho+3,5,-1):
        f=getf(font,sz);bb=f.getbbox(text);tw=bb[2]-bb[0];th=bb[3]-bb[1]
        if tw<=avail and th<=Ho+2:best=(sz,f,bb);break
    if best is None:f=getf(font,6);best=(6,f,f.getbbox(text))
    sz,f,bb=best;tw=bb[2]-bb[0];th=bb[3]-bb[1]
    x=((w-tw)/2 if align=='center' else x0)-bb[0]
    cy=(y0+y1)/2;y=cy-th/2-bb[1]
    m=Image.new('L',(w*4,H*4),0);dr=ImageDraw.Draw(m);f4=getf(font,sz*4)
    dr.text((x*4,y*4),text,font=f4,fill=255)
    return np.asarray(m.resize((w,H),Image.LANCZOS),np.float32)/255,sz
def redraw(tp,i,text,font='sans',align='auto',maxsz=None,keep_shadow=True,pad=1,colr=None):
    t=tp.info(i);pal=t['pal'];ix=tp.idx(i);w,h=t['w'],t['h']
    pa=pal.astype(np.float32);orig=pa[ix];A=orig[...,3]
    op=A>200
    cols=orig[op][:,:3] if op.any() else np.array([[255,255,255]],np.float32)
    lum=cols.sum(1);fill=cols[lum>=np.percentile(lum,70)].mean(0) if len(cols)>3 else cols.mean(0)
    used=np.unique(ix);ucol=pa[used];fsum=fill.sum()
    dark=ucol[(ucol[:,3]>100)&(ucol[:,:3].sum(1)<fsum-200)]
    shadow=dark[:,:3].mean(0) if len(dark) else np.array([0,0,0],np.float32)
    lines=text if isinstance(text,list) else [text]
    Afull=A
    if colr:
        A=A.copy();A[:,:colr[0]]=0;A[:,colr[1]:]=0
    bd=bands(A)
    if len(bd)!=len(lines):
        if len(lines)==1:bd=[(bd[0][0],bd[-1][1])]
        else:raise Exception('bands %d lines %d'%(len(bd),len(lines)))
    M=np.zeros((h,w),np.float32);szs=[]
    if len(lines)>1 and maxsz is None:
        pre=[]
        for (y0,y1),ln in zip(bd,lines):
            xs=np.where((A[y0:y1]>60).any(0))[0];pre.append(_mask_line(ln,w,y0,y1,xs.min(),font,'left',None,h,pad)[1])
        maxsz=min(pre)
    ext=[]
    for (y0,y1) in bd:
        xs=np.where((A[y0:y1]>60).any(0))[0];ext.append((xs.min(),xs.max()+1))
    allc=all(abs((a+b)/2-w/2)<=3 and a>1 for a,b in ext)
    for (y0,y1),ln,(xl,xr) in zip(bd,lines,ext):
        al=align
        if al=='auto':al='center' if allc else 'left'
        m,sz=_mask_line(ln,w,y0,y1,xl,font,al,maxsz,h,pad);M=np.maximum(M,m);szs.append(sz)
    has_out=bool(((A>128)&(orig[...,:3].sum(2)<fsum-200)).any()) and keep_shadow
    if has_out:
        O=np.asarray(Image.fromarray((M*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6)),np.float32)/255
        O=np.clip(O,0,1)
    else:O=np.zeros_like(M)
    a_out=M+O*(1-M)
    rgb=np.where(a_out[...,None]>0,(fill*M[...,None]+shadow*(O*(1-M))[...,None])/np.maximum(a_out[...,None],1e-6),0)
    tg=np.concatenate([rgb*a_out[...,None],a_out[...,None]*255],2).reshape(-1,4)
    pp=np.concatenate([pa[:,:3]*(pa[:,3:4]/255),pa[:,3:4]],1)
    out=np.zeros(len(tg),np.uint8)
    for k in range(0,len(tg),2048):
        dd=((tg[k:k+2048,None,:]-pp[None,:,:])**2);dd[...,3]*=2
        out[k:k+2048]=dd.sum(2).argmin(1)
    out=out.reshape(h,w)
    if colr:
        keep=np.ones((h,w),bool);keep[:,colr[0]:colr[1]]=False
        out=np.where(keep,ix,out)
    tp.put(i,out);return szs

import cv2
def banner(tp,iL,iR,text,font='djb',x0=58,maxw=146,maxh=25,outline=(70,35,25),fill=(255,255,255),dy=0):
    """banner split over 2 paletted textures [iL|iR] (same height). Redraws text in place."""
    tL,tR=tp.info(iL),tp.info(iR);H=tL['h']
    ixL,ixR=tp.idx(iL),tp.idx(iR)
    palL,palR=tL['pal'],tR['pal']
    rgbaL=palL[ixL];rgbaR=palR[ixR]
    img=np.concatenate([rgbaL,rgbaR],1).astype(np.uint8);W=img.shape[1]
    rgb=img[...,:3].copy();al=img[...,3]
    white=(rgb.min(2)>195)&(al>200)
    white[:,:x0]=False
    reg=cv2.dilate(white.astype(np.uint8),np.ones((7,7),np.uint8))>0
    reg[:,:x0-3]=False
    inp=cv2.inpaint(rgb,(reg&(al>200)).astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
    # text
    S=4
    sz=None
    for s in range(30,7,-1):
        f=getf(font,s*S);sw=max(1,int(1.3*S))
        bb=f.getbbox(text,stroke_width=sw)
        if (bb[2]-bb[0])/S<=maxw and (bb[3]-bb[1])/S<=maxh:sz=s;break
    sz=sz or 8;f=getf(font,sz*S);sw=max(1,int(1.3*S));bb=f.getbbox(text,stroke_width=sw)
    tw=(bb[2]-bb[0])/S;th=(bb[3]-bb[1])/S
    cx=x0+(W-x0-4)/2;cy=H/2+dy
    ox=(cx-tw/2)*S-bb[0];oy=(cy-th/2)*S-bb[1]
    m=Image.new('L',(W*S,H*S),0);ImageDraw.Draw(m).text((ox,oy),text,font=f,fill=255,stroke_width=sw)
    mo=np.asarray(m.resize((W,H),Image.LANCZOS),np.float32)/255
    m2=Image.new('L',(W*S,H*S),0);ImageDraw.Draw(m2).text((ox,oy),text,font=f,fill=255)
    mf=np.asarray(m2.resize((W,H),Image.LANCZOS),np.float32)/255
    out=inp.astype(np.float32)
    out=out*(1-mo[...,None])+np.array(outline,np.float32)*mo[...,None]
    out=out*(1-mf[...,None])+np.array(fill,np.float32)*mf[...,None]
    opq=(al>=250)
    for (t,pal,ix,x1,x2) in ((tL,palL,ixL,0,tL['w']),(tR,palR,ixR,tL['w'],W)):
        cand=np.where(pal[:,3]>=250)[0];pc=pal[cand,:3].astype(np.float32)
        sub=out[:,x1:x2].reshape(-1,3);new=ix.copy().reshape(-1)
        msk=(opq[:,x1:x2]).reshape(-1)&(reg[:,x1:x2]|(mo[:,x1:x2]>0.02)).reshape(-1)
        sel=np.where(msk)[0]
        for k in range(0,len(sel),4096):
            q=sel[k:k+4096];d=((sub[q,None,:]-pc[None])**2).sum(2);new[q]=cand[d.argmin(1)]
        tp.put(iL if x1==0 else iR,new.reshape(H,x2-x1))
    return sz

def styled(tp,i,text,font='djbi',maxw=None,align='center',shear=0.0,k_override=None,grad=True,emb=0,allow=None):
    """Re-render stylized outlined text using distance->color profile of original (paletted tex)."""
    t=tp.info(i);pal=t['pal'].astype(np.float32);ix=tp.idx(i);w,h=t['w'],t['h']
    O=pal[ix];A=O[...,3]
    R=(A>40).astype(np.uint8)
    dist=cv2.distanceTransform(np.pad(R,1),cv2.DIST_L2,3)[1:-1,1:-1]
    dmax=int(min(dist.max(),12))
    prof=[]
    for d in range(1,dmax+1):
        sel=(dist>d-1)&(dist<=d)&R.astype(bool)
        if sel.sum()<3:prof.append(prof[-1] if prof else np.array([255,255,255,255],np.float32));continue
        px=O[sel];prof.append(np.median(px,0))
    prof=np.array(prof)
    ys,xs=np.where(R>0);ob=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    # outline thickness: first depth where color ~ final fill color
    fillc=prof[-1];k=1
    for d in range(len(prof)):
        if np.abs(prof[d,:3]-fillc[:3]).sum()<40:k=d;break
    k=k_override or min(2,max(1,k))
    S=4;Ho=ob[3]-ob[1]
    mh=h-2;best=None
    for s in range(40,7,-1):
        f=getf(font,s*S);bb=f.getbbox(text,stroke_width=int((k+emb)*S))
        if (bb[3]-bb[1])/S<=min(mh,Ho+3) and (bb[2]-bb[0])/S<=(maxw or (w-2)):best=(s,f,bb);break
    s,f,bb=best
    tw=(bb[2]-bb[0])/S;th=(bb[3]-bb[1])/S
    x=(w-tw)/2 if align=='center' else ob[0]
    cy=(ob[1]+ob[3])/2
    ox=x*S-bb[0];oy=(cy-th/2)*S-bb[1]
    m=Image.new('L',(w*S,h*S),0);ImageDraw.Draw(m).text((ox,oy),text,font=f,fill=255,stroke_width=int((k+emb)*S))
    if shear:
        m=m.transform(m.size,Image.AFFINE,(1,shear,-shear*(oy+th*S/2),0,1,0),Image.BICUBIC)
    mm=np.asarray(m)>127
    d4=cv2.distanceTransform(np.pad(mm.astype(np.uint8),1),cv2.DIST_L2,3)[1:-1,1:-1]/S
    di=np.clip(np.ceil(d4).astype(int),1,len(prof))-1
    col=prof[di]
    inter=(R>0)&(dist>k+0.5)
    rowc=np.zeros((h,4),np.float32);okr=np.zeros(h,bool)
    for yy in range(h):
        sl=inter[yy]
        if sl.sum()>=2:rowc[yy]=np.median(O[yy][sl],0);okr[yy]=True
    if grad and okr.sum()>=2:
        yr=np.where(okr)[0];y0o,y1o=yr.min(),yr.max()
        ys4=np.where(mm.any(1))[0];ty0,ty1=ys4.min()/S,ys4.max()/S
        rel=np.clip((np.arange(h*S)/S-ty0)/max(ty1-ty0,1),0,1)
        src=np.clip(np.round(y0o+rel*(y1o-y0o)).astype(int),0,h-1)
        src=np.array([yr[np.abs(yr-v).argmin()] for v in src])
        interior=(d4>k+0.5)[...,None]
        col=np.where(interior,rowc[src][:,None,:],col)
    col=col*mm[...,None]
    # premultiply & downsample
    pm=np.concatenate([col[...,:3]*(col[...,3:4]/255),col[...,3:4]],2)
    pm=pm.reshape(h,S,w,S,4).mean((1,3))
    pp=np.concatenate([pal[:,:3]*(pal[:,3:4]/255),pal[:,3:4]],1)
    cand=np.array(allow if allow else range(len(pal)))
    tg=pm.reshape(-1,4);out=np.zeros(len(tg),np.uint8)
    for q in range(0,len(tg),2048):
        dd=((tg[q:q+2048,None,:]-pp[None,cand])**2);dd[...,3]*=2;out[q:q+2048]=cand[dd.sum(2).argmin(1)]
    tp.put(i,out.reshape(h,w));return s,k

class Pair:
    def __init__(s,tp,a,b):s.tp,s.a,s.b=tp,a,b
    def info(s,i):
        t=dict(s.tp.info(s.a));t['w']*=2;return t
    def idx(s,i):
        # right half translated into left palette
        L=s.tp.info(s.a)['pal'];R=s.tp.info(s.b)['pal'];ir=s.tp.idx(s.b)
        pl=np.concatenate([L[:,:3]*(L[:,3:4]/255.),L[:,3:4]],1).astype(np.float32)
        pr=np.concatenate([R[:,:3]*(R[:,3:4]/255.),R[:,3:4]],1).astype(np.float32)
        mp=np.array([((pl-pr[k])**2).sum(1).argmin() for k in range(len(R))],np.uint8)
        return np.concatenate([s.tp.idx(s.a),mp[ir]],1)
    def put(s,i,arr):
        w=arr.shape[1]//2;L=s.tp.info(s.a)['pal'];R=s.tp.info(s.b)['pal']
        pl=np.concatenate([L[:,:3]*(L[:,3:4]/255.),L[:,3:4]],1).astype(np.float32)
        pr=np.concatenate([R[:,:3]*(R[:,3:4]/255.),R[:,3:4]],1).astype(np.float32)
        mp=np.array([((pr-pl[k])**2).sum(1).argmin() for k in range(len(L))],np.uint8)
        s.tp.put(s.a,arr[:,:w].copy());s.tp.put(s.b,mp[arr[:,w:]].copy())

def layered(tp,i,text,layers,font='djb',shear=0.2,maxw=None,maxh=None,dy=0,allow=None):
    """layers: list of (stroke_px,(r,g,b)) outermost first; innermost stroke 0 = glyph."""
    t=tp.info(i);pal=t['pal'].astype(np.float32);w,h=t['w'],t['h'];S=4
    so=max(l[0] for l in layers)
    mh=maxh or h-1;mw=maxw or w-2
    for s in range(40,7,-1):
        f=getf(font,s*S);bb=f.getbbox(text,stroke_width=int(so*S))
        if (bb[3]-bb[1])/S<=mh and (bb[2]-bb[0])/S<=mw-abs(shear)*mh/2:break
    tw=(bb[2]-bb[0])/S;th=(bb[3]-bb[1])/S
    ox=(w-tw)/2*S-bb[0];oy=(h/2-th/2+dy)*S-bb[1]
    rgb=np.zeros((h*S,w*S,3),np.float32);al=np.zeros((h*S,w*S),np.float32)
    for sw,c in layers:
        m=Image.new('L',(w*S,h*S),0);ImageDraw.Draw(m).text((ox,oy),text,font=f,fill=255,stroke_width=int(sw*S))
        if shear:m=m.transform(m.size,Image.AFFINE,(1,shear,-shear*(oy+th*S/2),0,1,0),Image.BICUBIC)
        mm=(np.asarray(m)>127)
        rgb[mm]=c;al[mm]=1
    pm=np.concatenate([rgb*al[...,None]*(1),al[...,None]*255],2) if False else np.concatenate([rgb*al[...,None],al[...,None]*255],2)
    pm=pm.reshape(h,S,w,S,4).mean((1,3))
    pp=np.concatenate([pal[:,:3]*(pal[:,3:4]/255),pal[:,3:4]],1)
    cand=np.array(allow if allow else range(len(pal)))
    tg=pm.reshape(-1,4);out=np.zeros(len(tg),np.uint8)
    for q in range(0,len(tg),2048):
        dd=((tg[q:q+2048,None,:]-pp[None,cand])**2);dd[...,3]*=2;out[q:q+2048]=cand[dd.sum(2).argmin(1)]
    tp.put(i,out.reshape(h,w));return s

def mosaic_text(tp,tiles,cols,tw,th,box,text,layers,font='djb',maxw=None,maxh=None):
    """tiles: list of tex idx row-major; cols tiles per row; erase old text in box via inpaint, draw layered text."""
    rows=(len(tiles)+cols-1)//cols;Wp,Hp=cols*tw,rows*th
    img=np.zeros((Hp,Wp,3),np.uint8)
    for k,i in enumerate(tiles):
        t=tp.info(i);rgb=t['pal'][tp.idx(i)][...,:3].astype(np.uint8)
        img[(k//cols)*th:(k//cols+1)*th,(k%cols)*tw:(k%cols+1)*tw]=rgb
    x0,y0,x1,y1=box
    sub=img[y0:y1,x0:x1].astype(np.float32);lum=sub.mean(2)
    sat=sub.max(2)-sub.min(2)
    bgl=np.median(lum)
    m=((lum>bgl+45)&(sat<40))|(lum<bgl*0.35)
    m=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))
    mask=np.zeros((Hp,Wp),np.uint8);mask[y0:y1,x0:x1]=m*255
    inp=cv2.inpaint(img,mask,6,cv2.INPAINT_TELEA)
    S=4;bw,bh=x1-x0,y1-y0;so=max(l[0] for l in layers)
    for s in range(60,7,-1):
        f=getf(font,s*S);bb=f.getbbox(text,stroke_width=int(so*S))
        if (bb[2]-bb[0])/S<=(maxw or bw) and (bb[3]-bb[1])/S<=(maxh or bh):break
    ttw=(bb[2]-bb[0])/S;tth=(bb[3]-bb[1])/S
    ox=((x0+x1)/2-ttw/2)*S-bb[0];oy=((y0+y1)/2-tth/2)*S-bb[1]
    out=inp.astype(np.float32)
    for sw,c in layers:
        mk=Image.new('L',(Wp*S,Hp*S),0);ImageDraw.Draw(mk).text((ox,oy),text,font=f,fill=255,stroke_width=int(sw*S))
        a=np.asarray(mk.resize((Wp,Hp),Image.LANCZOS),np.float32)/255
        out=out*(1-a[...,None])+np.array(c,np.float32)*a[...,None]
    for k,i in enumerate(tiles):
        t=tp.info(i);pal=t['pal'];cand=np.where(pal[:,3]>=250)[0];pc=pal[cand,:3].astype(np.float32)
        ty,tx=(k//cols)*th,(k%cols)*tw
        blk=out[ty:ty+th,tx:tx+tw].reshape(-1,3);orig=tp.idx(i).reshape(-1).copy()
        chg=np.where((np.abs(blk-img[ty:ty+th,tx:tx+tw].reshape(-1,3).astype(np.float32)).sum(1)>2)&(pal[orig][:,3]>=250))[0]
        for q in range(0,len(chg),4096):
            qq=chg[q:q+4096];d=((blk[qq,None,:]-pc[None])**2).sum(2);orig[qq]=cand[d.argmin(1)]
        tp.put(i,orig.reshape(th,tw))
    return s

class Multi:
    def __init__(s,tp,ids):s.tp,s.ids=tp,ids
    def info(s,i):
        t=dict(s.tp.info(s.ids[0]));t['w']=sum(s.tp.info(k)['w'] for k in s.ids);return t
    def _pp(s,P):return np.concatenate([P[:,:3]*(P[:,3:4]/255.),P[:,3:4]],1).astype(np.float32)
    def idx(s,i):
        P0=s._pp(s.tp.info(s.ids[0])['pal']);out=[]
        for k in s.ids:
            P=s._pp(s.tp.info(k)['pal']);mp=np.array([((P0-P[j])**2).sum(1).argmin() for j in range(len(P))],np.uint8)
            out.append(mp[s.tp.idx(k)])
        return np.concatenate(out,1)
    def put(s,i,arr):
        P0=s._pp(s.tp.info(s.ids[0])['pal']);x=0
        for k in s.ids:
            w=s.tp.info(k)['w'];P=s._pp(s.tp.info(k)['pal'])
            mp=np.array([((P-P0[j])**2).sum(1).argmin() for j in range(len(P0))],np.uint8)
            s.tp.put(k,mp[arr[:,x:x+w]].copy());x+=w
