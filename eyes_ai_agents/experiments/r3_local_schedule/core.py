from reference import *
raw=load_corpus()
rows=[r[1:] for r in raw.values()]
job=(3,17,17) if len(sys.argv)==1 else (4,11,11)
maskfile='first.mask' if len(sys.argv)==1 else 'restricted.mask'
forkfile='fork8.out' if len(sys.argv)==1 else 'fork_restrict.out'
def line(tag):
    return next(l.split() for l in (HERE/tag).read_text().splitlines() if tuple(map(int,l.split()[:3]))==job)
G=tuple(map(int,line('eyes.jobs')[3:]))
selected=list(range(9))
m=line(maskfile)[3:]
for p in range(9):
    subset=[i for i in selected if i!=p]
    if not possible([rows[i] for i in subset],job[2],job[1],G,[m[i] for i in subset]):selected=subset
assert len(selected)==1
panel=selected[0];print('panel',panel)
f=list(m[panel])
for i,x in enumerate(f):
    if x=='3':continue
    f[i]='3'
    if possible([rows[panel]],job[2],job[1],G,[f]):f[i]=x
assert not possible([rows[panel]],job[2],job[1],G,[f])
core=[(t+1,int(flag)) for t,flag in enumerate(f) if flag!='3']
print(core)
proof=[]
for t,flag in core:
    for l in (HERE/forkfile).read_text().splitlines():
        parts=l.split();i,s,k,a,b,start,n,visited=map(int,parts[:8])
        if (i,s,k)!=job or panel not in (a,b) or not start<=t-1<start+n:continue
        if int(parts[8+(b==panel)][t-1-start]) & flag == flag and int(parts[8+(b==panel)][t-1-start])!=3:
            proof.append(dict(raw=t,mask=flag,panels=[a,b],start=start,count=n,visited=visited))
            if flag:break
    if not any(v['raw']==t for v in proof):raise RuntimeError('missing direct fork reason')
print(proof)
(HERE/('core'+str(job[0])+'.json')).write_text(json.dumps(proof,indent=2))


