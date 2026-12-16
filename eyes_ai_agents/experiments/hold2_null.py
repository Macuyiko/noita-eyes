import hold2_edit as h
from hold2_edit import *
from concurrent.futures import ProcessPoolExecutor
src=Path(__file__)
real=D
def mask(rows,a,b,l,r):
    return [i for i in range(l,r)if rows[a][i]!=rows[b][i]]
def generate(m,seed):
    rng=random.Random(seed)
    rows=real.copy()
    for a,b,l,r in windows:
        diff=mask(real,a,b,l,r)
        eq=[i for i in range(l,r)if i not in diff]
        while True:
            for k in (a,b):
                rows[k]=real[k][:]
                for i,j in zip(diff,rng.sample(diff,len(diff))):rows[k][i]=real[k][j]
            if m==2:
                for i,j in zip(eq,rng.sample(eq,len(eq))):
                    for k in (a,b):rows[k][i]=real[k][j]
            if mask(rows,a,b,l,r)==diff and all(rows[k][i-1]!=rows[k][i]for k in (a,b)for i in range(l,r+1)):break
        for k in (a,b):
            assert rows[k][:l]==real[k][:l] and rows[k][r:]==real[k][r:] and sorted(rows[k])==sorted(real[k])
    return rows
def trial(case):
    m,i=case;seed=2256000+1000*m+i
    rows=generate(m,seed) if m else real
    h.D=rows;h.T=trace(rows)
    out=dict(m=m,i=i,seed=seed,sha=digest(json.dumps(rows).encode()))
    floors={}
    for n in (2,41,82):
        floors[n]=[best(paths(*w,h.T,'free',n))for w in windows]
    out['floors']=floors
    if all(u>4 or v>8 for u,v in floors.values()):
        return dict(out,status='excluded')
    rng=random.Random(22551)
    pools={}
    for n,(x,y) in floors.items():
        if x>4 or y>8:continue
        dps=[paths(*w,h.T,'free',n)for w in windows]
        for dp,w in zip(dps,windows):
            silent(dp,*w)
            # h.sample starts from zero terminal difference. Discard if not optimal there.
        if all(dp[-1][0][0]==best(dp) for dp in dps):pools[n]=dps
    for z in range(256):
        rot=(17,19) if z<32 else rng.choice(pairs+[(1,42),(0,41)])
        n=82//math.gcd(82,rot[1]-rot[0])
        if n not in pools:continue
        w=place(rng,'free',rot,pools[n])
        if not w or len(set(w['shifts'].values()))!=2:continue
        assert sorted(w['deck'])==list(range(83)) and len(w['shifts'])<=37
        costs=[]
        for a,b,l,r in windows:
            for k in (a,b):
                deck=w['deck'][:];p=0;v=[]
                for x in w['tapes'][k]:
                    j=(x+p)%82;v.append(deck[j]);p=(p+w['shifts'][x])%82
                    deck[j],deck[-1]=deck[-1],deck[j]
                assert v==rows[k][1:r]
            costs.append(sum(u!=v for u,v in zip(w['tapes'][a],w['tapes'][b])))
        assert costs==floors[n] and costs[0]<=4 and costs[1]<=8
        w['key_sha256']=digest(bytes(w['deck']+[w['shifts'].get(j,255)for j in range(82)]))
        return dict(out,status='fit',costs=costs,w=w,attempt=z+1)
    return dict(out,status='unknown')
if __name__=='__main__':
    tests=[control(225500+i,p) for i,p in enumerate(pairs+[(1,42),(0,41)])]
    target=trial((0,0));assert target['status']=='fit';print(target['costs'],target['attempt'],flush=True)
    jobs=[(m,i)for i in range(500)for m in (1,2)]
    with ProcessPoolExecutor(max_workers=6)as ex,src.with_suffix('.jsonl').open('w')as stream:
        print(json.dumps(target),file=stream,flush=True)
        for t,r in enumerate(ex.map(trial,jobs),1):
            print(json.dumps(r),file=stream,flush=True)
            if t%100==0:print(t,flush=True)
    paths0=[src,C,file]+[src.with_name(v+'.py')for v in ['hold2_edit','hold2_walk','branch_min','branch_phase','hold_class']]+[src.with_suffix('.jsonl'),src.with_name('hold2_pack.json')]
    src.with_suffix('.json').write_text(json.dumps(dict(controls=tests,scope='raw zero-based header-inclusive [1,50) and [1,43), exposed, reset raw1',hashes={v.name:digest(v.read_bytes())for v in paths0}),indent=2))
