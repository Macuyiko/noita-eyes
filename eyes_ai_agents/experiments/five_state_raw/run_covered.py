from collections import deque
import hashlib,importlib.util,json,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sp=importlib.util.spec_from_file_location('frozen_driver',HERE/'run.py');old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
base=old.base;assert base.H==5

def cover(source):
    key=source['key'];read=key['readout'];moves=key['permutations'];unseen=set(range(83));full={};codes={};changed=0;covered_at=None
    for name,original in source['codes'].items():
        state=0;out=[];seq=[]
        for i,p0 in enumerate(original):
            if unseen:
                queue=deque([(state,[])]);seen={state};path=None
                while queue:
                    s,prefix=queue.popleft();available=[p for p in range(37) if read[s][p] in unseen]
                    if available:path=prefix+[available[0]];break
                    for p in range(37):
                        t=moves[p][s]
                        if t not in seen:seen.add(t);queue.append((t,prefix+[p]))
                assert path;p=path[0]
            else:p=p0
            c=read[state][p];unseen.discard(c);seq.append(p);out.append(c);changed+=p!=p0
            state=moves[p][state]
            if not unseen and covered_at is None:covered_at=[name,i+1]
        full[name]=out;codes[name]=seq
    assert not unseen
    return dict(key=key,full=full,codes=codes,source_seed=source['seed'],changed_inputs=changed,coverage_completed_raw_end=covered_at)

def main():
    original=json.loads((HERE/'inputs.json').read_bytes());inputs={name:cover(original[name]) for name in ['source0','source1']}
    inputs.update(actual=original['actual'],control=original['control'])
    (HERE/'covered_inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(rec['status'] in ['OPTIMAL','FEASIBLE'] for rec in records):break
        print('START',name,flush=True);m,avail,nxt=base.model(inp['full']);assert not m.Validate(),m.Validate()
        (HERE/(name+'.pbtxt')).write_text(str(m.Proto()))
        with (HERE/(name+'.log')).open('w') as log:
            solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=120
            solver.parameters.random_seed=786;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
            solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
            before=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-before
        rec=dict(name=name,status=solver.StatusName(status),elapsed=elapsed,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),stats=solver.ResponseStats())
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            edges=[[s,c,solver.Value(nxt[s][c])] for s in range(5) for c in range(83) if solver.Value(avail[s][c])]
            key=base.key_from_edges(edges);codes=base.decode(inp['full'],key)
            rec.update(edges=edges,key=key,codes=codes,frozen_input_alignment=old.measures(codes))
        records.append(rec)
        paths=[ROOT/'data/corpus.json',ROOT/'experiments/anchor_conditioned_isomorphs/controls.json',old.HELPER]
        paths += [HERE/p for p in ['PLAN.md','COVERED_PLAN.md','run.py','run_covered.py','inputs.json','covered_inputs.json']]
        result=dict(original_native_stage='UNRUN: source0 missing label24',hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,rec['status'],round(elapsed,3),rec['branches'],rec['conflicts'],flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
