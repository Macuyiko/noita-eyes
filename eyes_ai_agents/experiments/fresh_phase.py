from fresh_clock import *
from ortools.sat.python import cp_model
Q=Path(__file__)
def solve(data,h,edges,cap=60):
    dom=admissible(data,h)
    m=cp_model.CpModel()
    ranks=[m.new_int_var(0,82,'') for _ in range(83)]
    m.add_all_different(ranks);m.add(ranks[0]==0)
    groups=components(edges)
    ts=[]
    phase=[0]+[m.new_int_var(0,82,'') for _ in range(4)]
    for group in groups:
        z=m.new_int_var(0,82,'')
        ts.append(z)
        for u in group:
            y=m.new_int_var(0,82,'')
            m.add_modulo_equality(y,z+u[1]+phase[u[1]%5],83)
            opts=[]
            for x in dom[u]:
                v=m.new_bool_var('')
                m.add(y==ranks[x]).only_enforce_if(v)
                opts.append(v)
            m.add_bool_or(opts)
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.max_time_in_seconds=cap
    status=s.solve(m)
    result=dict(status=s.status_name(status),branches=s.num_branches,secs=s.wall_time)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return result
    rank=[s.value(x) for x in ranks];root=sorted(range(83),key=rank.__getitem__)
    phase=[s.value(x) for x in phase]
    latent={u:root[(s.value(z)+u[1]+phase[u[1]%5])%83] for z,g in zip(ts,groups) for u in g}
    assert all(v in dom[u] for u,v in latent.items())
    # Choose the relabeling after a prefix, before its following read. Unspecified prefixes use identity.
    swaps={}
    for (a,i),v in latent.items():
        x=data[a][i]
        if x!=v:
            key=tuple(data[a][h:i])
            assert x in key and v in key
            assert key not in swaps or swaps[key]==(x,v)
            swaps[key]=(x,v)
    def swap(prefix,x):
        if prefix not in swaps:return x
        u,v=swaps[prefix]
        return v if x==u else u if x==v else x
    pt={}
    for a,r in data.items():
        out=[]
        for i in range(h,len(r)):
            x=swap(tuple(r[h:i]),r[i])
            out.append((rank[x]-i-phase[i%5])%83)
        ct=[]
        for t,x in enumerate(out,h):ct.append(swap(tuple(ct),root[(x+t+phase[t%5])%83]))
        assert ct==r[h:]
        pt[a]=out
    assert all(pt[a][i-h]==pt[b][j-h] for (a,i),(b,j),_,_ in edges)
    key=dict(phase=phase,root=root,swaps=[[k,v] for k,v in swaps.items()])
    result.update(key=key,keyhash=hashlib.sha256(json.dumps(key).encode()).hexdigest(),input_count=len(set(sum(pt.values(),[]))),pt=pt)
    return result
def main():
    data=json.loads(C.read_bytes())['full'];edges=ties(data)
    keep=[e for e in edges if e[:2]!=(('W1',64),('W1',94))]
    print(len(edges),len(keep),flush=True)
    records=[]
    for h in (1,):
        for mode in ('drop','mask'):
            r={k:v[:] for k,v in data.items()}
            if mode=='mask':r['W1'][85]=56
            z=solve(r,h,keep if mode=='drop' else edges)
            print(h,mode,z['status'],z['secs'],z.get('input_count'),flush=True)
            records.append(dict(h=h,mode=mode,**z))
    Q.with_suffix('.json').write_text(json.dumps(dict(records=records,frame='raw h through end, zero based header inclusive, exposed; mask is counterfactual only',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [Q,P,C]})))
if __name__=='__main__':main()

