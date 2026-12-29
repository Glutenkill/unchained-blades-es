import struct,re
D=open('/home/claude/w/iso/PSP_GAME/USRDIR/data/font/logMI.ytfnt','rb').read()
R={}
for i in range(341+9463):
    r=D[i*12:i*12+12];c=struct.unpack('<H',r[:2])[0]
    if c in R and i<341:continue
    R[c]=(i,r)
ACC={'á':'@','é':'#','í':'|','ó':'^','ú':'`','ñ':'{','Á':'+','É':'}','Í':'[','Ó':']','Ú':'\\','Ñ':';','¡':'=','¿':'*'}
Q={'«':'"','»':'"'}
def adv(ch):
    ch=Q.get(ch,ch)
    r=R.get(ord(ch))
    if not r:return 6
    return struct.unpack('<H',r[1][10:12])[0]/64
def tag_strip(s):return re.sub(r'<\w+>','',s)
def width(line):return sum(adv(c) for c in tag_strip(line))
def patched_font():
    b=bytearray(D)
    for ch,code in ACC.items():
        src=R[ord(ch)][1];di=R[ord(code)][0]
        b[di*12+2:di*12+12]=src[2:12]   # conserva el código del donante
    return bytes(b)
def enc(s):
    return ''.join(ACC.get(c,Q.get(c,c)) for c in s)
