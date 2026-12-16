import itertools
import json
from pysat.solvers import Solver
from encode import HERE,ROOT,build,values,sha
from oracle import encrypt,literal_decode,physical_model

def main():
    reports=[];checked=0
    for s in range(5):
        param=(5,(2-s)%5,s,2);key=[3,1,4,0,2];words=[[0,1,0,1,1,0],[1,0,0,1,0,1]]
        for bad in (False,True):
            rows=[[0,0]]if bad else encrypt(words,key,param)
            circuit,schema=build(rows,param);valid=[]
            for trial in itertools.permutations(range(5)):
                checked+=1;pt=literal_decode(rows,trial,param)
                if pt is None:continue
                truth=values(schema,list(trial),pt)
                assert all(any(bool(truth[abs(v)])==(v>0)for v in cl)for cl in circuit.clauses)
                physical_model(schema,truth);valid.append(list(trial))
            projected=[];rootvars=[v for bits in schema['root']for v in bits]
            with Solver(name='cadical195',bootstrap_with=circuit.clauses)as solver:
                while solver.solve():
                    found={abs(v):v>0 for v in solver.get_model()};assert all(v in found for v in range(1,circuit.n+1))
                    truth=bytearray([0]+[int(found[v])for v in range(1,circuit.n+1)])
                    physical=physical_model(schema,truth);projected.append(physical['key'])
                    solver.add_clause([-v if found[v]else v for v in rootvars])
            assert sorted(projected)==sorted(valid)
            reports.append(dict(parameter=param,bad=bad,rows=rows,valid_keys=valid,variables=circuit.n,clauses=len(circuit.clauses)))
    record=dict(status='PASS',root_checks=checked,cases=reports,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'preflight.py',HERE/'encode.py',HERE/'oracle.py']})
    (HERE/'preflight.json').write_text(json.dumps(record,indent=2)+'\n');print('PREFLIGHT PASS',checked,'root candidates across all five p5 offsets, positive/negative sets.')

if __name__=='__main__':main()
