"""Given-center necessary repeat-channel SAT; no initial-order variables."""
import hashlib
import importlib.util
import json
from pathlib import Path
from ortools.sat.python import cp_model
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('n104_tokens',ROOT/'experiments/bank_tokens/tokens.py');T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)

def events(rows,n,H,order):
    assert len(order)==n-1 and set(order)==set(range(n))-{H};index={v:i for i,v in enumerate(order)};out=[]
    for i,row in enumerate(rows):
        for j,p in enumerate(T.masks(T.selected_tokens(row,H,n))):
            assert p['token'] is not None,'Center selection not in diagnostic model'
            if p['first']:continue
            out.append(dict(row=i,pos=j,token=index[p['token']],between=[index[v] for v in order if p['mask']>>v&1]))
    return out
def build(data,fixed=None):
    n=data['n'];e=events(data['rows'],n,data['H'],data['label_order']);unique=sorted({(v['token'],tuple(v['between'])) for v in e});m=cp_model.CpModel();bank=[m.new_bool_var(f'b{i}') for i in range(n-1)];m.add(bank[0]==0)
    # Array indices0..2(n-1) represent signed -(n-1)..+(n-1);zero usage is fixed0.
    use=[m.new_bool_var(f'u{i}') for i in range(2*n-1)];m.add(use[n-1]==0);m.add(sum(use)<=data['cap'])
    for i,(token,between) in enumerate(unique):
        d=len(between);index=m.new_int_var(n-2-d,n+d,f'z{i}');m.add(index==n+d-sum(bank[j] for j in between)-(d+2)*bank[token]);m.add_element(index,use,1)
    if fixed is not None:
        assert len(fixed)==n-1
        for b,v in zip(bank,fixed):m.add(b==v)
    error=m.validate();assert not error,error
    return m,bank,use,e,unique
def decode(bank,event):return 1+len(event['between'])-sum(bank[j] for j in event['between'])-(len(event['between'])+2)*bank[event['token']]
def solve(data,fixed=None):
    m,bank,use,e,unique=build(data,fixed);proto=m.proto.SerializeToString() if hasattr(m.proto,'SerializeToString') else str(m.proto).encode();solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=data['wall'];solver.parameters.max_deterministic_time=float('inf');solver.parameters.num_search_workers=1;solver.parameters.random_seed=data['seed'];status=solver.solve(m);name=solver.status_name(status);witness=None
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        bits=[int(solver.value(v)) for v in bank];ranks=[decode(bits,v) for v in e];assert len(set(ranks))<=data['cap'];witness=dict(bank=bits,prefix_rank_support=sorted(set(ranks)),enabled_ranks=[i-(data['n']-1) for i,v in enumerate(use) if solver.value(v)],ranks=ranks)
    response=solver.response_proto
    return dict(status=name,witness=witness,variables=len(m.proto.variables),constraints=len(m.proto.constraints),unique_events=len(unique),repeat_cells=len(e),proto_sha256=hashlib.sha256(proto).hexdigest(),wall_time=solver.wall_time,deterministic_time=response.deterministic_time,branches=solver.num_branches,conflicts=solver.num_conflicts,response_stats=solver.response_stats(),native_parameters=str(solver.parameters),fixed_bank=fixed is not None)
