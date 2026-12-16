import itertools,json,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf
import optional_check,prior_check
from source_check import regenerate
from native_check import native

def exact(tag):
    base=optional_check.exact(tag);z=json.loads((HERE/(tag+'_schema.json')).read_bytes());extra=0
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        next(stream)
        for _ in range(z['optional_core_clauses']):assert stream.readline()
        for block in z['cores']:
            for t,code in enumerate(block['prefix']):
                if not t or code in block['prefix'][:t]:continue
                old=block['steps'][t-1];cur=block['steps'][t]
                for i,panel in enumerate(block['panels']):
                    head=z['heads'][z['paths'][panel][t+1]]
                    for h,v in enumerate(cur['main']):
                        expected=[-old['alive'][i],-v,-head[h],cur['alive'][i],0]
                        assert list(map(int,stream.readline().split()))==expected;extra+=1
        assert extra==z['maximal_added_clauses']and z['horizon_base_clauses']==z['optional_core_clauses']+extra
    return dict(tag=tag,variables=z['variables'],clauses=z['horizon_base_clauses'],maximal_added=extra,optional_checked=base['clauses'])

def small():
    from pysat.solvers import Solver
    from pysat.formula import CNF
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    old=ROOT/'experiments/naugam_maximal_core'
    for name in pre['byte_copied_tiny_files']:assert sha(HERE/name)==sha(old/name)
    count=0;reports=[]
    for rec in pre['cases']:
        expected=[]
        for key in itertools.permutations(range(9)):
            count+=1
            if prior_check.stationary(rec['rows'],key,rec['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys'];tag=rec['tag'];reports.append(exact(tag));z=json.loads((HERE/(tag+'_schema.json')).read_bytes());found=[]
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
            while solver.solve():
                model={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[model[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(tag+'.cnf'),truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
    assert count==725760
    return dict(status='PASS',independent_stationary_roots=count,SAT_projected_sets=reports,reused_roots=pre['reused_roots'],reused_arrays=pre['reused_pure_arrays'])

def inventory():
    path=ROOT/'experiments/naugam_offsets/reset_result.json';data=json.loads(path.read_bytes())
    for p,v in data['hashes'].items():assert sha(ROOT/p)==v,p
    cases=sorted([r for r in data['results']['raw0_gap0']if r['status']=='open'and(r['d']+r['s'])%83==37],key=lambda r:(r['s'],r['d']))
    assert len(cases)==65 and cases[0]==dict(d=36,s=1,k=37,status='open')
    return cases

def source_certificate():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    source=json.loads((HERE/'source.json').read_bytes());key,words,records=regenerate(actual,[83,36,1,37],894000)
    assert source['parameter']==[83,36,1,37]and source['seed']==894000
    assert key==source['key']and words==source['words']and records==source['construction']
    assert prior_check.stationary(source['rows'],key,source['parameter'])==words
    assert {c for row in source['rows']for c in row}==set(range(83))and all(row[:6]==r[:6]for row,r in zip(source['rows'],actual))
    assert not any(a==b for row in source['rows']for a,b in zip(row,row[1:]))
    z=json.loads((HERE/'control_schema.json').read_bytes());assert z['rows']==source['rows']and z['parameter']==[83,36,1,37]
    assert sum(map(len,z['rows']))==1036 and len(z['states'])==1037
    truth=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',truth);phys=physical_model(z,truth);assert phys['key']==key and phys['inputs']==words
    return dict(key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(source['rows']),states=1037)

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='TERMINAL'
    for p,v in result['hashes'].items():assert sha(ROOT/p)==v,p
    assert result['parameter']==[83,36,1,37];cases=inventory();small_report=small();source_info=source_certificate();formulas=[exact('control')]
    for rec in result['smokes']:native(rec)
    source=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in result['outcomes']:
        report,physical=native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if physical is not None:
                report.update(key_equal=physical['key']==source['key'],heads_equal=physical['inputs']==source['words']);gate=report['key_equal']and report['heads_equal']
        elif report['tag']=='actual':
            assert gate;formulas.append(exact('actual'));z=json.loads((HERE/'actual_schema.json').read_bytes())
            raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
        reports.append(report)
    assert result['strict_gate']==gate and result['actual_run']==gate and len(reports)==1+int(gate)
    files=[HERE/name for name in ['PLAN.md','check.py','result.json','preflight.json','source.json','control_known.bin','manifest.json','native_check.py','before_native.json']]
    files+=list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',scope=[83,36,1,37],first_of_necessary_survivors=65,small=small_report,source=source_info,exact_formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=audit['seconds'])))
if __name__=='__main__':main()
