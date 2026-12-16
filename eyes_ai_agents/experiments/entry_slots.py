from entry_delta import *
R=Path(__file__)
def cases(dat):
    rows=layout(dat)
    common=sorted(set(rows[0])&set(rows[1]))
    for m in range(1<<len(common)):
        fixed={c for i,c in enumerate(common) if m>>i&1}
        groups=parts(rows,fixed)
        if groups and all(not g for p,g,(a,b) in groups):
            yield fixed,set(common)-fixed,groups
def mask(v):return sum(1<<i for i in set(v))
def tables(case,trigger=None):
    fixed,moved,groups=case
    result=[]
    for p,g,(a,b) in groups:
        opts=[]
        for d in range(83):
            pair=[{(t+d)%83:c for c,t in x.items()} for x in (a,b)]
            if any(len(x)!=len(y) for x,y in zip(pair,(a,b))):continue
            if trigger and any(any(h in trigger[j][c] for h,c in r.items()) for j,r in enumerate(pair)):continue
            x,y=[mask(r) for r in pair]
            same=mask(h for h,c in pair[0].items() if c in fixed)
            if any(pair[1].get(h)==c and c in moved for h,c in pair[0].items()):continue
            u,v=[mask(h for h,c in r.items() if c in moved) for r in pair]
            opts.append((x,y,(x&y)^same|u|v,u,v,pair))
        if not opts:return
        result.append(opts)
    return sorted(result,key=lambda opts:(len(opts),-opts[0][2].bit_count(),-sum(x.bit_count() for x in opts[0][:2])))
def run(case,opts,cap,trigger=None,finish=None):
    if not opts:return
    def dfs(i,w,e,m,path):
        if i==len(opts):return path if finish is None else finish(path,m)
        for o in (opts[i][:1] if not i and not trigger else opts[i]):
            x,y,b,u,v,pair=o
            if x&w or y&e:continue
            b=b|m|(x&e)|(y&w)
            if b.bit_count()>cap:continue
            if any(not any(not (xx&(w|x) or yy&(e|y)) and (b|bb|(xx&(e|y))|(yy&(w|x))).bit_count()<=cap for xx,yy,bb,*_ in q) for q in opts[i+1:]):continue
            res=dfs(i+1,w|x,e|y,b,path+[pair])
            if res:return res
    return dfs(0,0,0,0,[])
if __name__=='__main__':
    cs=list(cases(data));print(len(cs),flush=True)
    for cap in range(11,21):
        n=0
        for case in cs:
            if len(case[1])>cap:continue
            res=run(case,tables(case),cap)
            if res:n+=1;print(cap,case[0],flush=True);break
        print(cap,n,flush=True)
        if n:break

