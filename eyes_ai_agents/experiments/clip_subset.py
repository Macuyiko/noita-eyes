from clip_binary import *
Y=Path(__file__)
G=components(es)
def subset(drop):
    skip={u for i in drop for u in G[i]}
    return [e for e in es if e[0] not in skip]
cases=[([],[4,8,25,27]),([25],[]),([8],[]),([27],[8,25]),([4,6],[]),([4],[6,8,25,27])]
def check(drop,t):
    edges=subset(drop)
    H=components(edges)
    index={j:H.index(g) for j,g in enumerate(G) if g in H}
    results=[]
    for on,off in cases:
        if any(j not in index for j in on):continue
        m,b,sp,_=strong(data,edges,[index[j] for j in on])
        m.add(b[next(iter(b))]==0)
        for j in off:
            if j in index:m.add(sp[index[j]]==0)
        s=cp_model.CpSolver();s.parameters.num_search_workers=10;s.parameters.max_time_in_seconds=t
        st=s.solve(m)
        results.append((on,s.status_name(st),s.num_branches))
        if st!=cp_model.INFEASIBLE:break
    return results
if __name__=='__main__':
    out=[];drop=[]
    for batch in [[11,15,16,17,20,22,28,29],[10,14,23],[11,15,16,17,20,22],[28,29]]+[[j] for j in reversed(range(30))]:
        if not set(batch)-set(drop):continue
        trial=sorted(set(batch)|set(drop))
        z=check(trial,2)
        out.append([trial,z])
        print(batch,z[-1],flush=True)
        if z[-1][1]=='INFEASIBLE':drop=trial
    print(drop,flush=True)
    Y.with_suffix('.json').write_text(json.dumps(dict(trials=out,drop=drop,final=check(drop,10))))
