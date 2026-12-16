from once_rank import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
from concurrent.futures import ProcessPoolExecutor
import time,sys
B=Path(__file__)
main=['W1','E2']
links=[(u,v) for u,v in eq if u[0] in main]
group=['E3','W4','E4','E5']
def trial(task):
    a,b,extra,cap=task
    start=time.monotonic()
    ev=dict(W1=a,E2=b)
    s=Cadical195();add=s.add_clause;top=83
    def zeros(n):
        nonlocal top
        top+=n;return list(range(top-n+1,top+1))
    def one(opts):
        nonlocal top
        add(opts)
        f=CardEnc.atmost(opts,1,top_id=top)
        top=f.nv;s.append_formula(f.clauses)
    f=CardEnc.atmost(list(range(1,84)),37,top_id=top,encoding=EncType.cardnetwrk)
    top=f.nv;s.append_formula(f.clauses);add([1])
    risk=zeros(83);one(risk)
    for h in range(1,83):add([-h,-h-1,risk[h]])
    # rank in initial deck or extrapolated post-event deck at raw 0
    R={}
    def row(seg,c):
        if (seg,c) not in R:
            R[seg,c]=zeros(83);one(R[seg,c])
        return R[seg,c]
    M={};post={}
    def read(seg,c,i,prior=[]):
        v=row(seg,c);j=i%83;v=v[j:]+v[:j]
        for h,x in enumerate(v):add(prior+[-x,h+1])
        return v
    for k,t in ev.items():
        for i,c in enumerate(D[k]):
            v=M[k,i]=read(-1 if i<=t else t,c,i)
            add([v[0] if i==t else -v[0]])
            if i>t:post[t,c]=(row(-1,c),row(t,c))
    for u,v in links:
        for x,y in zip(M[u],M[v]):
            if x!=y:add([-x,y]);add([x,-y])
    if extra:
        # All other panels until first event. A non-header in group cannot trigger before 10.
        for k,r in D.items():
            if k in main:continue
            prior=[]
            for i,c in enumerate(r):
                v=read(-1,c,i,prior)
                if k in group and 1<=i<=9:add([prior[0],-v[0]])
                prior.append(v[0])
    for c in range(83):row(-1,c)
    for t in set([-1,a,b]):
        grid=[r for (j,c),r in R.items() if j==t]
        for line in zip(*grid):
            if t==-1:one(list(line))
            else:
                f=CardEnc.atmost(list(line),1,top_id=top)
                top=f.nv;s.append_formula(f.clauses)
    out=dict(a=a,b=b)
    s.conf_budget(cap)
    status=s.solve_limited()
    out.update(status=str(status),conflicts=s.accum_stats()['conflicts'])
    if status:
        model=set(s.get_model())
        ranks={(t,c):next(i for i,x in enumerate(v) if x in model) for (t,c),v in R.items()}
        H=[i for i in range(83) if 1+i in model]
        assert len(H)<=37 and 0 in H and sum(i-1 in H for i in H)<=1
        for t in set([-1,a,b]):
            vals=[x for (j,c),x in ranks.items() if j==t]
            assert len(vals)==len(set(vals))
        h={};events={}
        for k,r in D.items():
            if k not in main and not extra:continue
            for i,c in enumerate(r):
                t=ev.get(k,len(r))
                y=h[k,i]=(ranks[-1 if i<=t else t,c]-i)%83
                assert y in H
                if k in main:assert (y==0)==(i==t)
                elif y==0:
                    assert k not in group or i==0 or i>=10
                    events[k]=i;break
        assert all(h[u]==h[v] for u,v in links)
        key=[sorted((t,c,x)for (t,c),x in ranks.items()),H]
        out.update(events=events,key=key,keysha=sha(json.dumps(key).encode()))
    s.delete()
    return out
if __name__=='__main__':
    src=Z.with_suffix('.json')
    pairs=[(a,b)for a,b in json.loads(src.read_bytes())['results'] if a<=42 or b<=50]
    rng=random.Random(2199);rng.shuffle(pairs)
    n=int(sys.argv[1]);cap=int(sys.argv[2]);tasks=[(a,b,True,cap) for a,b in pairs[:n]]
    files=[B,Z,C,src,B.with_name('fresh_clock.py')]
    t=time.monotonic();rec=[]
    with ProcessPoolExecutor(8) as pool:
        for r in pool.map(trial,tasks):
            rec.append(r)
            if len(rec)%100==0 or len(rec)==len(tasks):
                print(len(rec),Counter(x['status'] for x in rec),round(time.monotonic()-t,2),flush=True)
                B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all raw0 W1 E2 full, others through first event, post decks free',cap=cap,seed=2199,results=rec))+'\n')
