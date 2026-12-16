"""Cap boundary controls with scattered inputs and a known physical wheel."""
import swap_budget as b
import swap_frame as f
from hashlib import sha256
import json,random
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def test(d):
    rng=random.Random(2099+d)
    heads=rng.sample(range(83),37)
    cls=[rng.randrange(2) for _ in range(83)]
    key=rng.sample(range(83),83)
    group={(a,t):(a,t) for a,row in b.data.items() for t in range(len(row))}
    for x,y in b.base:
        l,r=group[x],group[y]
        for c in group:
            if group[c]==l:group[c]=r
    assigned={x:rng.choice(heads) for x in sorted(set(group.values()))}
    used=set()
    rows={};flags={}
    for k,row in b.data.items():
        rank=[key.index(c) for c in range(83)]
        rows[k]=[];flags[k]=[]
        for t in range(len(row)):
            h=assigned[group[k,t]]
            used.add(h)
            rows[k].append(rank.index(h));flags[k].append(cls[h])
            if cls[h]:
                a,z=rank.index(0),rank.index(d)
                rank[a],rank[z]=d,0
            rank=[(v-1)%83 for v in rank]
    assert used==set(heads)
    result=[]
    for cap in (37,36):
        for solver in (b.solve,f.solve):
            if solver==b.solve:r=solver(d,b.base,rows,10000,(key,flags),cap)
            else:r=solver(d,cap,b.base,rows,10000,(key,flags))
            assert r['status']==str(cap==37)
            result.append(r['status'])
    return dict(d=d,status=result,hash=sha256(json.dumps([key,cls,heads,rows,flags]).encode()).hexdigest())
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:out=list(ex.map(test,[2,4,8]))
    files=[P,b.src,b.P,f.P,b.prior]
    for d in (2,4,8):
        for name in [f'swap_frame_{d}_37',f'swap_budget_{d}_37_0']:
            p=P.with_name(name+'.json')
            obj=json.loads(p.read_bytes())
            assert obj['result']['status']=='False'
            for v,h in obj['hashes'].items():
                assert sha256((b.src if v=='corpus.json' else P.with_name(v)).read_bytes()).hexdigest()==h
            files.append(p)
    P.with_suffix('.json').write_text(json.dumps(dict(seed=2099,results=out,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
    print(out)
