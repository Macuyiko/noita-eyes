import itertools,random,time
from ortools.sat.python import cp_model
import model
from common import *
def valid(ring,q,rows):
    _,traces=decode(ring,q,rows);return all(t[3] and t[1]<len(q) for trace in traces for t in trace)
def main():
    started=time.monotonic();words=0;cells=0;gapchecks=0
    for L in range(1,6):
        for ring in itertools.product(range(2),repeat=L):
            G=model.backward(ring)
            for before in range(L):
                for d in range(1,L+1):
                    dest=(before+d)%L;allowed=all(ring[(before+k)%L]!=ring[dest] for k in range(1,d));assert allowed==(d<=G[dest]);gapchecks+=1
            for N in range(2,5):
                for order in itertools.permutations(range(N)):
                    q=[order.index(v) for v in range(N)]
                    for text in itertools.product(sorted(set(ring)),repeat=3):
                        rows,trace=encode(ring,order,[text])
                        if any(t[1]>=N for t in trace[0]):continue
                        decoded,inferred=decode(ring,q,rows);assert decoded==[list(text)] and all(t[3] for t in inferred[0]);assert [[t[:3] for t in tr] for tr in inferred]==trace;words+=1;cells+=3
    rng=random.Random(seed('tiny-oracles'));oracles=[]
    for i in range(32):
        ring=[rng.randrange(2) for _ in range(5)];order=rng.sample(range(3),3)
        if i%2==0:
            texts=[[rng.choice(ring) for _ in range(4)] for _ in range(2)];rows,_=encode(ring,order,texts)
        else:rows=[[rng.randrange(3) for _ in range(4)] for _ in range(2)]
        compatible=[list(q) for q in itertools.permutations(range(3)) if valid(ring,q,rows)]
        m,q,paths,counts=model.build(rows,ring,3);assert m.Validate()=='';solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=10;status=solver.Solve(m)
        assert status in [cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.INFEASIBLE] and bool(compatible)==(status!=cp_model.INFEASIBLE)
        recovered=[solver.Value(v) for v in q] if compatible else None
        if compatible:assert recovered in compatible
        oracles.append(dict(ring=ring,rows=rows,compatible=compatible,status=solver.StatusName(status),key=recovered,model_hash=model.proto_hash(m)))
    ring=source_ring();m,_,_,_=model.build([[0,1,2]],ring);solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=0;status=solver.Solve(m);assert status==cp_model.UNKNOWN
    result=dict(status='PASS_MECHANICS_AND_TINY_CP_NOT_FULL_RECOVERY',word_cases=words,physical_cells=cells,backward_gap_equivalences=gapchecks,oracles=oracles,zero_limit_status=solver.StatusName(status),code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','common.py','preflight.py']},seconds=time.monotonic()-started)
    save(HERE/'preflight.json',result);print(json.dumps({k:v for k,v in result.items() if k!='oracles'},indent=2))
if __name__=='__main__':main()
