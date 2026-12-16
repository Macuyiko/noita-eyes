import risk_screen as S
from column_orbit import *
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
V=Path(__file__)
def replay(key,event,limit,rows):
    root,p,H=key
    assert sorted(root)==sorted(p)==list(range(83)) and len(H)<=37 and 0 in H
    bad=[(h,p[0] if not h else h-1) for h in H if (p[0] if not h else h-1) in H]
    assert len(bad)<=limit
    m={};ev=[];fails={}
    for k,row in rows.items():
        b=root[:]
        for i,c in enumerate(row):
            h=b.index(c)
            if h not in H:break
            m[k,i]=h
            if h==0 and k in S.R:ev.append((k,i))
            b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
        else:i=len(row)
        if k in S.R:assert i==len(row)
        else:fails[k]=i
    assert ev==[event] and all(m[u]==m[v] for u,v,d in fixed)
    assert all(len({m[u] for u in g})==1 for g in cells.values())
    return dict(bad=bad,fails=fails,used=len({h for (k,i),h in m.items() if k in S.R}))
def solve(job):
    event,limit,cap=job;k,t=event;c=S.R[k][t]
    groups=S.preliminary([event],0)
    lower=max(len(a) for pos,hh,a in groups)
    r=dict(event=event,limit=limit,lower=lower)
    if lower>limit:return dict(r,status='lower')
    with Cadical195() as s:
        top=166
        def var():
            nonlocal top
            top+=1
            return top
        def atmost(xs,n):
            nonlocal top
            if len(xs)<=n:return
            f=CardEnc.atmost(xs,n,top_id=top,encoding=EncType.seqcounter if n==1 else EncType.cardnetwrk)
            top=f.nv;s.append_formula(f.clauses)
        H=list(range(1,84));bad=list(range(84,167))
        s.add_clause([1]);atmost(H,37);atmost(bad,limit)
        for i in range(1,83):s.add_clause([-H[i],-H[i-1],bad[i]])
        after=(k,t+1,c)
        if not any(after in pos for pos,hh,a in groups):groups.append(({after:0},[],set()))
        slots=defaultdict(list);choices=[]
        for pos,hh,adj in groups:
            opts=[]
            for shift in range(83):
                if any(((v+shift)%83==0)!=b for v,b in hh):continue
                lit=var();opts.append(lit);choices.append((lit,pos,shift))
                for v in set(v for v,b in hh):s.add_clause([-lit,H[(v+shift)%83]])
                for (l,i,x),v in pos.items():
                    j=(v+shift)%83;slots[l,i,j].append(lit)
                    if (l,i,x)==after:s.add_clause([-lit,-H[j],bad[0]])
            s.add_clause(opts);atmost(opts,1)
        for opts in slots.values():atmost(opts,1)
        s.conf_budget(cap);ans=s.solve_limited()
        r.update(status=str(ans),conflicts=s.accum_stats()['conflicts'])
        if ans:
            model=set(s.get_model());decks=[[None]*83 for _ in range(2)]
            for lit,pos,z in choices:
                if lit in model:
                    for (l,i,x),v in pos.items():
                        decks[int(i!=0)][(z+v)%83]=x
            for b in decks:
                it=iter(sorted(set(range(83))-set(b)))
                for j,v in enumerate(b):
                    if v is None:b[j]=next(it)
            root,post=decks
            p=[post.index(root[(i+t)%83]) for i in range(83)]
            key=[root,p,[i for i,h in enumerate(H) if h in model]]
            r.update(key=key,sha=sha(json.dumps(key).encode()),**replay(key,event,limit,D))
        return r
if __name__=='__main__':
    ev=[(k,i) for k,row in S.R.items() for i in range(len(row)) if S.preliminary([(k,i)],0)]
    assert not S.preliminary([],0)
    rec=[]
    with ProcessPoolExecutor(6) as ex:
        for lim in [37,4,5,6,7,8]:
            jobs=[(e,lim,30000) for e in ev if not any(r['event']==e and r['status']=='True' and len(r['bad'])<=lim for r in rec)]
            batch=list(ex.map(solve,jobs));rec.extend(batch)
            print(lim,Counter(r['status'] for r in batch),[(r['event'],len(r['bad'])) for r in batch if 'key'in r],flush=True)
            if lim<37 and any('key'in r and len(r['bad'])<=lim for r in rec):break
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,Path(S.__file__),V.with_name('late_full.py'),V.with_name('late_guard.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive full W1 E2, all 25 columns plus 47 links. Other panels probed only.',cap=30000,results=rec))+'\n')
