import itertools,random,time
from ortools.sat.python import cp_model
import model
from common import *
def valid(ring,q,rows):
    _,traces=decode(ring,q,rows);return all(t[3] and t[1]<len(q) for trace in traces for t in trace)
def tinyencode(ring,order,texts):
    rows=[]
    for text in texts:
        total=0;row=[]
        for char in text:
            d=next(d for d in range(1,len(ring)+1) if ring[(total+d)%len(ring)]==char);total+=d;row.append(order[total%len(order)])
        rows.append(row)
    return rows
def tinyvalid(ring,q,rows):
    for row in rows:
        ip=0;op=0
        for raw in row:
            d=(q[raw]-op)%len(q) or len(q);dest=(ip+d)%len(ring);char=ring[dest]
            if d>=len(q) or d>len(ring) or any(ring[(ip+k)%len(ring)]==char for k in range(1,d)):return False
            ip=dest;op=q[raw]
    return True
def main():
    started=time.monotonic();equations=0
    for N in range(2,6):
        for q in itertools.permutations(range(N)):
            h=q[0];r=[(v-h)%N for v in q];assert r[0]==0 and sorted(r)==list(range(N)) and [(v+h)%N for v in r]==list(q)
            for a in range(N):
                assert (r[a]+h)%N==q[a];equations+=1
                for b in range(N):assert (r[b]-r[a])%N==(q[b]-q[a])%N;equations+=1
    rng=random.Random(seed('tiny-oracles'));oracles=[]
    for i in range(32):
        ring=[rng.randrange(2) for _ in range(5)];order=rng.sample(range(3),3);truth=[order.index(v) for v in range(3)]
        if i%2==0:
            texts=[]
            for _ in range(2):
                ip=0;text=[]
                for _ in range(4):
                    legal=[c for c in set(ring) if next(d for d in range(1,6) if ring[(ip+d)%5]==c)<3];char=rng.choice(sorted(legal));d=next(d for d in range(1,6) if ring[(ip+d)%5]==char);ip=(ip+d)%5;text.append(char)
                texts.append(text)
            rows=tinyencode(ring,order,texts);assert tinyvalid(ring,truth,rows)
        else:rows=[[rng.randrange(3) for _ in range(4)] for _ in range(2)]
        compatible=[list(q) for q in itertools.permutations(range(3)) if tinyvalid(ring,q,rows)];m,r,h,paths,_=model.build(rows,ring,3)
        # Impossible duplicate-relative hint is deliberately SOFT.
        for v in r:m.AddHint(v,0)
        m.AddHint(h,0);assert m.Validate()=='';solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=10;solver.parameters.repair_hint=True;solver.parameters.hint_conflict_limit=10000;status=solver.Solve(m)
        assert status in [cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.INFEASIBLE] and bool(compatible)==(status!=cp_model.INFEASIBLE)
        q=[(solver.Value(v)+solver.Value(h))%3 for v in r] if compatible else None
        if compatible:assert q in compatible
        if i%2==0:assert truth in compatible
        oracles.append(dict(ring=ring,rows=rows,valid_positive=i%2==0,true_q=truth if i%2==0 else None,compatible=compatible,status=solver.StatusName(status),q=q,model_proto_sha256=model.proto_hash(m)))
    m,_,_,_,_=model.build([[0,1,2]],source_ring());solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=0;status=solver.Solve(m);assert status==cp_model.UNKNOWN
    save(HERE/'preflight.json',dict(status='PASS_PHASE_EQUIVALENCE_AND_SOFT_HINT_TINY_ORACLES',modular_equations=equations,oracles=oracles,valid_tiny_positives=16,zero_limit_status=solver.StatusName(status),code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','common.py','preflight.py']},seconds=time.monotonic()-started));print(json.dumps({k:v for k,v in read(HERE/'preflight.json').items() if k!='oracles'},indent=2))
if __name__=='__main__':main()
