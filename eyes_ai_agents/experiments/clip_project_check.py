from clip_project import *
import ortools
A=Path(__file__)
rng=random.Random(2135)
def sha(x):return hashlib.sha256(x).hexdigest()
def replay(rank,T,inputs):
    result={};b={}
    for k,row in data.items():
        seen=[row[0]];origin=0
        for i in range(1,len(row)):
            prev=seen[-1]
            vis=rank[origin:]+rank[:origin]
            h=inputs[k,i];v=vis.index(prev)
            b[k,i]=int(v<=h)
            vis.remove(prev);y=vis[h];seen.append(y)
            gap=(rank.index(y)-rank.index(prev))%83
            if i>=2:
                p=b[k,i-1];q=b[k,i]
                assert gap==(h+q-82+T-p)%83
                if T==0:assert gap==h+1
                else:
                    assert q==int(gap+p<=T)
                    if h==82-T:assert q==1-p and gap==(1 if q else 82)
                    else:assert q==int(h>82-T)
            origin=(origin+h+1+T)%83
        result[k]=seen
    return result,b
def plant(T):
    circle=rng.sample(range(83),83)
    inputs={(k,i):rng.randrange(82) for k,row in data.items() for i in range(1,len(row))}
    fix=rng.choice([4,8,25,27])
    for j,g in enumerate(components(es)):
        h=82-T if T and j==fix else rng.randrange(82)
        for u in g:inputs[u]=h
    rows,bits=replay(circle,T,inputs)
    mirror,other=replay(circle[::-1],(-T)%83,{u:81-h for u,h in inputs.items()})
    assert rows==mirror and all(bits[x]+other[x]==1 for x in bits)
    if T:
        m,b,sp,v=add_projection([fix],rows,es)
        for u,x in b.items():m.add(x==bits[u])
        for g,x in zip(components(es),sp):m.add(x==int(inputs[g[0]]==82-T))
        m.add(v==T)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=4;solver.parameters.max_time_in_seconds=1
        assert solver.solve(m) in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    return dict(T=T,fix=fix,key=sha(bytes(circle+[T])),inputs=sha(bytes(inputs[u] for u in sorted(inputs))))
def main():
    groups=components(es)
    assert len(es)==60
    assert [('E4',68),('W4',71)] in groups
    assert data['E4'][67:69]==[26,79] and data['W4'][70:72]==[26,63]
    results=json.loads(Path(__file__).with_name('clip_project.json').read_bytes())
    assert [r['fix'] for r in results]==[[],[4],[8],[25],[27]]
    assert all(r['status']=='INFEASIBLE' for r in results)
    samples=[plant(t) for t in range(42)]
    files=[A,C,P,Q,A.with_name('clip_project.py'),A.with_name('clip_project.json')]
    scope=dict(coordinates='All nine raw[1,end), zero based header inclusive, raw0 initially hidden. All data exposed. 60 weak ties. No prediction.',seed=2135,ortools=ortools.__version__,branches={i:groups[i] for i in (4,8,25,27)},samples=samples,hashes={v.name:sha(v.read_bytes()) for v in files})
    A.with_suffix('.json').write_text(json.dumps(scope,indent=2))
    print(len(samples),scope['branches'])
if __name__=='__main__':main()
