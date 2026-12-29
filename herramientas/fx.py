import sys
n=sys.argv[1]
fix={}
exec(open('/home/claude/w/work/fix.py').read())
p='/home/claude/w/work/t%s.tsv'%n
L=open(p).read().split('\n');out=[]
for l in L:
    if l:
        i=int(l.split('\t')[0])
        if i in fix:l='%d\t%s'%(i,fix[i])
    out.append(l)
open(p,'w').write('\n'.join(out))
