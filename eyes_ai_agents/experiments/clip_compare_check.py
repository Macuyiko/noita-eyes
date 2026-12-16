"""Audit N2143 fits and the conditional turn constraints."""
from clip_compare import *
path=Path(__file__).with_name('clip_compare')
log=json.loads(path.with_suffix('.json').read_bytes())
assert log['corpus']==sha(C.read_bytes()) and log['script']==sha(path.with_suffix('.py').read_bytes())
assert log['dependency']==sha(Path(cs.__file__).read_bytes())
rows=log['rows']
assert [r['permutation'] for r in rows]==list(inputs())
assert len(set(tuple(p) for p in inputs()))==25
print(Counter(r['status'] for r in rows[1:]))
for j,r in enumerate(rows):
    p=r['permutation']
    for k in ('E4','E5'):cs.D[k]=[p[x] for x in base[k][:43]]
    if 'circle' not in r:
        if r['status']=='INFEASIBLE':
            edges=set()
            for (x,y,n),ee in zip(cases,edits):
                for i in range(1,n):
                    u,v=cs.D[x][i],cs.D[y][i]
                    if u!=v and i not in ee:edges.add(tuple(sorted((u,v))))
            assert Counter(x for edge in edges for x in edge)[63]>2
        continue
    assert sha(json.dumps([r['circle'],r['table']]).encode())==r['key_sha']
    out={};used=set()
    for (x,y,n),ee in zip(cases,edits):
        a,b=[replay(r,cs.D[k][:n]) for k in (x,y)]
        used.update(a+b)
        assert all(r['table'][l]==r['table'][v] for l,v in zip(a,b))
        assert [i for i,(l,v) in enumerate(zip(a,b),1) if l!=v]==ee
        for i in range(1,n-1):
            if i in ee or cs.D[x][i]==cs.D[y][i]:continue
            h=a[i-1]
            assert (r['table'][h]==h+1)==(cs.D[x][i+1]!=cs.D[y][i+1])
            out[x,i]=h
    assert len(used)==r['head_count']
    assert {out['E1',27],out['E1',35],out['E4',23]}<={15,66}
print("All stored positive keys replayed")
