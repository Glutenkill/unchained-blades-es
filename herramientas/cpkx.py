import sys,os;sys.path.insert(0,'/home/claude/w/ub_tools')
import cpk
p,out=sys.argv[1],sys.argv[2]
d,h,files=cpk.parse(p);bad=0
for n,o,s,x in files:
    b=d[o:o+s]
    if b[:8]==b'CRILAYLA':
        try:b=cpk.decomp(b)
        except Exception as e:bad+=1;print('BAD',n);continue
    fp=os.path.join(out,n);os.makedirs(os.path.dirname(fp),exist_ok=True);open(fp,'wb').write(b)
print(len(files),'bad',bad)
