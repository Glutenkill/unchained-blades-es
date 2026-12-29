import sys,re,pickle;sys.path.insert(0,'/home/claude/w/ub_tools')
import fontm
SPK=pickle.load(open('/home/claude/w/work/spk.pkl','rb'))
def load(p):return {l.split('\t')[0]:l.rstrip('\n').split('\t',1)[1] for l in open(p) if l.strip()}
def check(b,t,narrow=208,wide=335):
    o=load(b);tt=load(t);bad=[]
    for k in tt:
        orig=o[k].replace('\\n','\n')
        keys=SPK.get(orig,[(4,-1)])
        lim=narrow if any(x[0]==0x34 for x in keys) else wide
        oc=o[k].count('\\n');tc=tt[k].count('\\n')
        if tc!=oc and not (not o[k].startswith('\\n') and tc<=2 and oc<=2):bad.append((k,'LINEAS',oc,tc))
        if re.findall(r'<\w+>',o[k])!=re.findall(r'<\w+>',tt[k]):bad.append((k,'TAGS'))
        w=max(fontm.width(x) for x in tt[k].replace('　','').split('\\n'))
        if w>lim:bad.append((k,round(w),lim,tt[k]))
    return bad
if __name__=='__main__':
    for x in check(sys.argv[1],sys.argv[2]):print(x)
