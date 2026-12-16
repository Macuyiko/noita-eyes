import hashlib,json,random,time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
H=3;K=37;Q=83
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def plant(rows):
    rng=random.Random(762000)
    # Allocate all83 labels, then28 additional label/state incidences.
    buckets=[[] for _ in range(H)]
    labels=list(range(Q));rng.shuffle(labels)
    for i,c in enumerate(labels):buckets[i%H].append(c)
    for s in range(H):
        extra=[c for c in labels if c not in buckets[s]];rng.shuffle(extra)
        buckets[s]+=extra[:K-len(buckets[s])];rng.shuffle(buckets[s])
    perms=[]
    for p in range(K):
        a=list(range(H));rng.shuffle(a);perms.append(a)
    out={};pt={}
    for name,row in rows.items():
        s=0;a=[];u=[]
        for _ in row:
            options=[p for p in range(K) if not a or buckets[s][p]!=a[-1]]
            p=rng.choice(options);a.append(buckets[s][p]);u.append(p);s=perms[p][s]
        out[name]=a;pt[name]=u
    assert len(set(c for row in out.values() for c in row))==Q
    return dict(full=out,plaintext_codes=pt,readout=buckets,permutations=perms)

def model(rows):
    m=cp_model.CpModel()
    available=[[m.NewBoolVar(f'a{s}_{c}') for c in range(Q)] for s in range(H)]
    nxt=[[m.NewIntVar(0,H-1,f'd{s}_{c}') for c in range(Q)] for s in range(H)]
    edge=[[[m.NewBoolVar(f'e{s}_{c}_{t}') for t in range(H)] for c in range(Q)] for s in range(H)]
    for s in range(H):
        for c in range(Q):
            m.Add(sum(edge[s][c])==available[s][c])
            m.Add(nxt[s][c]==sum(t*edge[s][c][t] for t in range(H)))
        m.Add(sum(available[s])<=K)
    for t in range(H):m.Add(sum(edge[s][c][t] for s in range(H) for c in range(Q))<=K)
    state={():m.NewIntVar(0,0,'reset')}
    for row in rows.values():
        path=()
        for c in row:
            tail=path+(c,)
            if tail not in state:
                state[tail]=m.NewIntVar(0,H-1,f's{len(state)}')
                m.AddElement(state[path],[nxt[s][c] for s in range(H)],state[tail])
                m.AddElement(state[path],[available[s][c] for s in range(H)],1)
            path=tail
    m.Add(state[(next(iter(rows.values()))[0],)]<=1)
    return m,available,nxt

def key_from_edges(edges):
    # Pad degree deficits to a37-regular bipartite multigraph. Every added
    # edge uses an as-yet-unassigned readout label in its source state.
    graph=[list(e) for e in edges]
    for s in range(H):
        have={c for x,c,t in graph if x==s}
        for c in range(Q):
            if sum(x==s for x,_,_ in graph)==K:break
            if c in have:continue
            t=next(t for t in range(H) if sum(z==t for _,_,z in graph)<K)
            graph.append([s,c,t]);have.add(c)
    assert all(sum(x==s for x,_,_ in graph)==K for s in range(H))
    readout=[[None]*K for _ in range(H)];perms=[]
    import itertools
    for p in range(K):
        match=next(v for v in itertools.permutations(range(H)) if all(
            any(x==s and t==v[s] for x,c,t in graph) for s in range(H)))
        perms.append(list(match))
        for s in range(H):
            i=next(i for i,(x,c,t) in enumerate(graph) if x==s and t==match[s])
            x,c,t=graph.pop(i);readout[s][p]=c
    assert not graph
    return dict(readout=readout,permutations=perms)

def replay(rows,key):
    codes={}
    for name,row in rows.items():
        s=0;out=[]
        for c in row:
            p=key['readout'][s].index(c);out.append(p);s=key['permutations'][p][s]
        codes[name]=out
    for name,pts in codes.items():
        s=0;out=[]
        for p in pts:
            out.append(key['readout'][s][p]);s=key['permutations'][p][s]
        assert out==rows[name]
    return codes

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    source=plant(rows)
    controls=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())
    assert controls[0]['seed']==759000 and controls[0]['status']=='ADMITTED'
    inputs=dict(plant=source,actual=dict(full=rows),control=dict(full=controls[0]['full']))
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    records=[]
    for name,inp in inputs.items():
        print('START',name,flush=True)
        m,avail,nxt=model(inp['full']);assert not m.Validate(),m.Validate()
        (HERE/(name+'.pbtxt')).write_text(str(m.Proto()))
        log=(HERE/(name+'.log')).open('w',encoding='utf-8')
        solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=120
        solver.parameters.num_search_workers=16;solver.parameters.random_seed=762
        solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
        solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
        before=time.perf_counter();status=solver.Solve(m);elapsed=time.perf_counter()-before
        log.close()
        rec=dict(name=name,status=solver.StatusName(status),elapsed=elapsed,
            wall=solver.WallTime(),branches=solver.NumBranches(),conflicts=solver.NumConflicts(),
            statistics=solver.ResponseStats())
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            edges=[[s,c,solver.Value(nxt[s][c])] for s in range(H) for c in range(Q) if solver.Value(avail[s][c])]
            key=key_from_edges(edges);rec['edges']=edges;rec['key']=key;rec['codes']=replay(inp['full'],key)
        records.append(rec)
        result=dict(hashes={p:digest(ROOT/p) for p in ['data/corpus.json',
            'experiments/anchor_conditioned_isomorphs/controls.json',
            'experiments/three_state_raw/PLAN.md','experiments/three_state_raw/run.py',
            'experiments/three_state_raw/inputs.json']},records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,rec['status'],round(elapsed,3),rec['branches'],rec['conflicts'],flush=True)

if __name__=='__main__':main()
