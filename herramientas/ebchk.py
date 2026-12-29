import json,sys;sys.path.insert(0,'/home/claude/w/ub_tools');import fontm
p=json.load(open('/home/claude/w/eb/pool.json'))
def check(f):
    r=[]
    for l in open(f):
        l=l.rstrip('\n')
        if not l:continue
        i,t=l.split('|',1);i=int(i);o=p[i][1];t=t.replace('\\n','\n')
        ws=[fontm.width(x) for x in t.split('\n')];ow=max(fontm.width(x) for x in o.split('\n'))
        if any(c in t for c in '+*=[];`{}|^@#\\') and not any(c in o for c in '*'):r.append((i,'CH',t))
        if i<264:lim=175
        else:lim=max(290,ow)
        if t.count('\n')>o.count('\n'):r.append((i,'LINEAS',o.count('\n'),t.count('\n')))
        if max(ws)>lim:r.append((i,round(max(ws)),round(lim),t.replace('\n','\\n')))
    return r
if __name__=='__main__':
    for x in check(sys.argv[1]):print(x)
