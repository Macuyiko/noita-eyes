import itertools,json,shutil,time
from pysat.solvers import Solver
from encode import HERE,ROOT,sha,build,values,write,verify_clauses
from oracle import literal_decode,encrypt,physical_model

def main():
    start=time.perf_counter();assert not(HERE/'preflight.json').exists()
    parent=ROOT/'experiments/naugam_maximal_core';old=json.loads((parent/'preflight.json').read_bytes());audit=json.loads((parent/'audit.json').read_bytes())
    assert old['status']==audit['status']=='PASS'and old['root_permutations']==31440 and len(old['pure'])==512
    for p,v in old['hashes'].items():assert sha(ROOT/p)==v,p
    for name in ['fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','nested_core.py','nested_oracle.py','encode.py','oracle.py']:assert sha(HERE/name)==sha(parent/name)
    copies=[]
    for pattern in ['tiny*.cnf','tiny*_schema.json']:
        for path in parent.glob(pattern):shutil.copyfile(path,HERE/path.name);copies.append(path.name)
    parameter=[9,2,1,3];key=list(range(9));words=[[i,0,1,2,0,2,1,0,0,2]for i in range(3)];positive=encrypt(words,key,parameter)
    negative=[row[:]for row in positive];negative[0].append(negative[0][-1]);records=[];total=0
    for tag,rows,valid in [('tiny16',positive,True),('tiny17',negative,False)]:
        c,z=build(rows,parameter);write(tag,c,z);expected=[]
        for candidate in itertools.permutations(range(9)):
            total+=1;decoded=literal_decode(rows,candidate,parameter)
            if decoded is not None:
                expected.append(list(candidate));truth=values(z,candidate,decoded);verify_clauses(c.clauses,truth);physical_model(z,truth)
        assert bool(expected)==valid;found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                verify_clauses(c.clauses,truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        records.append(dict(tag=tag,parameter=parameter,rows=rows,valid_keys=expected,valid=valid));print(tag,len(expected),'keys',flush=True)
    assert total==725760
    paths=[parent/'preflight.json',parent/'audit.json']+[HERE/name for name in ['PLAN.md','preflight.py','fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','nested_core.py','nested_oracle.py','encode.py','oracle.py']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    report=dict(status='PASS',new_root_permutations=total,cases=records,reused_roots=31440,reused_pure_arrays=512,byte_copied_tiny_files=copies,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print('PREFLIGHT PASS',report['seconds'],flush=True)
if __name__=='__main__':main()
