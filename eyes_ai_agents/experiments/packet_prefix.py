from packet_probe import *
from pathlib import Path
V=Path(__file__)
def search(panels):
    M.fixed=base
    states=[{k:[] for k in panels}];results=[]
    for i in range(25):
        nxt=[];hits=[];nodes=0
        for ev in states:
            groups={}
            for k in panels:groups.setdefault(tuple(ev[k]),set()).add(D[k][i])
            for choice in itertools.product(*[[None]+sorted(g) for g in groups.values()]):
                by=dict(zip(groups,choice))
                new={k:ev[k]+([i] if by[tuple(ev[k])]==D[k][i] else []) for k in panels}
                M.data=dict(ends={**m['ends'],**{k:i+1 for k in panels}},triggers={**m['triggers'],**new})
                q=M.solve(p,range(len(base)),optional=set())
                assert not q['capped']
                nodes+=q['nodes']
                if q['count']:nxt.append(new);hits.append(q)
        results.append(dict(i=i,nodes=nodes,states=nxt,example=hits[0] if hits else None))
        states=nxt
        if not states:break
    print(panels,[(r['i'],len(r['states'])) for r in results],flush=True)
    return results
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs=[other]+[[k] for k in other]
    with ProcessPoolExecutor(6) as ex:res=list(ex.map(search,jobs))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,K,V.with_name('packet_opt.py'),V.with_name('packet_probe.py'))},coordinates='W1 E2 full, raw prefix through i inclusive, unknown triggers',jobs=jobs,results=res))+'\n')
