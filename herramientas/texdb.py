import numpy as np
import sys,os,glob
sys.path.insert(0,'/home/claude/w/ub_tools')
import textool as T
W='/home/claude/w/'
EX=W+'tx/ex_all/'
D=W+'iso/PSP_GAME/USRDIR/data/'
def load(p):return T.Tpk(open(p,'rb').read())
def allcpk():
    """returns {name: bytes} for modified files in togawa/all.cpk"""
    out={}
    def get(n):
        if n not in out:out[n]=load(EX+n)
        return out[n]
    tp=get('BATTLELAY.tpk')
    M={0:'Explosión',1:'Explosión',4:'Explosión',5:'Desencad.',6:'Ataque',7:'Ataque',8:'Ataque',9:'Hab.',10:'Hab.',11:'Hab.',12:'Objeto',13:'Objeto',14:'Objeto',15:'Defensa',16:'Defensa',17:'Defensa',18:'Huir',19:'Huir',20:'Huir',21:'Desencad.',22:'Desencad.'}
    for i,t in M.items():T.redraw(tp,i,t,'nar',maxsz=14)
    tp=get('CURSOL.tpk');T.redraw(tp,7,'—Grupo—','sans');T.redraw(tp,8,'— Todos —','sans')
    tp=get('DI_DATE.tpk')
    T.redraw(tp,8,'Superado');T.redraw(tp,9,'Probado')
    T.redraw(tp,10,['Pasos','Piso alcanzado','Combates','Monstruos vencidos'])
    T.redraw(tp,11,['Daño causado','Daño recibido','EXP obtenida','Seguidores K.O.','Huidas'])
    tp=get('DI_KEY.tpk')
    for i,n in ((0,'Calavera'),(1,'Sol'),(2,'Escama'),(3,'Corona'),(10,'Ala'),(11,'Concha')):T.redraw(tp,i,'¡Emblema de %s!'%n,maxsz=11)
    T.redraw(tp,5,'Obtenido')
    tp=get('DI_CLEAR.tpk');T.redraw(tp,6,['Pasos','Premio'])
    tp=get('RESULT.tpk');T.redraw(tp,40,'Liberar');T.redraw(tp,41,'Nv.');T.redraw(tp,42,'Aceptar')
    for n in ['ELEPHANT','GIANT','GROUND','TURTLE','LEO','BIRD','SKY']:
        tp=get(n+'_MAP_INFO.tpk');T.redraw(tp,5,'Explorado',colr=(0,98))
    tp=get('DI_CLEAR.tpk');T.styled(tp,5,'¡Hecho!',font='djb',shear=.22)
    tp=get('BURST_OK.tpk')
    for i in (0,1):T.styled(tp,i,'Listo',font='djb')
    tp=get('ACEFFECT.tpk')
    T.styled(tp,0,'Sinc.',font='djb',shear=.2);T.styled(tp,1,'Ruptura',font='djb',shear=.2);T.styled(tp,2,'Unión',font='djb',shear=.2)
    tp=get('DI_ICON.tpk')
    for i in range(22,27):T.redraw(tp,i,'rest.',colr=(34,200))
    tp=get('CSM_WORD_DIR.tpk');LY=[(2.5,(255,0,0)),(1.3,(255,70,70)),(0,(255,255,255))]
    CS=['Vagabundo', 'Lagartito', 'Lagarto', 'Escudero', 'Matador', 'Legionario', 'Caballero', 'Maestro Espada', 'Caballero Dragón', 'Dragón', 'Gran Dragón', 'Dragón Legendario', 'Emperador Dragón', 'Escudero', 'Desesperado', 'Acechasombras', 'Caminante Nocturno', 'Fantasma', 'Hoja Sombría', 'Borrador', 'Portador Oscuro', 'Señor Nocturno', 'Devoraalmas', 'Diablo', 'Aprendiz', 'Neófito', 'Mago', 'Hechicero', 'Adepto', 'Archimago', 'Arcanista', 'Maestro Arcano', 'Gran Magus', 'Oráculo', 'Reina del Caos', 'Guijarro', 'Peñasco', 'Escudero', 'Puño de Hierro', 'Soldado', 'Guerrero', 'Destructor', 'Maestro de Guerra', 'Gladiador', 'Campeón', 'Paladín', 'Máximo', 'Hércules', 'Hierba', 'Flor', 'Aprendiz', 'Cantante', 'Bardo', 'Diva', 'Hijo del Bosque', 'Nómada', 'Hablaespíritus', 'Chamán', 'Elementalista', 'Maestro Natura', 'Gran Diva', 'Polluelo', 'Gorrión', 'Alumna de Danza', 'Bailarina', 'Esgrimista', 'Bailaespadas', 'Esgrimista Encantada', 'Caballero Rúnico', 'Maestro Esgrimista', 'Prima Donna', 'Gran Dama', 'Esgrimista Real', 'Emperatriz', 'Serpiente', 'Cobra', 'Aprendiz', 'Sacerdotisa', 'Sanadora', 'Médico', 'Energista', 'Salvavidas', 'Maestro Clérigo', 'Hermana Santa', 'Sagrado', 'Santo', 'Mano de Dios', 'Bestia', 'Zorro', 'Aprendiz', 'Cazador', 'Hondero', 'Guardabosques', 'Arquero', 'Pistolero', 'Francotirador']
    pairs=[((1,2),'Ojo de Halcón'),((3,4),'Tiro Certero'),((5,6),'Robin Hood'),((17,18),'Novato'),((19,20),'Principiante'),((21,22),'Guerrero'),((23,24),'Esqueleto'),((217,0),'Estrella Fugaz')]
    pairs+=[((25+2*k,26+2*k),n) for k,n in enumerate(CS)]
    for (l,r),n in pairs:T.layered(T.Pair(tp,l,r),0,n,LY,allow=[0,7,12,15])
    T.redraw(tp,13,'Rango de Carisma',font='sansb')
    B={'ARK':(16,17,'Arca Infinita'),'BIRD':(17,16,'Titán Aguila'),'ELEPHANT':(16,17,'Titán Slon'),'ELEPHANT2':(16,17,'Titán Slon'),'GIANT':(20,21,'Titán Darius'),'GROUND':(15,16,'Templo de las Pruebas'),'LEO':(12,13,'Titán Loewe'),'SKY':(16,17,'Templo del Cielo'),'TURTLE':(16,17,'Titán Tortuga')}
    for n,(a,b,t) in B.items():
        tp=get('DIR_'+n+'.tpk')
        if tp.info(a)['w']!=128:a,b=b,a
        T.banner(tp,a,b,t,x0=28,maxw=170)
    r={k:bytes(v.d) for k,v in out.items()};r.update(combo());return r
def gameover():
    tp=load(W+'tx/ex_gameover/GAMEOVER.tpk')
    T.mosaic_text(tp,list(range(1,9)),4,128,128,(78,98,395,162),'Fin del juego',[(3.5,(0,0,0)),(2.2,(235,235,235)),(0,(125,125,125))],font='djb')
    return {'GAMEOVER.tpk':bytes(tp.d)}
def sortby(tq):
    import numpy as np
    from PIL import Image,ImageDraw
    a=np.array(tq.rgba(1)).astype(float);ix=tq.idx(1);pal=tq.info(1)['pal'].astype(float)
    y0,y1,x0,x1=9,29,22,100
    for y in range(y0,y1):
        vy=max(0,1-((y-19)/10)**2)**.5
        for x in range(x0,x1):
            t=max(0,1-((x-61)/41)**2)**.8*vy;a[y,x]=[7+105*t,5+75*t,5+75*t,165+40*t]
    im=Image.fromarray(a.astype(np.uint8),'RGBA');d=ImageDraw.Draw(im)
    f=T.getf('sans',13);tx='Ordenar';bb=f.getbbox(tx);w=bb[2]-bb[0]
    d.text((61-w/2-bb[0],19-(bb[1]+bb[3])/2),tx,font=f,fill=(255,255,255,255))
    b=np.array(im).astype(float)
    for y in range(y0,y1):
        for x in range(x0,x1):ix[y,x]=((pal-b[y,x])**2).sum(1).argmin()
    tq.put(1,ix)
def loose():
    out={}
    tp=load(D+'hata/director/CAMPMENU.tpk')
    M={33:['Objetos','Habilid.','Orden','Estado','Person.','Misiones','Guardar','Sistema'],34:['Misiones','Guardar','Sistema'],43:['Equipo','Mapa hab.'],44:['Maestro','Seguidor','Ánima'],45:['Maestro','Seguidor'],46:['Misiones actuales','Misiones completas'],47:['Enciclopedia','Tutorial','Opciones','Volver al título'],74:['Ánimo','PP','Coste'],77:'PV',76:'PM',78:'ATQ',83:'VEL',87:'FUE',81:['Género','Rasgo','Ánimo','PP'],84:'Carisma',85:'Explosión',86:'Título',89:'Capacidad',90:'Coste',91:'Sig. EXP',92:['PV','Ánima'],93:'S í',154:'Hueco libre',155:'¿OK?',156:'Dejar seguidor'}
    for i,t in M.items():T.redraw(tp,i,t)
    out['hata/director/CAMPMENU.tpk']=bytes(tp.d)
    tp=load(D+'hata/director/HD_SORT.tpk')
    T.redraw(tp,4,['Clan','Elemento','PV']);T.redraw(tp,5,['ATQ','DEF','MAG']);sortby(tp)
    out['hata/director/HD_SORT.tpk']=bytes(tp.d);out.update(town())
    tp=load(D+'hata/war/WAR_BUTT_RES.tpk');W_=(255,255,255)
    for i,(t,ly) in enumerate([('Fallo',[(4,W_),(2.6,(90,30,120)),(0,(190,90,230))]),('Mal',[(4,W_),(2.6,(20,70,170)),(0,(80,190,255))]),('¡Bien!',[(4,W_),(2.6,(230,40,0)),(0,(255,210,20))]),('¡¡GENIAL!!',[(4,W_),(2.6,(200,0,0)),(0,(255,90,20))])]):
        T.layered(tp,i,t,ly,font='djb',shear=.2,maxh=58)
    out['hata/war/WAR_BUTT_RES.tpk']=bytes(tp.d)
    tp=load(D+'hata/war/WAR_START.tpk');W_=(255,255,255)
    T.layered(T.Multi(tp,[1,2]),0,'¡Lucha!',[(4,W_),(2.6,(230,20,0)),(0,(255,200,0))],shear=.2,maxh=68)
    T.layered(T.Multi(tp,[4,5,6,7]),0,'Derrota',[(4,W_),(2.6,(0,70,190)),(0,(90,200,255))],shear=.2,maxh=60)
    RD=[(4,W_),(2.6,(150,0,20)),(0,(225,35,55))]
    T.layered(T.Multi(tp,[8,9]),0,'Duelo',RD,shear=.2,maxh=60)
    T.layered(T.Multi(tp,[10,11]),0,'Singular',RD,shear=.2,maxh=60)
    T.layered(T.Multi(tp,[12,13,14]),0,'Victoria',[(4,W_),(2.6,(160,15,40)),(0,(250,95,110))],shear=.2,maxh=60)
    out['hata/war/WAR_START.tpk']=bytes(tp.d)
    tp=load(D+'hata/war/WAR_PUSH.tpk');T.styled(tp,7,'¡Pulsa!',font='narb',shear=.22)
    out['hata/war/WAR_PUSH.tpk']=bytes(tp.d)
    return out
if __name__=='__main__':
    a=allcpk();l=loose();print(len(a),len(l))
def options():
    tp=load(W+'tx/ex_scrAll/HD_OPTION.tpk')
    M={4:'Volumen',5:'Batalla',6:'Evento',7:'Instal. datos',8:'Sí',14:'No',15:'No',16:'Sí',12:'Instalar',
       9:['Efectos','Música','Voces'],10:['Flujo combate','Cursor','Mens. combate'],11:['Vel. mensajes','Voces','Efectos'],
       18:['Continuar auto','Predeterm.','Ver: No']}
    for i,t in M.items():T.redraw(tp,i,t)
    ic=tp.idx(17).copy();T.redraw(tp,17,['Continuar','Memoria','Ver: Sí'],colr=(35,128));n=tp.idx(17);n[16:,:35]=n[-1,0];n[:16,:35]=ic[:16,:35];tp.put(17,n)
    return {'HD_OPTION.tpk':bytes(tp.d)}

def scr():
    out={}
    EVE.pop('_x179',None);out.update(evebg3());out.update(evebg2());out.update(options());out.update(evebg(('EVE_BG150','EVE_BG151','EVE_BG152')))
    return out
def mosedit(tp,tiles,cols,tw,th,edits):
    """edits: (box,text,color,thr,align) ; mask=pixels deviating from box median; inpaint; draw text; requantize."""
    import numpy as np,cv2
    from PIL import Image,ImageDraw
    rows=(len(tiles)+cols-1)//cols;Wp,Hp=cols*tw,rows*th
    img=np.zeros((Hp,Wp,3),np.uint8)
    for k,i in enumerate(tiles):
        t=tp.info(i);img[(k//cols)*th:(k//cols+1)*th,(k%cols)*tw:(k%cols+1)*tw]=t['pal'][tp.idx(i)][...,:3]
    orig=img.copy()
    for box,text,col,thr,al in edits:
        x0,y0,x1,y1=box;S=4;bw,bh=x1-x0,y1-y0;_ok=False
        for s_ in range(30,5,-1):
            f_=T.getf("sans",s_*S);b_=f_.getbbox(text)
            if (b_[2]-b_[0])/S<=bw and (b_[3]-b_[1])/S<=bh:_ok=s_>=8;break
        if not _ok:continue
        sub=img[y0:y1,x0:x1].astype(np.float32)
        med=np.median(sub.reshape(-1,3),0);m=(np.abs(sub-med).sum(2)>thr).astype(np.uint8)
        m=cv2.dilate(m,np.ones((3,3),np.uint8));mask=np.zeros((Hp,Wp),np.uint8);mask[y0:y1,x0:x1]=m*255
        img=cv2.inpaint(img,mask,3,cv2.INPAINT_TELEA)
        S=4;bw,bh=x1-x0,y1-y0
        for s in range(30,5,-1):
            f=T.getf("sans",s*S);bb=f.getbbox(text)
            if (bb[2]-bb[0])/S<=bw and (bb[3]-bb[1])/S<=bh:break
        tw_=(bb[2]-bb[0])/S;th_=(bb[3]-bb[1])/S
        ox=(x0 if al=='l' else (x0+x1)/2-tw_/2)*S-bb[0];oy=((y0+y1)/2-th_/2)*S-bb[1]
        mk=Image.new('L',(Wp*S,Hp*S),0);ImageDraw.Draw(mk).text((ox,oy),text,font=f,fill=255)
        a=np.asarray(mk.resize((Wp,Hp),Image.LANCZOS),np.float32)/255
        img=(img*(1-a[...,None])+np.array(col,np.float32)*a[...,None]).astype(np.uint8)
    for k,i in enumerate(tiles):
        t=tp.info(i);pal=t['pal'];cand=np.where(pal[:,3]>=250)[0];pc=pal[cand,:3].astype(np.float32)
        ty,tx=(k//cols)*th,(k%cols)*tw
        blk=img[ty:ty+th,tx:tx+tw].reshape(-1,3).astype(np.float32);o=tp.idx(i).reshape(-1).copy()
        old=orig[ty:ty+th,tx:tx+tw].reshape(-1,3).astype(np.float32)
        chg=np.where((np.abs(blk-old).sum(1)>2)&(pal[o][:,3]>=250))[0]
        for q in range(0,len(chg),4096):
            qq=chg[q:q+4096];d=((blk[qq,None,:]-pc[None])**2).sum(2);o[qq]=cand[d.argmin(1)]
        tp.put(i,o.reshape(th,tw))
BTL=[((108,37,146,49),'Ataque',(240,215,30),120,'l'),((101,50,132,59),'Hab.',(235,235,235),150,'l'),((110,61,130,71),'Objeto',(150,150,150),60,'l'),((96,75,130,85),'Defensa',(235,235,235),150,'l'),((92,88,132,98),'Huir',(235,235,235),150,'l'),((366,106,393,116),'Repetir',(255,255,255),150,'l'),((348,117,393,127),'Auto',(255,255,255),150,'l')]
def evebg(names=('EVE_BG150',)):
    out={}
    for n in names:
        tp=load(W+'tx/ex_scrAll/%s.tpk'%n);mosedit(tp,list(range(8)),4,128,128,BTL);out[n+'.tpk']=bytes(tp.d)
    return out
def _dim(b,col_attack,col):
    o=[]
    for (bx,t,c,thr,al) in b:
        if t=='Ataque':c=col_attack
        elif t=='Objeto':c=(90,90,90)
        elif bx[0]<200:c=col
        o.append((bx,t,c,thr,al))
    return o
BTL_DARK=_dim(BTL,(165,145,10),(175,175,175))
def evebg2():
    out={}
    tp=load(W+'tx/ex_scrAll/EVE_BG174.tpk');mosedit(tp,list(range(8)),4,128,128,BTL_DARK);out['EVE_BG174.tpk']=bytes(tp.d)
    tp=load(W+'tx/ex_scrAll/EVE_BG175.tpk')
    E=[(((92,37,146,50) if t=='Ataque' else (96,60,134,72) if t=='Objeto' else bx),t,c,th,a) for bx,t,c,th,a in _dim(BTL,(175,175,175),(175,175,175))]+[((192,27,262,46),'Huir',(235,235,235),150,'l'),((208,50,274,62),'Explosión',(235,225,20),120,'c'),((100,100,150,114),'Explosión',(165,145,10),100,'l')]
    mosedit(tp,list(range(8)),4,128,128,E);out['EVE_BG175.tpk']=bytes(tp.d)
    return out
def town():
    tp=load(D+'hata/director/TOWN.tpk')
    pr={'Store':'Guardar','Withdraw':'Retirar','Leave':'Salir','Buy Weapons':'Comprar armas','Buy Armor':'Comprar armad.','Buy Items':'Comprar obj.','Sell':'Vender','Talk':'Hablar','Accept Quest':'Aceptar misión','Report Quest':'Informar misión','Synthesize':'Sintetizar','Change Master':'Cambiar Maestro','Stay':'Descansar','Heal':'Curar','To World Map':'Mapa mundial'}
    names={22:'Store',23:'Withdraw',24:'Leave',25:'Store',26:'Withdraw',27:'Leave',42:'Buy Weapons',43:'Buy Armor',44:'Buy Items',45:'Sell',46:'Talk',47:'Leave',48:'Buy Weapons',49:'Buy Armor',50:'Buy Items',51:'Sell',52:'Talk',53:'Leave',54:'Accept Quest',55:'Report Quest',56:'Accept Quest',57:'Report Quest',58:'Synthesize',59:'Store',60:'Talk',61:'Leave',62:'Synthesize',63:'Store',64:'Talk',65:'Change Master',66:'Change Master',67:'Stay',68:'Heal',69:'Stay',70:'Heal',71:'To World Map',72:'To World Map'}
    for i,n in names.items():T.redraw(tp,i,pr[n],colr=(4,112),maxsz=11)
    for i,t in {16:'Coste',17:'Sínt.',18:'¿Sintetizar?',19:'Tienes',20:'Maestría',21:'Éxito',128:'Tienes',129:'Cant.',130:'Coste',131:'¿Comprar?'}.items():T.redraw(tp,i,t)
    return {'hata/director/TOWN.tpk':bytes(tp.d)}
def combo():
    out={}
    tp=load(EX+'COMBOHIT.tpk');T.layered(tp,0,'Golpe',[(2.5,(30,10,0)),(0,(255,140,10))],font='djb',shear=.2,maxw=40,maxh=24);out['COMBOHIT.tpk']=bytes(tp.d)
    tp=load(EX+'COMBODAMAGE.tpk');T.layered(tp,7,'DAÑO',[(1.8,(0,0,0)),(0,(255,255,255))],font='djb',shear=.2,maxw=50,maxh=22);n=tp.idx(7).copy();z=n[0,0];n2=np.full_like(n,z);n2[:,30:]=n[:,:-30];tp.put(7,n2);out['COMBODAMAGE.tpk']=bytes(tp.d)
    return out
_Wh=(240,240,240)
def _L(boxes,texts,col=_Wh,thr=140,al='l'):return [(b,t,col,thr,al) for b,t in zip(boxes,texts)]
_B188=[((94,38,130,49),'Ataque',_Wh,150,'l'),((102,51,124,61),'Hab.',_Wh,150,'l'),((103,63,126,75),'Objeto',_Wh,150,'l'),((96,76,128,87),'Defensa',_Wh,150,'l'),((94,90,130,98),'Huir',_Wh,150,'l'),((364,107,392,115),'Repetir',_Wh,150,'l'),((344,117,392,125),'Auto',_Wh,150,'l')]
_SK=[(93,25,262,35),(93,35,262,44),(93,44,262,53)]
_SK2=[(93,25,300,35),(93,35,300,44),(93,44,300,53)]
EVE={
 'EVE_BG188':_B188+[((105,113,147,126),'Desencad.',(255,225,200),150,'l')],
 'EVE_BG203':[((108,38,144,49),'Ataque',(240,215,30),120,'l')]+_B188[1:],
 'EVE_BG158':_L([(268,59,366,69),(268,69,366,79)],['¡Los Caballeros','se unen a la batalla!']),
 'EVE_BG168':_L(_SK,['¡Habilidad [Espada Ígnea] aprendida!','Quema al enemigo al cortarlo con una','hoja candente. (1 objetivo/Solo espada)'],(235,235,225)),
 'EVE_BG184':_L(_SK2,['¡Habilidad Vínculo [Corte Ardiente] aprendida!','Corta en llamas y parte a un','enemigo en dos. (1 objetivo/Solo espada)'],(235,235,225)),
 'EVE_BG173':_L(_SK2,['¡Puntos de Maestría de Explosión obtenidos!','La capacidad del Medidor de Explosión sube 1.','Ya hay Habilidades de Explosión superiores.'],(235,235,225)),
 '_x179':_L([(190,186,246,196),(190,199,246,209),(190,212,246,222),(190,225,246,235)],['Sin seguidor']*4,(225,225,225),120,'c')+[((99,154,134,163),'Orden',_Wh,150,'l')],
 'EVE_BG216':[((229,107,391,120),'¿Dejar a este seguidor?',_Wh,140,'l'),((262,123,292,135),'Sí',_Wh,140,'c'),((333,123,360,135),'No',_Wh,140,'c'),((98,25,134,34),'Orden',_Wh,150,'l')],
 'EVE_BG202':[((241,72,268,80),'Bono',(40,230,40),150,'l'),((252,86,322,95),'Sin bajas',_Wh,150,'l'),((252,97,322,106),'Sin daño',_Wh,150,'l'),((252,109,322,118),'Lobo solitario',_Wh,150,'l'),((252,120,322,129),'Berserker',_Wh,150,'l'),((252,131,322,140),'Primer ataque',_Wh,150,'l')],
}
EVE['EVE_BG159']=EVE['EVE_BG160']=EVE['EVE_BG158']
EVE['EVE_BG171']=EVE['EVE_BG172']=EVE['EVE_BG168']
EVE['EVE_BG171']=EVE['EVE_BG168']+[((160,89,300,106),'Diagrama de Habilidades',_Wh,150,'c')]
def evebg3():
    out={}
    for n,e in EVE.items():
        tp=load(W+'tx/ex_scrAll/%s.tpk'%n);mosedit(tp,list(range(8)),4,128,128,e);out[n+'.tpk']=bytes(tp.d)
    return out
