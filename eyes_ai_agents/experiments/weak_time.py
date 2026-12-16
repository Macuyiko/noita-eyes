import packet_times as T
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
V=Path(__file__)
T.L.cells={}
T.F.eq=[(u,v) for u,v,d in fixed]
def replay(r):
    a,p,H=r['key']
    assert sha(json.dumps(r['key']).encode())==r['sha']
    assert sorted(a)==sorted(p)==list(range(83)) and len(H)<=37 and 0 in H and all((p[0] if not h else h-1) not in H for h in H)
    M={};tr=[];fail={}
    for k,row in D.items():
        b=a.copy()
        for i,c in enumerate(row):
            h=b.index(c)
            if h not in H:break
            M[k,i]=h
            if h==0 and k in T.L.R:tr.append([k,i])
            b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
        else:i=len(row)
        if k in T.L.R:assert i==len(row)
        else:fail[k]=i
    assert sorted(tr)==sorted(r['events'])
    assert all(M[u]==M[v] for u,v,d in fixed)
    return dict(fail=fail,columns=[i for i,g in cells.items() if len({M[u] for u in g})==1])
def trial(events):
    if not T.L.preliminary(events,0):return dict(events=events,status='local')
    if max(min(t for l,t in events if l==k) for k,_ in events)<83:
        r=T.trial(events)
    else:
        F=T.F;old=F.src[0];x=T.deepcopy(old)
        ev=x['job'][1]=list(map(list,events))
        deck=x['key'][0];locked=set()
        for k,t in ev:
            c=D[k][t];i=t%83;j=deck.index(c)
            deck[i],deck[j]=deck[j],deck[i];locked.add(c)
        if any(deck[t%83]!=D[k][t] for k,t in ev):return dict(events=events,status='root collision')
        F.src[0]=x
        try:
            s,ask=F.build(0,set(range(83))-locked)
            r=ask({},cap=10000);r.update(events=ev,stats=s.accum_stats());s.delete()
        finally:F.src[0]=old
    if 'key' in r:r.update(replay(r))
    return r
if __name__=='__main__':
    early=[(k,i) for k in T.L.R for i in [0,25,26,27]]
    late=[('W1',i) for i in [*range(59,69),*range(89,99)]]
    jobs=[tuple(sorted([x,y])) for x in early for y in late]
    jobs+=[(('E2',67),('W1',25),y) for y in late]
    with ProcessPoolExecutor(6) as ex:
        rec=[]
        for i,r in enumerate(ex.map(trial,jobs)):
            rec.append(r)
            if i%40==39:print(i+1,Counter(x['status'] for x in rec),flush=True)
    for n in (2,3):print(n,Counter(r['status'] for r in rec if len(r['events'])==n))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,T.V,T.F.J,Path(T.F.__file__),V.with_name('late_common.py'),V.with_name('late_full.py'),V.with_name('late_guard.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full, 47 weak only',cap=10000,results=rec))+'\n')
