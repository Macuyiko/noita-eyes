import json,time
from encode import HERE,ROOT,sha,digest
import audit_core,prior_check
from batch_helper import regenerate
from oracle import scan_cnf,physical_model

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes());assert result['status']=='TERMINAL'
    manifest=json.loads((HERE/'manifest.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for obj in[result,manifest,pre]:
        for p,v in obj['hashes'].items():assert sha(ROOT/p)==v,p
    prior=ROOT/'experiments/naugam_core_block14'
    for name in manifest['copied']:assert sha(HERE/name)==sha(prior/name)
    assert sha(HERE/'batch_helper.py')==sha(prior/'check.py')
    old=ROOT/'experiments/naugam_fixed_origin_s7';original=json.loads((old/'actual_schema.json').read_bytes())
    assert original['parameter']==[83,34,7,41]
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    assert actual==original['rows']and sum(map(len,actual))==1036
    schema=json.loads((HERE/'actual_schema.json').read_bytes());assert schema['rows']==actual and schema['parameter']==original['parameter']
    for field in ['root','heads','edges','paths','states']:assert schema[field]==original[field]
    assert schema['base_variables']==original['base_variables']and schema['base_clauses']==original['base_clauses']
    assert schema['operations'][:schema['base_operations']]==original['operations'][:original['base_operations']]
    with (old/'actual.cnf').open('rb')as a,(HERE/'actual.cnf').open('rb')as b:
        next(a);next(b)
        for _ in range(schema['base_clauses']):assert a.readline()==b.readline()
    prefix=json.loads((HERE/'old_physical_prefix.json').read_bytes());assert prefix['all_physical_prefix_bytes_identical']and prefix['clauses']==3372038
    cp=json.loads((prior/'coverage.json').read_bytes());oldstatus=next(r for r in cp['included_cases']if r['parameter']==dict(d=34,s=7))
    assert oldstatus==manifest['old_attempt']and oldstatus['actual_status']=='UNKNOWN'and oldstatus['experiment']=='N880'
    source=json.loads((HERE/'source.json').read_bytes());key,words,records=regenerate(actual,[83,34,7,41],892000)
    assert source['seed']==892000 and key==source['key']and words==source['words']and records==source['construction']
    assert {c for row in source['rows']for c in row}==set(range(83))and all(row[:6]==target[:6]for row,target in zip(source['rows'],actual))
    assert prior_check.stationary(source['rows'],key,[83,34,7,41])==words
    assert manifest['source_hashes']==dict(key=digest(key),words=digest(words),rows=digest(source['rows']))
    exacts=[audit_core.exact(tag)for tag in ['actual','control']]
    control=json.loads((HERE/'control_schema.json').read_bytes());truth=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',truth)
    physical=physical_model(control,truth);assert physical['key']==key and physical['inputs']==words
    assert audit_core.extract(actual)==audit_core.extract(source['rows'])and schema['paths']==control['paths']
    for rec in json.loads((HERE/'native_preflight.json').read_bytes()):prior_check.native(rec)
    reports=[]
    for rec in result['outcomes']:
        report,phys=prior_check.native(rec['native'])
        assert report['workers_with_conflicts']==16
        if rec['kind']=='control'and phys is not None:
            report.update(key_equal=phys['key']==key,heads_equal=phys['inputs']==words)
            assert report['key_equal']==rec['native']['key_equal']and report['heads_equal']==rec['native']['heads_equal']
        if rec['kind']=='control':assert report['status']!='UNSATISFIABLE'
        reports.append(report)
    paths=[HERE/name for name in ['check.py','result.json','manifest.json','preflight.json','old_physical_prefix.json','source.json','control_known.bin']]
    paths+=list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',old_attempt_preserved=oldstatus,identical_physical_clauses=3372038,identical_physical_states=1037,
        reused_semantic_tests=dict(root_permutations=31440,abstract_heads=512),exact_new_formulas=exacts,outcomes=reports,
        new_control_actual_prefix_match=54,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',outcomes=reports,seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
