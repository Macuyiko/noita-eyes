from weak_time import *
V=Path(__file__);J=V.with_name('weak_time.json')
def run(job):
    omit,ev=job
    T.F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for i,g in cells.items() if i!=omit for x in g[1:]]
    r=T.trial(ev);r['omit']=omit
    if 'key' in r:
        r.update(replay(r));assert set(cells)-{omit}<=set(r['columns'])
        a,p,H=r['key'];h={}
        for k in T.L.R:
            b=a.copy()
            for i,c in enumerate(D[k]):
                j=h[k,i]=b.index(c)
                b=b[1:]+b[:1] if j else [b[p.index(z)] for z in range(83)]
        r['heads']=[h[x] for x in cells[omit]]
    print(omit,ev,r['status'],r.get('heads'),flush=True)
    return r
if __name__=='__main__':
    todo=[];raw=json.loads(J.read_bytes())['results'][:160]
    for i in optional:
        T.L.cells={j:g for j,g in cells.items() if i!=j}
        for row in raw:
            e=tuple(map(tuple,row['events']))
            if T.L.preliminary(e,0):todo.append((i,e))
    with ProcessPoolExecutor(6) as ex:res=list(ex.map(run,todo))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,J,C,T.V,V.with_name('weak_time.py'),Path(T.F.__file__),V.with_name('late_common.py'))},coordinates='W1 E2 raw0 full. Omit one column and retain 47 weak links. Positions order W1 i E2 i+5 W1 i+30 E2 i+40',cap=10000,results=res))+'\n')
