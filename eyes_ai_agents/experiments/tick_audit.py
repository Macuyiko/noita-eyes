from tick_swap import *
import tick_tree as T
import tick_island as I
from one_double_cycle_matching import check
from itertools import product
B=Path(__file__);folder=Z.parent/'faro_mirrors'
def census():
    possible={};triples={}
    for start in range(2):
        sizes=[m for m in range(1,84) if check(m,start)['possible']]
        assert sizes==[1,3]
        possible[start]=sizes
        rows=[r[start:]for r in D.values()]
        triples[start]=list(product(*I.allowed(rows,3)))
        assert len(triples[start])==12
        for tr in triples[start]:
            assert len(set(tr))==3 and 17 in tr and 48 not in tr
            assert len({(tr.index(c)+t)%3 for row in rows for t,c in enumerate(row) if c in tr})==2
        assert D['W1'][42]==48 and D['W1'][72]==17 and (('W1',42),('W1',72)) in T.eq
        assert set(sum(rows,[]))==set(range(83))
    return dict(possible=possible,triples=triples)
def control(job):
    # Shared 24-cell body despite both header update classes being exercised.
    d,n=job
    rng=random.Random(2203000+100*n+d)
    root=rng.sample(range(83),83)
    H=sorted((set(range(1,82,2))-{d})|({82} if n==82 else set()))
    K=set(rng.sample(H,len(H)//2))
    if n==83 and d==1:H.append(82)
    cols=list(D)
    inputs={(k,i):[rng.choice(H)] for k,r in D.items()for i in range(len(r))}
    for u,w in T.eq:
        old=inputs[w]
        for z in inputs:
            if inputs[z] is old:inputs[z]=inputs[u]
    heads=rng.sample(H,len(cols))
    assert K.intersection(heads) and set(heads)-K
    rows=[]
    for k,h in zip(cols,heads):
        state=root[:];out=[]
        for i in range(len(D[k])):
            if not i:x=h
            elif i<=24 and rows:x=state.index(rows[0][i])
            else:x=inputs[k,i][0]
            assert x in H
            out.append(state[x])
            if x in K:state[0],state[d]=state[d],state[0]
            state=state[1:n]+state[:1]+state[n:]
            if not rows and i<24:
                # The two header choices differ only on labels root[0],root[d].
                inputs[k,i+1][0]=next(y for y in rng.sample(H,len(H)) if state[y] not in (root[0],root[d]))
        rows.append(out)
    assert len({tuple(row[1:25]) for row in rows})==1
    if n==83:
        old=T.ctrl_data
        T.ctrl_data=lambda *_:(rows,root,set(H),K)
        try:assert T.run((d,0,5000,True))['status']=='True'
        finally:T.ctrl_data=old
    else:assert I.solve(rows,1,d,0,(root,H,K))['status']=='SAT'
    return [n,d,sha(json.dumps([rows,root,H,sorted(K)]).encode())]
if __name__=='__main__':
    if len(sys.argv)==1:
        with ProcessPoolExecutor(3) as pool:
            ctrl=list(pool.map(control,product([1,4,8,21,41],[82,83])))
        info=census()
        print(info['possible'])
        B.with_name('tick_audit_controls.json').write_text(json.dumps(dict(**info,controls=ctrl,coordinates='raw0 generated header forks, raw0 and raw1 all nine cycle census',hashes={p.name:sha(p.read_bytes()) for p in [source,B,Z,T.B,I.B,folder/'one_double_cycle_matching.py']}))+'\n')
    else:
        inputs=[Z.with_name(p+'.json')for p in ['tick_swap','tick_tree','tick_link','tick_tree_more','tick_island','tick_audit_controls']]+sorted(Z.parent.glob('tick_retry_*.json'))
        cases={'solo':set(),'whole':set(),'fixed':set()};pos=Counter()
        for p in inputs:
            data=json.loads(p.read_bytes())
            for f,h in data['hashes'].items():
                assert any(q.exists() and sha(q.read_bytes())==h for q in [Z.parent/f,folder/f,source.parent/f]),f
            if 'results' not in data:continue
            category={'tick_swap':'solo','tick_island':'fixed'}.get(p.stem,'whole')
            for x in data['results']:
                if x['control']:
                    assert x['status'] in ['True','SAT'];pos[p.name]+=1
                elif x['status'] in ['False','UNSAT']:cases[category].add((x['start'],x['d']))
                else:assert x['status'] in ['UNKNOWN','None']
        for k,r in cases.items():
            missing=set(product(range(2),range(1,83 if k=='solo' else 42)))-r
            print(k,len(r),missing)
            assert not missing
        print(pos)
        B.with_suffix('.json').write_text(json.dumps(dict(hashes={p.name:sha(p.read_bytes()) for p in inputs+[B]},coordinates='raw0 and raw1, all full to end',cases={k:sorted(v)for k,v in cases.items()},controls=pos))+'\n')
