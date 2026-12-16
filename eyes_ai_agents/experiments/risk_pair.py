import risk_pair_model as F
import risk_screen as S
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__)
def trial(ev):
    x=F.src[0];old=deepcopy(x)
    try:
        x['job'][1]=list(map(list,ev))
        deck=x['key'][0];locked=set()
        assert {k for k,i in ev}==set(S.R)
        for k,t in ev:
            c=D[k][t];i=t%83;j=deck.index(c)
            deck[j],deck[i]=deck[i],deck[j];locked.add(c)
        if any(deck[t%83]!=D[k][t] for k,t in ev):return dict(events=ev,status='root collision')
        s,ask=F.build(0,set(range(83))-locked)
        r=ask({},cap=30000);r.update(events=ev,stats=s.accum_stats());s.delete()
        if 'key'in r:
            root,p,H=r['key'];M={};tr=[];fail={}
            for k,row in D.items():
                b=root[:]
                for i,c in enumerate(row):
                    h=b.index(c)
                    if h not in H:break
                    M[k,i]=h
                    if h==0 and k in S.R:tr.append((k,i))
                    b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
                else:i=len(row)
                if k in S.R:assert i==len(row)
                else:fail[k]=i
            assert sorted(tr)==sorted(ev)
            assert all(M[u]==M[v] for u,v,d in fixed)
            assert all(len({M[x] for x in g})==1 for g in cells.values())
            pairs=[(i,p[0] if not i else i-1) for i in H if (p[0] if not i else i-1) in H]
            assert len(pairs)==1
            r.update(fail=fail,pairs=pairs,ends=[[u for u,h in M.items() if h==v and u[0] in S.R] for v in pairs[0]])
        return r
    finally:F.src[0]=old
if __name__=='__main__':
    jobs=[];pool=Counter()
    for e in itertools.combinations([(k,i) for k,r in S.R.items() for i in range(len(r))],2):
        g=S.preliminary(e,0)
        if not g:pool['local']+=1;continue
        low=max(len(a) for p,h,a in g);pool[str(low)]+=1
        if low<=1:jobs.append(e)
    print(pool,flush=True)
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(trial,jobs))
    print(Counter(r['status'] for r in rec))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,Path(S.__file__),F.P,F.J,V.with_name('late_full.py'),V.with_name('late_guard.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive full W1 E2, all 25 columns plus 47 links. Other panels probed only.',pool=pool,cap=30000,results=rec))+'\n')
