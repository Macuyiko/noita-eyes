from weak_one import *
V=Path(__file__);J=V.with_name('weak_one.json')
def run3(job):
    omit,ev,j=job
    G={i:[x for b,x in enumerate(g) if i!=omit or b!=j] for i,g in cells.items()}
    T.L.cells=G
    r=dict(events=ev,omit=omit,j=j,status='local')
    if not T.L.preliminary(ev,0):return r
    T.F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in G.values() for x in g[1:]]
    r.update(T.trial(ev))
    if 'key'in r:
        r.update(replay(r));assert set(cells)-{omit}<=set(r['columns'])
        a,p,H=r['key'];h={};decks={}
        for k in T.L.R:
            b=a.copy()
            for i,c in enumerate(D[k]):
                decks[k,i]=b
                z=h[k,i]=b.index(c)
                b=b[1:]+b[:1] if z else [b[p.index(v)] for v in range(83)]
        r['heads']=[h[x] for x in cells[omit]]
        assert len({h[x] for x in G[omit]})==1
        r['forced_if_matched']=decks[cells[omit][j]][h[G[omit][0]]]
        print(omit,j,ev,r['heads'],r['forced_if_matched'],flush=True)
    return r
if __name__=='__main__':
    todo=[(r['omit'],tuple(map(tuple,r['events'])),j) for r in json.loads(J.read_bytes())['results'] if 'key'in r for j in range(4)]
    with ProcessPoolExecutor(6) as ex:res=list(ex.map(run3,todo))
    print(Counter(r['status'] for r in res))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,J,C,T.V,V.with_name('weak_time.py'),Path(T.F.__file__),V.with_name('late_common.py'))},coordinates='W1 E2 raw0 full. Omit one cell and retain 47 weak links. Positions order W1 i E2 i+5 W1 i+30 E2 i+40',cap=10000,results=res))+'\n')
