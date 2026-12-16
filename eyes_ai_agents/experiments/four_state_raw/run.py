import hashlib,itertools,json,random,time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
H=4;K=37;Q=83

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def compatible(pair,moves):
    domain={s for s,p in pair};dest={moves[p][s] for s,p in pair}
    return len(domain)==len(pair) and not domain&dest

def plant(rows,seed):
    rng=random.Random(seed)
    derangements=[list(p) for p in itertools.permutations(range(H)) if all(p[s]!=s for s in range(H))]
    moves=[rng.choice(derangements)[:] for p in range(K)];pairs=[]
    for p in range(K):
        opts=[]
        for b in [1,2,3]:
            rest=[s for s in range(1,4) if s!=b]
            option=[[(0,p),(b,p)],[(rest[0],p),(rest[1],p)]]
            if all(compatible(pair,moves) for pair in option):opts.append(option)
        pairs.extend(rng.choice(opts))
    rewired=0
    for _ in range(2000):
        i,j=rng.sample(range(len(pairs)),2);a,b=pairs[i];c,d=pairs[j]
        if rng.randrange(2):c,d=d,c
        if compatible([a,c],moves) and compatible([b,d],moves):
            pairs[i],pairs[j]=[a,c],[b,d];rewired+=1
    split=set(rng.sample(range(74),9));groups=[]
    for i,pair in enumerate(pairs):groups.extend([[x] for x in pair] if i in split else [pair])
    labels=list(range(Q));rng.shuffle(labels);read=[[None]*K for s in range(H)]
    for c,group in zip(labels,groups):
        for s,p in group:assert read[s][p] is None;read[s][p]=c
    assert all(len(set(row))==K for row in read)
    out={};codes={}
    for name,row in rows.items():
        s=0;a=[];u=[]
        for _ in row:
            p=rng.randrange(K);a.append(read[s][p]);u.append(p);s=moves[p][s]
        out[name]=a;codes[name]=u
    return dict(full=out,key=dict(readout=read,permutations=moves),codes=codes,seed=seed,rewires=rewired)

def model(rows):
    m=cp_model.CpModel()
    avail=[[m.NewBoolVar(f'a{s}_{c}') for c in range(Q)] for s in range(H)]
    nxt=[[m.NewIntVar(0,H-1,f'n{s}_{c}') for c in range(Q)] for s in range(H)]
    edge=[[[m.NewBoolVar(f'e{s}_{c}_{t}') for t in range(H)] for c in range(Q)] for s in range(H)]
    for s in range(H):
        for c in range(Q):
            m.Add(sum(edge[s][c])==avail[s][c])
            m.Add(nxt[s][c]==sum(t*edge[s][c][t] for t in range(H)))
            for t in range(H):m.AddImplication(edge[s][c][t],avail[t][c].Not())
        m.Add(sum(avail[s])==K)
    for t in range(H):m.Add(sum(edge[s][c][t] for s in range(H) for c in range(Q))==K)
    state={():m.NewIntVar(0,0,'reset')}
    for row in rows.values():
        path=()
        for c in row:
            tail=path+(c,)
            if tail not in state:
                state[tail]=m.NewIntVar(0,H-1,f's{len(state)}')
                m.AddElement(state[path],[nxt[s][c] for s in range(H)],state[tail])
                m.AddElement(state[path],[avail[s][c] for s in range(H)],1)
            path=tail
    # First successor cannot equal reset under universal no-double. Rename it1.
    first=next(iter(rows.values()))[0];m.Add(state[(first,)]==1)
    return m,avail,nxt

def key_from_edges(edges):
    graph=[list(e) for e in edges];read=[[None]*K for s in range(H)];moves=[]
    assert len(graph)==H*K
    for p in range(K):
        perm=next(v for v in itertools.permutations(range(H)) if all(any(x==s and t==v[s] for x,c,t in graph) for s in range(H)))
        moves.append(list(perm))
        for s in range(H):
            i=next(i for i,(x,c,t) in enumerate(graph) if x==s and t==perm[s])
            x,c,t=graph.pop(i);read[s][p]=c
    assert not graph
    return dict(readout=read,permutations=moves)

def decode(rows,key):
    out={}
    for name,row in rows.items():
        s=0;codes=[]
        for c in row:
            p=key['readout'][s].index(c);codes.append(p);s=key['permutations'][p][s]
        out[name]=codes
    return out

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    controls=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())
    assert controls[0]['seed']==759000 and controls[0]['status']=='ADMITTED'
    inputs={f'source{i}':plant(rows,785000+i) for i in range(2)}
    inputs.update(actual=dict(full=rows),control=dict(full=controls[0]['full']))
    ip=HERE/'inputs.json';ip.write_text(json.dumps(inputs,indent=2)+'\n')
    records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(r['status'] in ['OPTIMAL','FEASIBLE'] for r in records):break
        print('START',name,flush=True);m,avail,nxt=model(inp['full']);assert not m.Validate(),m.Validate()
        (HERE/(name+'.pbtxt')).write_text(str(m.Proto()))
        with (HERE/(name+'.log')).open('w',encoding='utf-8') as log:
            solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=120
            solver.parameters.num_search_workers=16;solver.parameters.random_seed=785
            solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
            solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
            start=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-start
        rec=dict(name=name,status=solver.StatusName(status),elapsed=elapsed,branches=solver.NumBranches(),
                 conflicts=solver.NumConflicts(),stats=solver.ResponseStats())
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            edges=[[s,c,solver.Value(nxt[s][c])] for s in range(H) for c in range(Q) if solver.Value(avail[s][c])]
            rec.update(edges=edges,key=key_from_edges(edges));rec['codes']=decode(inp['full'],rec['key'])
        records.append(rec)
        result=dict(hashes={p:sha(ROOT/p) for p in ['data/corpus.json','experiments/anchor_conditioned_isomorphs/controls.json',
            'experiments/four_state_raw/PLAN.md','experiments/four_state_raw/run.py','experiments/four_state_raw/inputs.json']},records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,rec['status'],round(elapsed,3),rec['branches'],rec['conflicts'],flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
