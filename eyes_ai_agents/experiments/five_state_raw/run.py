import hashlib,importlib.util,itertools,json,random,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/four_state_raw/run.py'
sp=importlib.util.spec_from_file_location('four_state_helper',HELPER);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base)
base.H=5;H=5;K=37;Q=83

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def compatible(group,moves):
    entries={s for s,p in group};exits={moves[p][s] for s,p in group}
    return len(entries)==len(group) and not entries&exits

def plant(rows,seed):
    rng=random.Random(seed)
    possible=[list(p) for p in itertools.permutations(range(H)) if all(p[s]!=s for s in range(H))]
    assert len(possible)==44;moves=rng.sample(possible,K)
    groups=[]
    for t,count in enumerate([17,17,17,16,16]):
        local=[[] for _ in range(count)];ptr=0
        for s in range(H):
            cells=[(s,p) for p in range(K) if moves[p][s]==t];rng.shuffle(cells)
            assert len(cells)<=count
            for cell in cells:local[ptr%count].append(cell);ptr+=1
        assert ptr==37 and all(local);groups.extend(local)
    assert len(groups)==83 and sum(map(len,groups))==185
    rewired=0
    for _ in range(20000):
        i,j=rng.sample(range(83),2);a=rng.randrange(len(groups[i]));b=rng.randrange(len(groups[j]))
        left=groups[i][:];right=groups[j][:];left[a],right[b]=right[b],left[a]
        if compatible(left,moves) and compatible(right,moves):groups[i],groups[j]=left,right;rewired+=1
    labels=rng.sample(range(Q),Q);read=[[None]*K for _ in range(H)]
    for c,group in zip(labels,groups):
        assert compatible(group,moves)
        for s,p in group:assert read[s][p] is None;read[s][p]=c
    assert all(len(set(row))==K for row in read)
    assert all(read[s][p] not in read[moves[p][s]] for s in range(H) for p in range(K))
    out={};codes={}
    for name,row in rows.items():
        state=0;a=[];u=[]
        for _ in row:
            p=rng.randrange(K);u.append(p);a.append(read[state][p]);state=moves[p][state]
        out[name]=a;codes[name]=u
    return dict(seed=seed,full=out,codes=codes,key=dict(readout=read,permutations=moves),rewires=rewired,
                nonconstant_destination_labels=sum(len({moves[p][s] for s,p in group})>1 for group in groups),
                mixed_input_labels=sum(len({p for s,p in group})>1 for group in groups))

def measures(codes):
    out={}
    for label,a,s,e,b,t in [('H3','E4',68,102,'W4',71),('H5','W1',29,57,'E2',34)]:
        left,right=codes[a][s:e],codes[b][t:t+e-s]
        out[label]=dict(equal_cells=sum(x==y for x,y in zip(left,right)),length=e-s,whole_word_equal=left==right)
    return out

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    control=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())[0]
    assert control['seed']==759000 and control['status']=='ADMITTED'
    inputs={f'source{i}':plant(rows,786000+i) for i in range(2)}
    inputs.update(actual=dict(full=rows),control=dict(full=control['full']))
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    for name in ['source0','source1']:
        assert {c for row in inputs[name]['full'].values() for c in row}==set(range(Q))
    records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(rec['status'] in ['OPTIMAL','FEASIBLE'] for rec in records):break
        print('START',name,flush=True);m,avail,nxt=base.model(inp['full']);assert not m.Validate(),m.Validate()
        (HERE/(name+'.pbtxt')).write_text(str(m.Proto()))
        with (HERE/(name+'.log')).open('w') as log:
            solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
            solver.parameters.max_time_in_seconds=120;solver.parameters.random_seed=786
            solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
            solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
            start=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-start
        rec=dict(name=name,status=solver.StatusName(status),elapsed=elapsed,branches=solver.NumBranches(),
                 conflicts=solver.NumConflicts(),stats=solver.ResponseStats())
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            edges=[[s,c,solver.Value(nxt[s][c])] for s in range(H) for c in range(Q) if solver.Value(avail[s][c])]
            key=base.key_from_edges(edges);codes=base.decode(inp['full'],key)
            rec.update(edges=edges,key=key,codes=codes,frozen_input_alignment=measures(codes))
        records.append(rec)
        paths=[ROOT/'data/corpus.json',ROOT/'experiments/anchor_conditioned_isomorphs/controls.json',HELPER,HERE/'PLAN.md',Path(__file__),HERE/'inputs.json']
        result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,rec['status'],round(elapsed,3),rec['branches'],rec['conflicts'],flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
