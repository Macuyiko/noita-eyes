import concurrent.futures as cf,gc,json,shutil,subprocess
import prior_core
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model
from source import generate
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists(),'Do not rerun frozen cases'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    prior=ROOT/'experiments/naugam_opening_s12'
    copied={'fixed_core.py':'fixed_core.py','base_oracle.py':'base_oracle.py','prior_core.py':'encode.py','prior_oracle.py':'oracle.py'}
    for a,b in copied.items():assert sha(HERE/a)==sha(prior/b)
    foundationpath=ROOT/'experiments/naugam_opening_s10/audit.json';foundation=json.loads(foundationpath.read_bytes())
    assert foundation['status']=='PASS'and next(r for r in foundation['outcomes']if r['tag']=='control')['key_equal']
    for path,value in foundation['hashes'].items():assert sha(ROOT/path)==value
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    cp=prior/'coverage.json';coverage=json.loads(cp.read_bytes())
    for path,value in coverage['hashes'].items():assert sha(ROOT/path)==value
    assert coverage['remaining_order'][0]==dict(d=28,s=13)
    info=json.loads(subprocess.check_output(['docker','info','--format','{{json .}}'],text=True));assert info['NCPU']==24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY;save('binary.json',dict(sha256=BINARY))
    source=generate(actual);save('source.json',source)
    save('manifest.json',dict(parameter=[83,28,13,41],previous_coverage_sha256=sha(cp),source_seed=890000,copied=copied,
        source_key_sha256=digest(source['key']),source_words_sha256=digest(source['words']),source_rows_sha256=digest(source['rows']),
        source_used_actual_prefix=54,previous_exposure='allactual/intentional54cell source match/noholdout',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,cp,foundationpath,HERE/'source.py',HERE/'source.json']}))
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);schemas={}
    for tag,rows in [('actual',actual),('control',source['rows'])]:
        c,z=build(rows,[83,28,13,41]);before,bz=prior_core.build(rows,[83,28,13,41])
        assert c.clauses[:len(before.clauses)]==before.clauses
        for field in ['root','heads','edges','paths','states','opening_groups','majority_channels']:assert z[field]==bz[field]
        assert z['operations'][:len(bz['operations'])]==bz['operations'];del before,bz;gc.collect()
        cnf=write(tag,c,z)
        if tag=='control':
            truth=values(z,source['key'],source['words']);certificate=scan_cnf(cnf,truth);phys=physical_model(z,truth)
            assert phys['key']==source['key']and phys['inputs']==source['words']
            (HERE/'control_known.bin').write_bytes(truth);save('control_known.json',dict(certificate=certificate,states=phys['states_checked']))
        shutil.copyfile(cnf,inputs/(tag+'.cnf'));schemas[tag]=z
        print('BUILT',tag,z['variables'],z['clauses'],'cores',[(b['panels'],b['prefix'])for b in z['cores']],flush=True);del c;gc.collect()
    assert schemas['actual']['paths']==schemas['control']['paths']
    assert [(b['panels'],b['prefix'])for b in schemas['actual']['cores']]==[(b['panels'],b['prefix'])for b in schemas['control']['cores']]
    print('ALL KNOWN AUGMENTED CLAUSES AND PHYSICAL STATES PASS BEFORE FIT',flush=True)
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
            if tag=='control':assert rec['status']!='UNSATISFIABLE','Contradicts known full source'
            outcomes.append(dict(kind=tag,native=rec));save('progress.json',outcomes)
            print('TERMINAL',tag,rec['status'],rec['seconds'],flush=True)
    outcomes.sort(key=lambda r:r['kind'])
    files=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','preflight.py','preflight.json','source.py','source.json','manifest.json','run.py','native.py','native_preflight.json','oracle_correction.json','preflight_initial.py']]
    files+=list(HERE.glob('*_schema.json'))+list(HERE.glob('*.cnf'))
    save('result.json',dict(status='TERMINAL',image=IMAGE,binary=BINARY,actual_cells=1036,parameter=[83,28,13,41],outcomes=outcomes,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in files}))
if __name__=='__main__':main()
