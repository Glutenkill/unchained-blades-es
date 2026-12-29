import sys,json;sys.path.insert(0,'/home/claude/w/ub_tools');import fontm
p=json.load(open('/home/claude/w/eb/pool.json'))
def wrap(t,n,lim):
    w=t.split(' ');best=None
    # balanced: try minimal max-width with exactly <=n lines via greedy at decreasing limits
    for L in range(int(lim),60,-4):
        lines=[];cur=''
        for x in w:
            c=(cur+' '+x).strip()
            if fontm.width(c)<=L or not cur:cur=c
            else:lines.append(cur);cur=x
        lines.append(cur)
        if len(lines)<=n:best=lines;break
    return best
raw,out=sys.argv[1],sys.argv[2]
o=open(out,'w')
for l in open(raw,encoding='utf8'):
    l=l.rstrip('\n')
    if not l:continue
    i,t=l.split('|',1);i=int(i);n=p[i][1].count('\n')+1
    if t!=t.strip() or t[:1]==' ':o.write('%d|%s\n'%(i,t));continue
    if '\\n' in t:o.write('%d|%s\n'%(i,t));continue
    lim=175 if i<264 else 290
    # for multi-line, aim for balance: use limit 285
    r=wrap(t,n,lim-5)
    if r is None:print('OVER',i,t);r=[t]
    o.write('%d|%s\n'%(i,'\\n'.join(r)))
