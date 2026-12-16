from lag_dense import *
from math import comb
file=Path(__file__)
def controls(h,seed):
    rng=random.Random(seed)
    hit='E2' if 2 in h else 'W1'
    skip='W1' if hit=='E2' else 'E2'
    step=3 if skip=='W1' else 2
    p=rng.choice([u for u in h if u and (u+step)%83 in h])
    deck=rng.sample(range(83),83)
    a={};rows={};prefix=[rng.choice(h)for _ in range(23)]+[p]
    for k in D:
        d=deck[:];out=[None]
        tape=[rng.choice(h)for _ in range(39)]
        if k in (hit,skip,'E1'):tape[:24]=prefix
        if k==hit:tape[24]=0;tape[24+(5-step)]=5-step
        if k==skip:tape[24]=h[5] if p!=h[5] else h[4];tape[24+step]=(p+step)%83
        if k=='E1':tape[24]=h[6]
        for t,u in enumerate(tape,1):
            a[k,t]=u;out.append(d[u])
            if t>1 and u==0 and t%3!=0:
                v=tape[t-2];d[v],d[u]=d[u],d[v]
            d=d[-1:]+d[:-1]
        rows[k]=out
    assert rows['E2'][27]==rows['W1'][28] and rows['E2'][27]not in (rows['E2'][25],rows['W1'][25])
    solver,H=encode(control=(rows,deck,a))
    solver.conf_budget(10000)
    assert solver.solve_limited(assumptions=[-e for i,e in enumerate(H)if i not in h])is True
    solver.delete()
def main():
    src=file.with_name('lag_dense_run.jsonl')
    layouts_seen=set()
    for line in src.read_text().splitlines():
        h,q=json.loads(line)
        assert q=='False' and h[0]==0 and len(h)in (40,41)
        assert all(b-a in (2,3)for a,b in zip(h,h[1:]+[83]))
        layouts_seen.add(tuple(h))
    assert len(layouts_seen)==comb(40,3)+41==9921
    stats={}
    for k in range(1,42):
        counts={o:comb(k,o)*comb(k-1+(83-2*k-o)//2,k-1)for o in range(1,min(k,83-2*k)+1,2)}
        assert sum(counts.values())==comb(82-k,k-1)
        stats[k]=[sum(v for o,v in counts.items()if o<=3),sum(counts.values())]
    print(stats[37])
    rng=random.Random(2239)
    n=0
    for k in (40,41):
        for d in (2,3):
            sets=sorted(h for h in layouts_seen if len(h)==k and h[1]==d)
            for h in rng.sample(sets,min(4,len(sets))):
                controls(h,2239+n);n+=1
    files=[file,src,C]+[file.with_name(x+'.py')for x in ['lag_dense','lag_dense_run','lag_sparse','lag_sparse_pair','branch_phase','branch_min']]
    out=dict(coordinates='raw zero-based header-inclusive [1,40)',excluded=len(layouts_seen),covered_total=stats,controls=n,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})
    file.with_suffix('.json').write_text(json.dumps(out,indent=2))
    print(n)
if __name__=='__main__':main()


