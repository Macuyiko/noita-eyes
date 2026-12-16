"""Compare seven-change fits after reassigning cross-pair identities."""
import clip_stutter as cs
from clip_stutter import cases,sha,replay,fit,C,Path,random,json
from collections import Counter
base=json.loads(C.read_bytes())['full']
edits=[[25,33],[21,28,32,36,41]]
def inputs():
    rng=random.Random(2143)
    a,b,c,d=[base[k][:n] for x,y,n in cases for k in (x,y)]
    counts=Counter(c+d)
    buckets=[[x for x in sorted(counts) if counts[x]==f and x not in (27,33,66,5)] for f in sorted(set(counts.values()))]
    yield list(range(83))
    for _ in range(24):
        while True:
            p=list(range(83))
            for g in buckets:
                for x,y in zip(g,rng.sample(g,len(g))):p[x]=y
            if all((x==y)==(x==p[y]) for u in (a,b) for v in (c,d) for x,y in zip(u,v)):break
        assert Counter(p[x] for x in c+d)==counts
        yield p
def run(p):
    for k in ('E4','E5'):cs.D[k]=[p[x] for x in base[k][:43]]
    tasks=[(case,[tuple(e)]) for case,e in zip(cases,edits)]
    r=fit(tasks,6,True,1,{})
    if 'circle' in r:
        used=set()
        for (x,y,n),e in zip(cases,edits):
            a,b=[replay(r,cs.D[k][:n]) for k in (x,y)]
            assert [i for i,(l,v) in enumerate(zip(a,b),1) if l!=v]==e
            assert all(r['table'][l]==r['table'][v] for l,v in zip(a,b))
            used.update(a+b)
        r['head_count']=len(used)
        r['key_sha']=sha(json.dumps([r['circle'],r['table']]).encode())
    return dict(permutation=p,**r)
if __name__=='__main__':
    path=Path(__file__)
    log=dict(corpus=sha(C.read_bytes()),script=sha(path.read_bytes()),dependency=sha(Path(cs.__file__).read_bytes()),coordinates='raw zero-based incl header, E1/W1 [1,50), E4/E5 [1,43), first row real',edits=edits,rows=[])
    for i,p in enumerate(inputs()):
        r=run(p)
        print(i,r['status'],round(r['elapsed'],2),r.get('head_count'),flush=True)
        log['rows'].append(r)
        path.with_suffix('.json').write_text(json.dumps(log))
