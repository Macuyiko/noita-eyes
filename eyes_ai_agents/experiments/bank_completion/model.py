"""Same immutable model, plus explicitly supplied partial-key information."""
import hashlib
import importlib.util
from pathlib import Path
from ortools.sat.python import cp_model

kernel_path=Path(__file__).resolve().parent.parent/'interior_recency/model.py'
spec=importlib.util.spec_from_file_location('n85_frozen_n79_kernel',kernel_path)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


def build(rows,n,cap,alignments,H,left=None):
    m,p,k,active,slots,counts=prior.build(rows,n,cap)
    pairs=0
    for a,s,b,t,length in alignments:
        assert s+length<=len(rows[a]) and t+length<=len(rows[b])
        for j in range(length):m.Add(slots[a][s+j]==slots[b][t+j]);pairs+=1
    counts=dict(counts,selector_equalities=pairs)
    baseline=hashlib.sha256(str(m.Proto()).encode()).hexdigest()
    m.Add(p[H]==k)
    if left is not None:
        assert len(set(left))==len(left) and H not in left and all(0<=c<n for c in left)
        assert len(left)<=(n-1)//2
        m.Add(k==len(left))
        for c in range(n):
            if c==H:continue
            m.Add(p[c]<k if c in left else p[c]>k)
    return m,p,k,active,slots,counts,baseline


def solve_built(built,seed,wall):
    m,p,k,active,slots,counts,base=built
    s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.random_seed=seed&0x7fffffff
    s.parameters.max_time_in_seconds=wall
    assert s.parameters.max_deterministic_time==float('inf')
    status=s.Solve(m)
    key=None
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        deck=[None]*len(p)
        for c,v in enumerate(p):deck[s.Value(v)]=c
        key={'deck':deck,'depth':s.Value(k),'active':[i for i,v in enumerate(active) if s.Value(v)],
             'prefix_slots':[[s.Value(v) for v in row] for row in slots]}
    return {'status':s.StatusName(status),'key':key,'wall_seconds':s.WallTime(),
            'deterministic_time':s.ResponseProto().deterministic_time,'branches':s.NumBranches(),'conflicts':s.NumConflicts(),
            'baseline_proto_sha256':base,'model_proto_text_sha256':hashlib.sha256(str(m.Proto()).encode()).hexdigest(),
            'model_stats':m.ModelStats(),'parameters':str(s.parameters),'workers':1,'seed':seed&0x7fffffff,
            'wall_limit':wall,'deterministic_limit':None,'response_stats':s.ResponseStats()}
