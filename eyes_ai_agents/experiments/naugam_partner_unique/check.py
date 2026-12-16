import itertools,json,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf
import core_check,source_auditor

def exact(tag):
    base=core_check.exact(tag);z=json.loads((HERE/(tag+'_schema.json')).read_bytes());expected=[]
    channels={c['panel']:dict(c['tests'])for c in z['causal']['channels']}
    codes=sorted({code for tests in channels.values()for code in tests})
    for code in codes:
        panels=sorted(i for i,tests in channels.items()if code in tests)
        for i in panels:
            for j in panels:
                if i<j and z['rows'][i][0]!=z['rows'][j][0]:expected.append([code,i,j,channels[i][code],channels[j][code]])
    assert expected==z['partner_uniqueness']
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        next(stream)
        for _ in range(z['uniqueness_base_clauses']):assert stream.readline()
        for code,i,j,a,b in expected:assert list(map(int,stream.readline().split()))==[-a,-b,0]
        assert not stream.read()
    assert base['clauses']==z['uniqueness_base_clauses']and z['clauses']==base['clauses']+len(expected)and z['unique_added_clauses']==len(expected)
    return dict(tag=tag,variables=z['variables'],old_clauses=base['clauses'],added_binary_clauses=len(expected),clauses=z['clauses'],new_variables=0)

def old_prefix(tag,parent):
    old=json.loads((parent/(tag+'_schema.json')).read_bytes());z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    for field,v in old.items():
        if field not in ['clauses','cnf_sha256']:assert z[field]==v,field
    assert sha(parent/(tag+'.cnf'))==old['cnf_sha256']and z['uniqueness_base_clauses']==old['clauses']
    with (parent/(tag+'.cnf')).open('rb')as a,(HERE/(tag+'.cnf')).open('rb')as b:
        next(a);next(b);count=0
        for line in a:assert line==next(b);count+=1
    assert count==old['clauses']
    return dict(tag=tag,all_inherited_bytes_equal=True,clauses=count,variables=old['variables'],states=len(old['states']))

def small():
    from pysat.solvers import Solver
    from pysat.formula import CNF
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    count=0;formulas=[]
    for rec in pre['cases']:
        expected=[]
        for key in itertools.permutations(range(rec['parameter'][0])):
            count+=1
            if core_check.stationary(rec['rows'],key,rec['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys'];tag=rec['tag'];formulas.append(exact(tag));z=json.loads((HERE/(tag+'_schema.json')).read_bytes());found=[]
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
            while solver.solve():
                m={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[m[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(tag+'.cnf'),truth);found.append(physical_model(z,truth)['key']);solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
    assert count==20520
    z=json.loads((HERE/'tiny6_schema.json').read_bytes());from encode import values
    truth=values(z,list(range(7)),[[6,0],[6,0],[3,2],[3,2]]);c={v['panel']:dict(v['tests'])for v in z['causal']['channels']}
    assert truth[c[0][1]]and truth[c[1][1]]and not any(i==0 and j==1 for code,i,j,a,b in z['partner_uniqueness'])
    formulas.append(exact('sharp83'));z=json.loads((HERE/'sharp83_schema.json').read_bytes());truth=(HERE/'sharp83_known.bin').read_bytes();scan_cnf(HERE/'sharp83.cnf',truth);physical_model(z,truth)
    return dict(status='PASS',root_permutations=count,formulas=formulas,duplicate_nonce_positive_preserved=True,old83_resync_preserved=True)

def old_attempt():
    parent=ROOT/'experiments/naugam_nonce_resync_s8';audit=json.loads((parent/'audit.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    result=json.loads((parent/'result.json').read_bytes());assert not result['strict_gate']and not result['actual_run']and len(result['outcomes'])==1 and result['outcomes'][0]['status']=='UNKNOWN'
    for p,v in result['hashes'].items():assert sha(ROOT/p)==v,p
    for name in ['bare_core.py','bare_oracle.py']:assert sha(HERE/name)==sha(parent/name)
    assert sha(HERE/'causal_core.py')==sha(parent/'encode.py')and sha(HERE/'causal_oracle.py')==sha(parent/'oracle.py')and sha(HERE/'source_auditor.py')==sha(parent/'check.py')
    expected=(parent/'core_check.py').read_text().replace("assert not stream.read()and count==z['clauses']and nv==z['variables']+1","assert count==z['uniqueness_base_clauses']and nv==z['variables']+1")
    assert (HERE/'core_check.py').read_text()==expected
    return dict(experiment='N899',control_status='UNKNOWN',actual_status='UNRUN',underlying_old_N869_actual='UNKNOWN',audit_sha256=sha(parent/'audit.json'),old_result_sha256=sha(parent/'result.json'))

def source_identity():
    parent=ROOT/'experiments/naugam_nonce_resync_s8'
    assert sha(HERE/'source.json')==sha(parent/'source.json')and sha(HERE/'control_known.bin')==sha(parent/'control_known.bin')
    cert=source_auditor.source_certificate();z=json.loads((HERE/'control_schema.json').read_bytes());assert z['variables']==709184 and z['unique_added_clauses']==126
    return cert

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for p,v in r['hashes'].items():assert sha(ROOT/p)==v,p
    history=old_attempt();pre=small();source=source_identity();parent=ROOT/'experiments/naugam_nonce_resync_s8'
    prefixes=[old_prefix(tag,parent)for tag in ['control','actual']];formulas=[exact(tag)for tag in ['control','actual']]
    assert [z['added_binary_clauses']for z in formulas]==[126,291]
    for rec in r['smokes']:core_check.native(rec)
    src=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in r['outcomes']:
        report,physical=core_check.native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if physical is not None:report.update(key_equal=physical['key']==src['key'],heads_equal=physical['inputs']==src['words']);gate=report['key_equal']and report['heads_equal']
        elif report['tag']=='actual':assert gate
        reports.append(report)
    assert r['strict_gate']==gate and r['actual_run']==gate and len(reports)==1+int(gate)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes());assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
    files=[HERE/name for name in ['PLAN.md','check.py','preflight.json','result.json','source.json','control_known.bin','before_native.json','manifest.json','setup_correction.json']]+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',old_attempt=history,small=pre,source=source,byte_identical_prefixes=prefixes,formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=audit['seconds'])))
if __name__=='__main__':main()
