import itertools as it
import json
import random
import time
from pysat.solvers import Solver
from encode import HERE,ROOT,Circuit,build,values,verify_clauses,write,sha
from oracle import encrypt,literal_decode,physical_model,scan_cnf

def satisfied(clauses,assignment):return all(any(bool(assignment[abs(v)])==(v>0) for v in clause) for clause in clauses)
def truth(model,n):
    assignment=bytearray(n+1)
    for literal in model:
        if abs(literal)<=n:assignment[abs(literal)]=literal>0
    return assignment

def main():
    start=time.monotonic(); local=0
    for kind in ['xor','mux']:
        circuit=Circuit(); args=[circuit.var() for _ in range(2 if kind=='xor' else 3)]; y=getattr(circuit,kind)(*args)
        for setting in it.product([0,1],repeat=len(args)+1):
            assignment=[0,*setting]; expected=setting[0]^setting[1] if kind=='xor' else setting[1] if setting[0] else setting[2]
            assert satisfied(circuit.clauses,assignment)==(setting[-1]==expected); local+=1
    amo=0
    for size in range(1,6):
        circuit=Circuit(); x=[circuit.var() for _ in range(size)]; circuit.exactly_one(x)
        with Solver(name='m22',bootstrap_with=circuit.clauses) as solver:
            for setting in it.product([0,1],repeat=size):
                assert solver.solve(assumptions=[v if b else -v for v,b in zip(x,setting)])==(sum(setting)==1); amo+=1
    cases=[]
    for p,d,s,k,seed in [(5,2,1,2,855000),(7,3,1,3,855001)]:
        rng=random.Random(seed); key=rng.sample(range(p),p); words=[[rng.randrange(k) for _ in range(8 if p==5 else 10)] for _ in range(2)]
        cases.append(dict(parameter=[p,d,s,k],seed=seed,key=key,inputs=words,rows=encrypt(words,key,(p,d,s,k))))
    cases.insert(1,dict(parameter=[5,2,1,2],rows=[[0,0]],negative=True))
    results=[]; total=0
    for i,case in enumerate(cases):
        circuit,schema=build(case['rows'],case['parameter']); cnf=write('tiny'+str(i),circuit,schema); valid=[]; positive=0
        if 'key' in case:
            known=values(schema,case['key'],case['inputs']); verify_clauses(circuit.clauses,known); scan_cnf(cnf,known); physical_model(schema,known)
            (HERE/f'tiny{i}_known.bin').write_bytes(known)
        with Solver(name='m22',bootstrap_with=circuit.clauses) as solver:
            for key in it.permutations(range(case['parameter'][0])):
                if time.monotonic()-start>180:raise RuntimeError('Tiny complete validation budget exceeded')
                total+=1; decoded=literal_decode(case['rows'],key,case['parameter']); assumptions=[]
                for slot,bits in enumerate(schema['root']):assumptions.extend(v if key[slot]>>bit&1 else -v for bit,v in enumerate(bits))
                solved=solver.solve(assumptions=assumptions); assert solved==(decoded is not None),(i,key)
                if solved:
                    assignment=truth(solver.get_model(),schema['variables']); verify_clauses(circuit.clauses,assignment)
                    physical=physical_model(schema,assignment); assert physical['key']==list(key) and physical['inputs']==decoded
                    valid.append(list(key)); positive+=1
        rec=dict(case=i,fixture=case,valid_keys=valid,root_checks=120 if case['parameter'][0]==5 else 5040,
                 variables=schema['variables'],clauses=schema['clauses'],schema_sha256=sha(HERE/f'tiny{i}_schema.json'),cnf_sha256=sha(cnf))
        results.append(rec); print('PREFLIGHT',i,'KEYS',positive,'VARS',rec['variables'],'CLAUSES',rec['clauses'],flush=True)
    assert total==5280
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=results,root_checks=total,local_gate_truth_checks=local,
        exactly_one_assignments=amo,seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'PLAN.md',HERE/'encode.py',HERE/'oracle.py',HERE/'preflight.py']}),indent=2)+'\n')

if __name__=='__main__':main()
