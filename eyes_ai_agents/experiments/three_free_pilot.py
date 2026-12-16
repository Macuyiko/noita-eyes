"""Free read mask. Necessary root domains via guarded reach sets per label."""
from three41sat import *
from three41 import geometries
from itertools import accumulate
F=Path(__file__)
def scan(job):
    g,idx,rs,plant=job
    a,b=expand(*g)
    days=[set() for _ in range(83)]
    for row in rs:
        for t,c in enumerate(row):days[c].add(t)
    dom=[0]*83
    guards=[[-1-i,-1-a[i],-1-b[i]] for i in range(83)]
    for h in range(83):
        reach={h};ls=[]
        for _ in range(max(map(len,rs))):
            ls.append([1+x for x in reach])
            reach={m[x] for m in (a,b) for x in reach}
        for c,ts in enumerate(days):
            with Cadical195(bootstrap_with=guards+[ls[t] for t in ts]) as s:
                if s.solve():dom[c]|=1<<h
    with Cadical195() as s:
        rt=build(s,rs,g,[dom])
        pins=[]
        if plant:
            deck,H,flags=plant
            pins=[rt[i,c] for i,c in enumerate(deck)]
            pins.extend(i+1 if i in H else -1-i for i in range(83))
            pins.extend(84+i if f else -84-i for i,f in enumerate(flags))
        s.conf_budget(5000)
        ok=s.solve_limited(assumptions=pins)
        result=dict(case=idx,g=g,status=str(ok),stats=s.accum_stats(),domains=sum(h.bit_count() for h in dom))
        if ok:
            model=set(s.get_model())
            deck=[next(c for c in range(83) if rt.get((h,c)) in model) for h in range(83)]
            H=[h for h in range(83) if h+1 in model]
            flags=[h+84 in model for h in range(83)]
            assert all((a,b)[flags[h]][h] not in H for h in H)
            for row in rs:
                state=deck[:]
                for c in row:
                    h=state.index(c); assert h in H
                    prev=state[:]
                    for x,y in enumerate((a,b)[flags[h]]):state[y]=prev[x]
            result['key']=deck,H,flags
            result['key_hash']=hashlib.sha256(bytes(deck+[255]+H+[255]+flags)).hexdigest()
        if plant:assert ok
    return result
def main():
    rng=random.Random(2124)
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=F.with_name('three41.json')
    order=json.loads(old.read_bytes())['order']
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    jobs=[]
    for g in [g for g in geometries(83) if g[1]==(2,0,1)][::110]:
        a,b=expand(*g)
        for i in range(4):
            rs=[r[i%2:] for r in (rows if i<2 else ctrl)]
            jobs.append((g,i,rs,None))
            if i>=2:continue
            H=sorted(rng.sample(list(range(1,82,2)),37))
            flags=[rng.choice([k for k,m in enumerate((a,b)) if m[x] not in H]) if x in H else 0 for x in range(83)]
            deck=rng.sample(range(83),83)
            fake=[];trie={}
            for r in rs:
                st=deck[:];out=[];key=()
                for c in r:
                    key=key+(c,)
                    h=trie.setdefault(key,rng.choice(H))
                    out.append(st[h]);orig=st[:]
                    for u,v in enumerate((a,b)[flags[h]]):st[v]=orig[u]
                fake.append(out)
            jobs.append((g,4+i,fake,(deck,H,flags)))
    result=[]
    with ProcessPoolExecutor(4) as pool:
        for rec in pool.map(scan,jobs):
            print(rec['g'][2],rec['case'],rec['status'],rec['stats']['conflicts'],flush=True)
            result.append(rec)
    F.with_suffix('.json').write_text(json.dumps(dict(seed=2124,cap=5000,coordinates='raw0,raw1,control0,control1,pinned37 raw0,pinned37 raw1. Full nine, zero-based header inclusive exposed',order=order,results=result,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (C,F,P,old,F.with_name('seeded_row_pair_classes.py'),F.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()
