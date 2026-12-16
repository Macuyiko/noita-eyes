import concurrent.futures as cf,gc,json,shutil,subprocess
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model
from source import generate
from native import IMAGE,BINARY,invoke,sat_check,save

def main():
    assert not(HERE/'result.json').exists(),'Do not restart frozen/partial work'
    assert not subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True).strip()
    prior=ROOT/'experiments/naugam_core_s13';copied=['fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','prior_check.py']
    for name in copied:assert sha(HERE/name)==sha(prior/name)
    assert sha(HERE/'audit_core.py')==sha(prior/'check.py')
    foundationpath=prior/'audit.json';foundation=json.loads(foundationpath.read_bytes());assert foundation['status']=='PASS'
    assert next(r for r in foundation['outcomes']if r['tag']=='control')['key_equal']
    for p,v in foundation['hashes'].items():assert sha(ROOT/p)==v,p
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    cp=prior/'coverage.json';coverage=json.loads(cp.read_bytes())
    for p,v in coverage['hashes'].items():assert sha(ROOT/p)==v,p
    batch=[dict(d=27,s=14),dict(d=26,s=15)];assert coverage['remaining_order'][:2]==batch
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    info=json.loads(subprocess.check_output(['docker','info','--format','{{json .}}'],text=True));assert info['NCPU']==24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0];assert image['Id']==IMAGE;save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True);assert binary.split()[0]==BINARY
    save('binary.json',dict(sha256=BINARY));inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);sources={};schemas={}
    # All sources, formulas and complete positive certificates before any fit.
    for j,param in enumerate(batch):
        s,d=param['s'],param['d'];parameter=[83,d,s,41];source=generate(actual,parameter,891000+j);sources[str(s)]=source
        save(f's{s}_source.json',source)
        for kind,rows in [('actual',actual),('control',source['rows'])]:
            tag=f's{s}_{kind}';c,z=build(rows,parameter);cnf=write(tag,c,z)
            if kind=='control':
                truth=values(z,source['key'],source['words']);cert=scan_cnf(cnf,truth);phys=physical_model(z,truth)
                assert phys['key']==source['key']and phys['inputs']==source['words']
                (HERE/(tag+'_known.bin')).write_bytes(truth);save(tag+'_known.json',dict(certificate=cert,states=phys['states_checked'],key_sha256=digest(source['key'])))
            schemas[tag]=z;shutil.copyfile(cnf,inputs/(tag+'.cnf'))
            print('BUILT',tag,z['variables'],z['clauses'],flush=True);del c;gc.collect()
        assert schemas[f's{s}_actual']['paths']==schemas[f's{s}_control']['paths']
        assert [(b['panels'],b['prefix'])for b in schemas[f's{s}_actual']['cores']]==[(b['panels'],b['prefix'])for b in schemas[f's{s}_control']['cores']]
    save('manifest.json',dict(batch=batch,previous_coverage_sha256=sha(cp),copied=copied,
        source_hashes={s:dict(key=digest(r['key']),words=digest(r['words']),rows=digest(r['rows']))for s,r in sources.items()},
        source_prefix_actual54=True,exposure='allactual/exposed54prefix construction/fullfit/noholdout',
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,cp,foundationpath,HERE/'source.py']+list(HERE.glob('s*_source.json'))}))
    print('BOTH FULL CONTROL CERTIFICATES PASS BEFORE ANY FIT',flush=True)
    smokes=[]
    for tag in ['tiny14','tiny1','tiny15']:
        assert sha(HERE/(tag+'.cnf'))==sha(prior/(tag+'.cnf'))
        assert sha(HERE/(tag+'_schema.json'))==sha(prior/(tag+'_schema.json'))
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        case=next(r for r in pre['cases']if r['tag']==tag);assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('native_preflight.json',smokes);outcomes=[]
    files=[HERE/name for name in ['PLAN.md']+copied+['audit_core.py','preflight.json','source.py','manifest.json','run.py','native.py','native_preflight.json']]
    files+=list(HERE.glob('*_schema.json'))+list(HERE.glob('*.cnf'))+list(HERE.glob('s*_source.json'))
    for param in batch:
        s=param['s'];pair=[]
        with cf.ThreadPoolExecutor(max_workers=2)as pool:
            jobs={pool.submit(invoke,f's{s}_{kind}',600,660):kind for kind in ['actual','control']}
            for future in cf.as_completed(jobs):
                kind=jobs[future];rec=future.result();tag=rec['tag']
                if rec['status']=='SATISFIABLE':
                    rec['validation']=sat_check(tag,schemas[tag])
                    if kind=='control':
                        phys=rec['validation']['physical'];rec.update(key_equal=phys['key']==sources[str(s)]['key'],heads_equal=phys['inputs']==sources[str(s)]['words'])
                if kind=='control':assert rec['status']!='UNSATISFIABLE','Contradicts known full positive'
                pair.append(dict(kind=kind,parameter=param,native=rec));save(f's{s}_progress.json',pair)
                print('TERMINAL',tag,rec['status'],rec['seconds'],flush=True)
        pair.sort(key=lambda r:r['kind']);outcomes.extend(pair)
        save('result.json',dict(status='PARTIAL'if s==14 else'TERMINAL',image=IMAGE,binary=BINARY,actual_cells=1036,batch=batch,outcomes=outcomes,
            hashes={str(p.relative_to(ROOT)):sha(p)for p in files}))
        if any(r['kind']=='actual'and r['native']['status']=='SATISFIABLE'for r in pair):break
    final=json.loads((HERE/'result.json').read_bytes());final['status']='TERMINAL';save('result.json',final)
if __name__=='__main__':main()
