import concurrent.futures as cf,gc,json,shutil,subprocess
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model
from source import generate
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists(),'Do not restart frozen work'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    prior=ROOT/'experiments/naugam_core_block14';copied=['fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','prior_check.py','audit_core.py','source.py']
    for name in copied:assert sha(HERE/name)==sha(prior/name)
    assert sha(HERE/'batch_helper.py')==sha(prior/'check.py')
    foundationpath=ROOT/'experiments/naugam_core_s13/audit.json';foundation=json.loads(foundationpath.read_bytes());assert foundation['status']=='PASS'
    assert next(r for r in foundation['outcomes']if r['tag']=='control')['key_equal']
    for p,v in foundation['hashes'].items():assert sha(ROOT/p)==v,p
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    cp=prior/'coverage.json';coverage=json.loads(cp.read_bytes())
    for p,v in coverage['hashes'].items():assert sha(ROOT/p)==v,p
    previous=next(r for r in coverage['included_cases']if r['parameter']==dict(d=34,s=7))
    assert previous['actual_status']==previous['control_status']=='UNKNOWN'and previous['experiment']=='N880'
    old=ROOT/'experiments/naugam_fixed_origin_s7';oldschema=json.loads((old/'actual_schema.json').read_bytes())
    assert oldschema['parameter']==[83,34,7,41]and sha(HERE/'fixed_core.py')==sha(old/'fixed_core.py')
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036 and actual==oldschema['rows']
    info=json.loads(subprocess.check_output(['docker','info','--format','{{json .}}'],text=True));assert info['NCPU']==24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True);assert binary.split()[0]==BINARY;save('binary.json',dict(sha256=BINARY))
    parameter=[83,34,7,41];source=generate(actual,parameter,892000);save('source.json',source)
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);schemas={}
    for tag,rows in [('actual',actual),('control',source['rows'])]:
        c,z=build(rows,parameter);cnf=write(tag,c,z)
        if tag=='actual':
            assert z['base_variables']==oldschema['base_variables']and z['base_clauses']==oldschema['base_clauses']
            for field in ['root','heads','edges','paths','states']:assert json.loads(json.dumps(z[field]))==oldschema[field]
            assert z['operations'][:z['base_operations']]==oldschema['operations'][:oldschema['base_operations']]
            with (old/'actual.cnf').open('rb')as a,cnf.open('rb')as b:
                next(a);next(b)
                for _ in range(z['base_clauses']):assert a.readline()==b.readline()
            save('old_physical_prefix.json',dict(clauses=z['base_clauses'],variables=z['base_variables'],states=len(z['states']),
                all_physical_prefix_bytes_identical=True,old_full_cnf_sha256=sha(old/'actual.cnf'),old_auxiliary_channels_not_copied=True))
        else:
            t=values(z,source['key'],source['words']);certificate=scan_cnf(cnf,t);phys=physical_model(z,t)
            assert phys['key']==source['key']and phys['inputs']==source['words']
            (HERE/'control_known.bin').write_bytes(t);save('control_known.json',dict(certificate=certificate,states=phys['states_checked']))
        schemas[tag]=z;shutil.copyfile(cnf,inputs/(tag+'.cnf'));print('BUILT',tag,z['variables'],z['clauses'],flush=True);del c;gc.collect()
    assert schemas['actual']['paths']==schemas['control']['paths']
    assert [(b['panels'],b['prefix'])for b in schemas['actual']['cores']]==[(b['panels'],b['prefix'])for b in schemas['control']['cores']]
    save('manifest.json',dict(parameter=parameter,copied=copied,previous_coverage_sha256=sha(cp),old_attempt=previous,
        source_hashes=dict(key=digest(source['key']),words=digest(source['words']),rows=digest(source['rows'])),
        exposure='samefullactual/preexposed/sourceactual54/fullfitnoholdout',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[cp,foundationpath,corpus,old/'actual_schema.json',old/'actual.cnf',HERE/'source.py',HERE/'source.json',HERE/'old_physical_prefix.json']}))
    print('OLD PHYSICAL PREFIX AND NEW FULL KNOWN CERTIFICATE PASS BEFORE FIT',flush=True)
    smokes=[]
    for tag in ['tiny14','tiny1','tiny15']:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        case=next(r for r in pre['cases']if r['tag']==tag);assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes);outcomes=[]
    with cf.ThreadPoolExecutor(max_workers=2)as pool:
        jobs={pool.submit(invoke,tag,600,660):tag for tag in ['actual','control']}
        for future in cf.as_completed(jobs):
            tag=jobs[future];rec=future.result()
            if rec['status']=='SATISFIABLE':
                rec['validation']=sat_check(tag,schemas[tag])
                if tag=='control':
                    phys=rec['validation']['physical'];rec.update(key_equal=phys['key']==source['key'],heads_equal=phys['inputs']==source['words'])
            if tag=='control':assert rec['status']!='UNSATISFIABLE','Contradicts known full positive'
            outcomes.append(dict(kind=tag,native=rec));save('progress.json',outcomes);print('TERMINAL',tag,rec['status'],rec['seconds'],flush=True)
    files=[HERE/name for name in ['PLAN.md']+copied+['batch_helper.py','preflight.json','manifest.json','old_physical_prefix.json','source.json','run.py','native.py','native_preflight.json']]
    files+=list(HERE.glob('*_schema.json'))+list(HERE.glob('*.cnf'))
    save('result.json',dict(status='TERMINAL',image=IMAGE,binary=BINARY,actual_cells=1036,parameter=parameter,revisit='N880samephysicalmodel/newprovedheadwordchannels',
        outcomes=sorted(outcomes,key=lambda r:r['kind']),hashes={str(p.relative_to(ROOT)):sha(p)for p in files}))
if __name__=='__main__':main()
