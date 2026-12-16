"""Native/exhaustive comparison of newly added selector equalities."""
import json
import random
from pathlib import Path
from ortools.sat.python import cp_model
import engine

ALIGN=[(0,1,1,2,4),(1,5,2,4,4),(0,6,0,9,3)]


def main():
    rng=random.Random(2026103081);cases=[]
    for i in range(32):
        if i%2==0:
            deck=rng.sample(range(4),4);k=rng.choice([1,2]);S=[0,3]
            plain=engine.copy_plain([[rng.randrange(2) for _ in range(12)] for _ in range(3)],ALIGN)
            rows=[]
            for p in plain:
                d=list(deck);row=[]
                for x in p:c=d.pop(S[x]);d.insert(k,c);row.append(c)
                rows.append(row)
        else:
            rows=[]
            for _ in range(3):
                row=[rng.randrange(4)]
                for _ in range(11):row.append(rng.choice([x for x in range(4) if x!=row[-1]]))
                rows.append(row)
        truth=engine.oracle(rows,ALIGN)
        m,p,k,active,slots,counts=engine.build(rows,4,2,ALIGN)
        solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=60
        status=solver.Solve(m)
        assert status in [cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.INFEASIBLE]
        sat=status in [cp_model.OPTIMAL,cp_model.FEASIBLE]
        assert sat==truth
        key=None
        if sat:
            deck=[None]*4
            for c,v in enumerate(p):deck[solver.Value(v)]=c
            depth=solver.Value(k);support=[j for j,v in enumerate(active) if solver.Value(v)]
            values=[engine.literal(deck,depth,r) for r in rows]
            assert len(support)<=2 and depth not in support
            assert all(v and set(v)<=set(support) for v in values)
            assert all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in ALIGN)
            key={'deck':deck,'depth':depth,'active':support,'slots':values}
        cases.append({'index':i,'rows':rows,'oracle':truth,'status':solver.StatusName(status),'key':key,
                      'model_proto_text_sha256':engine.hashlib.sha256(str(m.Proto()).encode()).hexdigest()})
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump({'alignments':ALIGN,'cases':cases},f,indent=2)
    print('PASS',sum(c['oracle'] for c in cases),'SAT',sum(not c['oracle'] for c in cases),'UNSAT exact tiny equality oracles.')


if __name__=='__main__':main()
