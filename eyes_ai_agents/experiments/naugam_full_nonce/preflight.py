import importlib.util
import itertools
import json
from pysat.solvers import Solver
from encode import HERE,ROOT,build,values,write,sha
from oracle import encrypt,literal_decode,physical_model,scan_cnf

def main():
    spec=importlib.util.spec_from_file_location('ordinary_header_oracle',ROOT/'experiments/naugam_eyes_included/oracle.py')
    ordinary=importlib.util.module_from_spec(spec);spec.loader.exec_module(ordinary)
    settings=[((5,1,1,2),[[0,0]],None,None),((5,1,1,2),[[0,1,1]],None,None),
        ((7,2,1,3),None,[6,1,4,2,0,5,3],[[5,1,2,0,1,2],[6,0,2,1,0,1]])]
    cases=[];rootchecks=0
    for i,(param,rows,key,words)in enumerate(settings):
        if rows is None:rows=encrypt(words,key,param)
        p,d,s,k=param;c,schema=build(rows,param);tag='tiny'+str(i);cnf=write(tag,c,schema)
        valid=[];old_valid=[]
        for trial in itertools.permutations(range(p)):
            rootchecks+=1;pt=literal_decode(rows,trial,param)
            old=ordinary.literal_decode(rows,trial,param)
            if old is not None:old_valid.append(list(trial));assert pt==old
            if pt is None:continue
            truth=values(schema,list(trial),pt);scan_cnf(cnf,truth);physical_model(schema,truth);valid.append(list(trial))
        native=[];roots=[v for bits in schema['root']for v in bits]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                found={abs(v):v>0 for v in solver.get_model()};assert all(v in found for v in range(1,c.n+1))
                truth=bytearray([0]+[int(found[v])for v in range(1,c.n+1)])
                physical=physical_model(schema,truth);native.append(physical['key']);scan_cnf(cnf,truth)
                solver.add_clause([-v if found[v]else v for v in roots])
        assert sorted(native)==sorted(valid)
        if i==0:assert valid and not old_valid
        if i==1:assert not valid
        if key is not None:
            assert key in valid;truth=values(schema,key,words);(HERE/(tag+'_known.bin')).write_bytes(truth)
        cases.append(dict(tag=tag,parameter=param,rows=rows,key=key,words=words,valid_keys=valid,ordinary_valid_keys=old_valid,variables=c.n,clauses=len(c.clauses),cnf_sha256=sha(cnf)))
    result=dict(status='PASS',root_checks=rootchecks,cases=cases,substantial_search=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'preflight.py',HERE/'encode.py',HERE/'oracle.py',ROOT/'experiments/naugam_eyes_included/oracle.py']})
    (HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print('NONCE PREFLIGHT PASS',rootchecks,'roots; counts',[len(c['valid_keys'])for c in cases],flush=True)

if __name__=='__main__':main()
