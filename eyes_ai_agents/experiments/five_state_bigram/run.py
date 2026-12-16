import hashlib,importlib.util,itertools,json,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DRIVER=ROOT/'experiments/five_state_raw/run.py'
sp=importlib.util.spec_from_file_location('five_driver',DRIVER);old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
base=old.base;assert base.H==5
INPUT=ROOT/'experiments/five_state_raw/covered_inputs.json'

def add_bigrams(m,available,rows):
    ids={v.name:i for i,v in enumerate(m.Proto().variables)}
    ex=[[m.NewBoolVar(f'exit_{c}_{t}') for t in range(5)] for c in range(83)]
    for c in range(83):
        for t in range(5):
            edges=[m.GetBoolVarFromProtoIndex(ids[f'e{s}_{c}_{t}']) for s in range(5)]
            m.AddMaxEquality(ex[c][t],edges)
    pairs=sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])})
    for x,y in pairs:
        witnesses=[]
        for t in range(5):
            b=m.NewBoolVar(f'bigram_{x}_{y}_{t}');m.AddImplication(b,ex[x][t]);m.AddImplication(b,available[t][y]);witnesses.append(b)
        m.AddBoolOr(witnesses)
    return len(pairs)

def calibrate(inputs):
    cases=0
    for mask in range(1,31):
        dom=[s for s in range(5) if mask>>s&1];outside=[s for s in range(5) if not mask>>s&1]
        for dest in itertools.product(outside,repeat=len(dom)):
            exit_states=set(dest)
            for other in range(1,31):
                actual=any(other>>t&1 for t in exit_states)
                witnessed=any(t in dest and (other>>t&1) for t in range(5));assert bool(actual)==bool(witnessed);cases+=1
    assert cases==5850
    for name in ['source0','source1']:
        key=inputs[name]['key'];read=key['readout'];moves=key['permutations'];exit={c:set() for c in range(83)}
        for s in range(5):
            for p,c in enumerate(read[s]):exit[c].add(moves[p][s])
        assert all(any(y in read[t] for t in exit[x]) for row in inputs[name]['full'].values() for x,y in zip(row,row[1:]))
    return cases

def main():
    inputs=json.loads(INPUT.read_bytes());assert inputs['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,inputs['actual']['full'].values()))==1036;fixtures=calibrate(inputs);records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(r['status'] in ['OPTIMAL','FEASIBLE'] for r in records):break
        print('START',name,flush=True);m,avail,nxt=base.model(inp['full']);pairs=add_bigrams(m,avail,inp['full'])
        assert not m.Validate(),m.Validate();(HERE/(name+'.pbtxt')).write_text(str(m.Proto()))
        with (HERE/(name+'.log')).open('w') as log:
            solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=90
            solver.parameters.random_seed=786;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
            solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
            start=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-start
        rec=dict(name=name,status=solver.StatusName(status),elapsed=elapsed,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),
                 statistics=solver.ResponseStats(),bigram_types=pairs)
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            edges=[[s,c,solver.Value(nxt[s][c])] for s in range(5) for c in range(83) if solver.Value(avail[s][c])]
            key=base.key_from_edges(edges);codes=base.decode(inp['full'],key)
            rec.update(edges=edges,key=key,codes=codes,frozen_input_alignment=old.measures(codes))
        records.append(rec)
        paths=[ROOT/'data/corpus.json',INPUT,DRIVER,old.HELPER,HERE/'PLAN.md',Path(__file__)]
        out=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},tiny_cases=fixtures,records=records)
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
        print('DONE',name,rec['status'],round(elapsed,3),rec['branches'],rec['conflicts'],flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
