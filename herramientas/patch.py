import sys
def patch(p,fix):
    L=open(p).read().split('\n');out=[]
    for l in L:
        if not l:continue
        k=int(l.split('\t')[0]);out.append(f"{k}\t{fix[k]}" if k in fix else l)
    open(p,'w').write('\n'.join(out)+'\n')
