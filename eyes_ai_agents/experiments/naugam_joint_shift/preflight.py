import itertools
import json
from pysat.solvers import Solver
from encode import HERE,ROOT,Circuit,addmod,build,evaluate,values,write,sha
from oracle import number,encrypt,decode,physical_model,scan_cnf

def main():
    arithmetic=0
    for p in (3,5,7,29,83):
        w=(p-1).bit_length();c=Circuit();a=[c.new()for _ in range(w)];b=[c.new()for _ in range(w)]
        c.upper(a,p-1);c.upper(b,p-1);out=addmod(c,a,b,p)
        for x,y in itertools.product(range(p),repeat=2):
            assignment={v:x>>j&1 for j,v in enumerate(a)};assignment.update({v:y>>j&1 for j,v in enumerate(b)})
            truth=evaluate(c,assignment);assert number(out,truth)==(x+y)%p
            assert all(any(bool(truth[abs(v)])==(v>0)for v in cl)for cl in c.clauses)
            arithmetic+=1
    configs=[(5,0,[3,1,4,0,2],[[0,1,0,1,1,0],[1,0,1,1,0,0]]),
             (5,None,None,None),(7,2,[6,1,4,2,0,5,3],[[0,2,1,0,2,0,1,2],[0,1,2,1,0,2,2,1]])]
    cases=[];rootchecks=0
    for i,(p,s,key,words)in enumerate(configs):
        k=p//2;rows=[[0,0]]if s is None else encrypt(words,key,(p,(k-s)%p,s,k))
        c,schema=build(rows,(p,k));tag='tiny'+str(i);path=write(tag,c,schema)
        feasible=[]
        for candidate in itertools.permutations(range(p)):
            for shift in range(p):
                rootchecks+=1;inputs=decode(rows,candidate,p,k,shift)
                if inputs is None:continue
                truth=values(schema,list(candidate),shift);scan_cnf(path,truth);physical=physical_model(schema,truth)
                assert physical['inputs']==inputs;feasible.append([list(candidate),shift])
        projected=[];primaries=[v for bits in schema['root']for v in bits]+list(schema['shift'])
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                model=solver.get_model();found={abs(v):v>0 for v in model};assert all(v in found for v in range(1,c.variables+1))
                truth=bytearray([0]+[int(found[v])for v in range(1,c.variables+1)])
                physical=physical_model(schema,truth);scan_cnf(path,truth)
                projected.append([physical['key'],physical['shift']])
                solver.add_clause([-v if found[v]else v for v in primaries])
        assert sorted(projected)==sorted(feasible)
        if key is not None:
            truth=values(schema,key,s);(HERE/(tag+'_known.bin')).write_bytes(truth)
            assert [key,s]in feasible
        cases.append(dict(tag=tag,p=p,k=k,rows=rows,key=key,shift=s,words=words,feasible=feasible,cnf_sha256=sha(path),variables=c.variables,clauses=c.count))
    record=dict(status='PASS',arithmetic_cases=arithmetic,root_shift_checks=rootchecks,cases=cases,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'circuit.py',HERE/'encode.py',HERE/'oracle.py',HERE/'preflight.py']})
    (HERE/'preflight.json').write_text(json.dumps(record,indent=2)+'\n')
    print('PREFLIGHT PASS',arithmetic,'arithmetic cases',rootchecks,'root/shift candidates; feasible counts',[len(x['feasible'])for x in cases],flush=True)

if __name__=='__main__':main()
