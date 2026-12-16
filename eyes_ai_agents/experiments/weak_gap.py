from seed_links import *
from concurrent.futures import ProcessPoolExecutor
Z=Path(__file__)
eq=[(u,v) for u,v,d in fixed]
testpairs=[(u,v) for i in optional for u,v in itertools.combinations(cells[i],2) if (u,v) not in eq and (v,u) not in eq]
def replay(key,a,b):
    deck,p,H=key
    assert sorted(deck)==sorted(p)==list(range(83)) and len(H)<=37 and 0 in H
    assert sum((h-1 if h else p[0]) in H for h in H)==1
    M={}
    for k,t in [('W1',a),('E2',b)]:
        row=deck[:]
        for j,c in enumerate(D[k]):
            h=M[k,j]=row.index(c)
            assert h in H and (h==0)==(t==j)
            row=row[1:]+row[:1] if h else [row[p.index(x)] for x in range(83)]
    assert all(M[u]==M[v] for u,v in eq)
    return [i for i,(u,v) in enumerate(testpairs) if M[u]==M[v]]
def trial(ab):
    import risk_pair_model as F
    from copy import deepcopy
    a,b=ab
    F.eq=eq
    old=deepcopy(F.src[0])
    try:
        job=F.src[0];ev=job['job'][1]=[['W1',a],['E2',b]]
        deck=job['key'][0];locked=set()
        for k,t in ev:
            c=D[k][t];i=deck.index(c)
            deck[t],deck[i]=deck[i],deck[t];locked.add(c)
        if len(locked)<2:return dict(ab=ab,status='collision')
        s,ask=F.build(0,set(range(83))-locked)
        r=ask({},cap=10000);s.delete()
        if 'key' in r:r['kept']=replay(r['key'],a,b)
        return dict(ab=ab,**r)
    finally:F.src[0]=old
ablist=list(itertools.product(range(57,62),range(62,72)))
if __name__=='__main__':
    for j in jobs:assert len(replay(j['key'],*[t for k,t in j['events']]))==len(testpairs)
    with ProcessPoolExecutor(8) as pool:r=list(pool.map(trial,ablist))
    files=[Z,C,V,J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'),V.with_name('risk_pair_model.py'),V.with_name('late_verify.json')]
    print(len(testpairs),Counter(x['status'] for x in r))
    print(set.intersection(*(set(x['kept']) for x in r if 'key' in x)))
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='W1 E2 raw0 full, 47 links, one double pair, K<=37',pairs=testpairs,results=r))+'\n')
