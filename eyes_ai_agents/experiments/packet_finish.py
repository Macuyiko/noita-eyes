from column_orbit import *
V=Path(__file__);J=V.with_name('packet_weak.json')
data=json.loads(J.read_bytes())
def check(p):
    assert sorted(p)==list(range(83))
    loc={};occ={c:[] for c in p};R={c:set(p) for c in p}
    for k,end in data['ends'].items():
        z=list(range(83))
        for t,c in enumerate(D[k][:end]):
            loc[k,t]=z;occ[c].append(z)
            if t in data['triggers'][k]:
                R[c]&={z.index(0)}
                z=[p[x] for x in z]
            else:
                R[c].discard(z.index(0))
                z=[(x-1)%83 for x in z]
    def guard(H):return len(H)<=37 and p[0] not in H and all(h==0 or h-1 not in H for h in H)
    for it in range(100):
        size=sum(map(len,R.values()))
        for a,b,d in fixed:
            for u,v in [(a,b),(b,a)]:
                heads={loc[v][r] for r in R[get(v)]}
                R[get(u)]={r for r in R[get(u)] if loc[u][r] in heads}
        root={c:next(iter(z)) for c,z in R.items() if len(z)==1}
        H={0}|{z[r] for c,r in root.items() for z in occ[c]}
        for c in R:
            if c not in root:R[c]-=set(root.values())
            R[c]={r for r in R[c] if guard(H|{z[r] for z in occ[c]})}
        empty=[c for c in R if not R[c]]
        if empty or size==sum(map(len,R.values())):return dict(round=it,root=root,H=sorted(H),empty=empty)
res=[check(p) for p in data['survivors']]
for r in res:print(r['round'],len(r['root']),r['empty'])
V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='same raw zero-based positions as packet_weak.json',results=res))+'\n')
K=V.with_name('late_verify.json')
for x in json.loads(K.read_bytes())['results'][-3:]:
    assert not check(x['key'][1])['empty']
print('3 controls passed')
