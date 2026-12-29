import json,glob,sys
n=int(sys.argv[1]);start=int(sys.argv[2]);cnt=int(sys.argv[3])
o=json.load(open('/home/claude/w/work/order2.json'))
done=set()
for f in glob.glob('/home/claude/w/work/b*.tsv'):
    for l in open(f):done.add(l.rstrip('\n').split('\t',1)[1].replace('\\n','\n'))
import re
rem=[t for t,f in o if t not in done and re.search("[A-Za-z]{3}",t)]
with open('/home/claude/w/work/b%03d.tsv'%n,'w') as f:
    for i,t in enumerate(rem[:cnt]):f.write('%d\t%s\n'%(i+start,t.replace('\n','\\n')))
