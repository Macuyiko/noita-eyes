"""Common wheel, one recurring input at slot zero, ordinary tick 1, special tick q."""
from private_ring_support import CORPUS,ties
from ortools.sat.python import cp_model
from pathlib import Path
from hashlib import sha256
import json,random,time
def solve(data,edges,q,seconds,gap=1,guard=True,limit=83,maximum=None,extra=False):
    m=cp_model.CpModel()
    ranks=[m.new_int_var(0,82,f'r{i}') for i in range(83)]
    m.add_all_different(ranks)
    used=[m.new_bool_var(f'u{i}') for i in range(83)]
    m.add(used[0]==1)
    if guard:
        m.add(used[q]==0)
        for i in range(1,83):m.add(used[i]+used[(i+1)%83]<=1)
    m.add(sum(used)<=limit)
    H={};T={};P={};paths={}
    for k,row in data.items():
        path=()
        history=[]
        for i,c in enumerate(row[1:],1):
            path+=(c,)
            if path not in paths:
                j=len(paths)
                t=m.new_bool_var(f't{j}')
                h=m.new_int_var(0,82,f'h{j}')
                cnt=m.new_int_var(0,(i-1+gap-1)//gap,f'n{j}')
                if i==1:m.add(cnt==0)
                else:m.add(cnt==P[k,i-1]+T[k,i-1])
                z=m.new_int_var(0,(i+82+abs(q-1)*i)//83+1,f'z{j}')
                m.add(h+i-1+(q-1)*cnt==ranks[c]+83*z)
                m.add(h==0).only_enforce_if(t)
                m.add(h!=0).only_enforce_if(t.Not())
                m.add_element(h,used,1)
                if gap>1:m.add(sum(history[-(gap-1):])+t<=1)
                paths[path]=(h,t,cnt)
            H[k,i],T[k,i],P[k,i]=paths[path]
            history.append(T[k,i])
            if maximum and len(history)>=maximum:m.add(sum(history[-maximum:])>=1)
    if extra:
        assert q==2 and maximum==12 and gap in [2,3]
        for t in (68,84,90):m.add(P['W4',t]-P['E4',t]>=5+gap)
        A=P['E2',35]-P['W1',30]-P['W1',64]+P['W1',34]
        B=P['W4',93]-P['E4',90]+P['W4',87]-P['E4',84]
        m.add(A+B==19)
        m.add(B>=15+gap)
    for es in edges.values():
        for a,b in es:
            m.add(H[a]==H[b]);m.add(T[a]==T[b])
        for a,b in es:
            for c,d in es:
                if a<c and data[a[0]][a[1]]==data[c[0]][c[1]] and data[b[0]][b[1]]==data[d[0]][d[1]]:
                    if c[1]-a[1]==d[1]-b[1]<83:m.add(P[c]-P[a]==P[d]-P[b])
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=8
    s.parameters.max_time_in_seconds=seconds
    s.parameters.cp_model_probing_level=0
    s.parameters.symmetry_level=0
    s.parameters.max_presolve_iterations=1
    s.parameters.log_search_progress=True
    s.parameters.log_to_stdout=False
    def log(msg):
        if 'Starting search' in msg or 'Starting presolve' in msg:print(msg,flush=True)
    s.log_callback=log
    status=s.solve(m)
    result=dict(q=q,gap=gap,guard=guard,limit=limit,status=s.status_name(status),seconds=s.wall_time,branches=s.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        r=[s.value(v) for v in ranks]
        assert sorted(r)==list(range(83))
        heads={}
        for k,row in data.items():
            pos=0
            for i,c in enumerate(row[1:],1):
                h=(r[c]-pos)%83
                heads[k,i]=h
                pos+=1 if h else q
                assert h==s.value(H[k,i])
        assert all(heads[a]==heads[b] for es in edges.values() for a,b in es)
        u=set(heads.values())|{0}
        assert len(u)<=limit and (not guard or all((a+(1 if a else q))%83 not in u for a in u))
        result['ranks']=r
    print({k:v for k,v in result.items() if k!='ranks'},flush=True)
    return result
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    core={k:data[k] for k in ('W1','E2','E4','W4')}
    rng=random.Random(2089)
    deck=rng.sample(range(83),83)
    plant={}
    for k,row in core.items():
        pos=0
        plant[k]=[0]
        for i in range(1,len(row)):
            h=0 if i%6==0 else rng.choice([1,3,5,7,9,11])
            plant[k].append(deck[(pos+h)%83])
            pos+=1 if h else 2
    # Short known physical input to check feasibility encoding.
    sample={k:row[:21] for k,row in plant.items()}
    control=solve(sample,{},2,10,2,maximum=12)
    assert 'ranks' in control
    results=[]
    for gap in (3,2):
        results.append(solve(core,e,2,45,gap,maximum=12,extra=True))
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2089,coordinates='raw zero-based header-inclusive common raw1',results=results,control=control,plant_sha256=sha256(json.dumps(sample).encode()).hexdigest(),key_sha256=sha256(bytes(deck)).hexdigest(),hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('trigger_paths.json')]}),indent=1))
if __name__=='__main__':main()
