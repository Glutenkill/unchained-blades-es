import sys,re;sys.path.insert(0,'/home/claude/w/ub_tools');import fontm
b={}
for l in open('/home/claude/w/work/b100.tsv'):
    i,t=l.rstrip('\n').split('\t',1);b[i]=t
LIM=300
def wrap(t,n):
    if t.count('\\n')==n:return t
    s=t.replace('\\n',' ').replace('  ',' ').strip()
    if n==0:return s
    w=s.split(' ');best=None
    for k in range(1,len(w)):
        a=' '.join(w[:k]);c=' '.join(w[k:])
        m=max(fontm.width(a),fontm.width(c))
        if best is None or m<best[0]:best=(m,a+'\\n'+c)
    return best[1]
out=[]
for l in open(sys.argv[1]):
    l=l.rstrip('\n')
    if not l:continue
    i,t=l.split('\t',1);t=wrap(t,b[i].count('\\n'))
    out.append(i+'\t'+t)
    w=max(fontm.width(x) for x in t.split('\\n'))
    if w>LIM:print('W',i,round(w),t)
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
