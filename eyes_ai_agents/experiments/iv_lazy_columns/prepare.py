import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_native_cardinality';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def source(lengths,seed,n=83,cap=30):
    rng=random.Random(seed);C=list(range(n));rng.shuffle(C);R=list(range(n-1));rng.shuffle(R);S=sorted(rng.sample(range(n-1),cap));rows=[];selected=[]
    for N in lengths:
        h=rng.randrange(n);ss=[rng.choice(S) for _ in range(N-1)];D=C[:];p=D.index(h);D[0],D[p]=D[p],D[0];raw=[h]
        for s in ss:
            raw.append(D[s+1]);D[0],D[s+1]=D[s+1],D[0];old=D[1:]
            for j,k in enumerate(R):D[k+1]=old[j]
        rows.append(raw);selected.append(ss)
    u=C[0];G=list(range(n))
    for j,x in enumerate(C[1:]):G[x]=C[R[j]+1]
    return dict(seed=seed,C=C,R=R,S=S,rows=rows,selected=selected,u=u,G=G,A=sorted(C[s+1] for s in S),key_sha256=digest([C,R,S]))
def main():
    assert not (P/'inputs.json').exists();proof=json.loads((P/'proof_audit.json').read_text());assert proof['status']=='PASS_INDEPENDENT_WHOLE_COLUMN_HALL_FIXTURES' and proof['proof_sha256']==sha(P/'proof.json');assert (P/'process.py').read_bytes()==(OLD/'process.py').read_bytes();previous=json.loads((OLD/'inputs.json').read_text());runtime=previous['runtime']
    for p,h in runtime.items():assert sha(Path(p))==h
    corpus=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(corpus['full'][n]) for n in corpus['names']];assert sum(lengths)==1036;sources=[source(lengths,205001),source(lengths,205002)];views=[]
    for i,s in enumerate(sources):
        views.append(dict(name=f'source{i}',rows=s['rows']));pi=list(range(83));random.Random(205101+i).shuffle(pi);views.append(dict(name=f'source{i}_global',rows=[[pi[x] for x in row] for row in s['rows']],pi=pi))
    rng=random.Random(205800);booleans=[[[v if rng.randrange(2) else -v for v in rng.sample(range(1,7),3)] for _ in range(12)] for i in range(64)];rng=random.Random(205700);cards=[]
    for i in range(128):
        n=1+i%8;cards.append(dict(lits=[j+1 if rng.randrange(2) else -(j+1) for j in range(n)],bound=i%(n+1),bits=[bool(rng.randrange(2)) for _ in range(n)]))
    rng=random.Random(205900);tiny=[]
    for i in range(32):
        cap=1+i%2
        if i<16:rows=source([7,7],205900+i,4,cap)['rows']
        else:
            rows=[]
            for _ in range(2):
                raw=[rng.randrange(4)]
                for _ in range(6):raw.append(rng.choice([x for x in range(4) if x!=raw[-1]]))
                rows.append(raw)
        tiny.append(dict(mode='cipher',name=f'tiny{i}',n=4,cap=cap,rows=rows))
    jobs=dict(zero=dict(mode='spin'),spin=dict(mode='spin'),php=dict(mode='php'),batch=dict(mode='batch',booleans=booleans,cards=cards,tiny=tiny))
    for v in views:jobs[v['name']]=dict(mode='cipher',name=v['name'],n=83,cap=30,rows=[r[:2*len(r)//3] for r in v['rows']])
    (P/'jobs').mkdir(exist_ok=True);files={}
    for name,job in jobs.items():
        path=P/'jobs'/(name+'.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');files[name]=dict(path=str(path.relative_to(P)).replace('\\','/'),sha256=sha(path))
    bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'model.py',P/'edges.py',P/'proof.py',P/'proof.json',P/'check_proof.py',P/'proof_audit.json',P/'worker.py',P/'process.py',P/'prepare.py',P/'run.py',P/'validation.py',OLD/'process.py',P.parent/'iv_lazy_hall/check.py',P.parent/'iv_lazy_hall/audit.json',P.parent/'iv_lazy_hall/proof_audit.json',P.parent/'iv_lazy_fair/check.py',P.parent/'iv_lazy_fair/audit.json')};(P/'inputs.json').write_text(json.dumps(dict(sources=sources,views=views,jobs=files,runtime=runtime,bindings=bindings),indent=2)+'\n');print('Frozen N205 fresh source jobs; no truth in fitter payloads.')
if __name__=='__main__':main()
