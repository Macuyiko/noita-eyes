"""Free, safe switches, with case splits on branch sources and destinations."""
from pathlib import Path
import itertools,json,hashlib,time
from concurrent.futures import ProcessPoolExecutor
from route_safe import wt,C,D
from pysat.solvers import Cadical195
P=Path(__file__);F=P.with_name('route_scan.json')
def build(rows,d):
    formula,card=wt.build(rows,d)
    f=[];seq=[]
    for cl in formula:
        if len(cl)==3 and cl[0]<-166 and 84<=abs(cl[1])<=166:
            if cl[1]<0:
                h=-cl[1]-84
                if h==0:seq.append(cl[2])
                if h in (0,d):
                    f.extend(([cl[0],cl[2],-1-((h-1)%83)],[cl[0],-cl[2],-1-((d-h-1)%83)]))
        else:f.append(cl)
    assert len(seq)==sum(map(len,rows))
    # Restrict long deterministic beginnings, including all times up to the first fork.
    for c in range(83):
        T={t for row in rows for t,x in enumerate(row) if x==c}
        for h in range(83):
            if any(t+1 in T and t<(h-d if h>=d else h) for t in T):f.append([-card(h,c)])
    return f,card,seq
def cases(d):
    indices=[0,d,82,d-1]
    out=[]
    for m in itertools.product((0,1),repeat=4):
        if any(m[:2]) and all(m[2:]):continue
        if d==2 and m[0] and m[3]:continue
        out.append([(h+1)*(2*b-1) for h,b in zip(indices,m)])
    return out
def solve(job):
    start,d,plant=job
    rows=[row[start:] for row in D.values()]
    if plant:
        entry=next(e for e in json.loads(F.read_bytes())['results'] if e['job']==[start,d,True])
        deck,H,bits=entry['key']
        # Reconstruct the positive generator using independent reads with the saved safe switches.
        it=iter(bits)
        for row in rows:
            st=deck[:]
            for i in range(len(row)):
                b=next(it)
                safe=[h for h in H if ((d-h if b and h in (0,d) else h)-1)%83 not in H]
                h=safe[row[i]%len(safe)]
                row[i]=st[h]
                if b:st[0],st[d]=st[d],st[0]
                st=st[1:]+st[:1]
    f,card,seq=build(rows,d);out=[];masks=cases(d)
    if plant:
        masks=[m for m in masks if all((abs(x)-1 in H)==(x>0) for x in m)]
        assert len(masks)==1
        for h,c in enumerate(deck):f.extend(([card(h,c)],[h+1 if h in H else -1-h]))
        for x,b in zip(seq,bits):f.append([x if b else -x])
    with Cadical195(bootstrap_with=f) as s:
        for mask in masks:
            before=s.accum_stats()['conflicts']
            s.conf_budget(70000);ans=s.solve_limited(assumptions=mask)
            result=dict(mask=mask,status=str(ans),conflicts=s.accum_stats()['conflicts']-before)
            if plant:assert ans
            if ans:
                model=set(s.get_model())
                key=[next(c for c in range(83) if card(i,c) in model) for i in range(83)]
                assert sorted(key)==list(range(83))
                R={i for i in range(83) if i+1 in model}
                switches=[int(t in model) for t in seq];it=iter(switches)
                for row in rows:
                    st=key[:]
                    for c in row:
                        assert st.index(c) in R
                        if next(it):st[0],st[d]=st[d],st[0]
                        st=st[1:]+st[:1]
                        assert st.index(c) not in R
                result.update(key=[key,sorted(R),switches])
                result['keysha']=hashlib.sha256(json.dumps(result['key']).encode()).hexdigest()
            out.append(result)
            if not plant and ans!=False:print(job,mask,ans,flush=True)
    if not plant:print('done',job,sum(a['status']=='False' for a in out),len(out),flush=True)
    return dict(job=job,results=out)
if __name__=='__main__':
    with ProcessPoolExecutor(16) as pool:
        out=list(pool.map(solve,[(s,d,p) for p in (True,False) for d in range(2,10) for s in (0,1)]))
    inputs=[P,C,F,P.with_name('route_safe.py'),Path(wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},coordinates='all nine raw start 0/1 to end',cap=70000,results=out))+'\n')
