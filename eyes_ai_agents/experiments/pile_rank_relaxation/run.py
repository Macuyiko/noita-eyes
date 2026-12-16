import hashlib
import importlib.util
import json
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
ENGINE=ROOT/'experiments/rank_routed_certificate/run.py'; CONTROLS=ROOT/'experiments/affine_rank_routing/result.json'
spec=importlib.util.spec_from_file_location('frozen_integer_proof',ENGINE); E=importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
WORDS=E.P.WORDS; NAMES=E.P.NAMES
def digest(x): return E.P.digest(x)

def system(rows):
    names=[['initial',c] for c in range(83)]+[['post',p,t] for p,row in enumerate(rows) for t in range(len(row))]
    post={tuple(v[1:]):j for j,v in enumerate(names) if v[0]=='post'}; before={}; equations=[]
    for p,row in enumerate(rows):
        last={}
        for t,c in enumerate(row): before[p,t]=post[p,last[c]] if c in last else c; last[c]=t
    def add(vs,rhs,kind,coordinates):
        parity=set()
        for v in vs:
            if v in parity: parity.remove(v)
            else: parity.add(v)
        equations.append(dict(variables=sorted(parity),rhs=rhs,kind=kind,coordinates=coordinates))
    for w,(p,u,q,v,l) in enumerate(WORDS):
        for j in range(1,l):
            add([before[p,u+j],before[q,v+j]],0,'equal_before',[w,p,u+j,q,v+j])
            add([post[p,u+j],post[q,v+j]],0,'equal_after',[w,p,u+j,q,v+j])
    model=dict(variables=names,equations=equations); ints=E.integers(rows,WORDS,model)
    for j,e in enumerate(ints): add([v for v,c in e['coefficients'] if c%2],e['rhs']%2,'integer_mod2',[j])
    return model,ints

def fit(s,ints):
    start=time.monotonic(); model=cp_model.CpModel(); variables=[model.new_bool_var(f'bit{j}') for j in range(len(s['variables']))]; one=model.new_constant(1)
    for e in s['equations']: model.add_bool_xor([variables[j] for j in e['variables']]+([one] if not e['rhs'] else []))
    for e in ints: model.add(sum(c*variables[j] for j,c in e['coefficients'])==e['rhs'])
    assert not model.validate() and not len(model.proto.solution_hint.vars)
    solver=cp_model.CpSolver(); solver.parameters.num_workers=16; solver.parameters.random_seed=664; solver.parameters.stop_after_first_solution=True
    solver.parameters.max_time_in_seconds=max(.001,60-(time.monotonic()-start)); mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); status=solver.solve(model)
    r=dict(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
           branches=solver.num_branches,conflicts=solver.num_conflicts,workers=16,seed=664,time_cap=60,hints=0,
           model_sha256=mh,system_sha256=digest(dict(model=s,integers=ints)))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        bits=[solver.value(v) for v in variables]
        assert all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in s['equations'])
        assert all(sum(c*bits[v] for v,c in e['coefficients'])==e['rhs'] for e in ints)
        r.update(assignment=bits,assignment_freeze_sha256=digest(bits))
    return r

def main():
    sources=json.loads(CONTROLS.read_bytes())['controls']; checked=[]
    for src in sources:
        model,ints=system(src['rows']); proof=E.prove(model,ints); truth=src['truth']; assert proof['status']!='UNSAT'
        assert all(sum(truth[v] for v in e['variables'])%2==e['rhs'] for e in model['equations'])
        assert all(sum(c*truth[v] for v,c in e['coefficients'])==e['rhs'] for e in ints)
        assert all(truth[s['variables'][0]]^truth[s['variables'][1]]==s['rhs'] for s in proof['steps'])
        checked.append(dict(id=src['id'],proof=proof))
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    model,ints=system(rows); proof=E.prove(model,ints); print('recognizer',proof['status'],'aliases',len(proof['steps']),flush=True)
    control=target=None; gate=False
    if proof['status']!='UNSAT':
        sm,si=system(sources[0]['rows']); control=fit(sm,si); gate='assignment' in control; print('native control',control['status'],round(control['seconds'],3),flush=True)
        if gate: target=fit(model,ints); print('native target',target['status'],round(target['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',CONTROLS,ENGINE,Path(E.P.__file__),HERE/'PLAN.md',Path(__file__)]
    out=dict(controls=checked,model=model,integers=ints,proof=proof,native_control=control,native_target=target,gate_pass=gate,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
