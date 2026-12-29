import sys
raw=sys.argv[1];r={}
for l in open(sys.argv[2],encoding='utf8'):
    l=l.rstrip('\n')
    if l:i,t=l.split('|',1);r[int(i)]=t
L=[]
for l in open(raw,encoding='utf8'):
    i,t=l.rstrip('\n').split('|',1);L.append('%s|%s\n'%(i,r.get(int(i),t)))
open(raw,'w',encoding='utf8').writelines(L)
