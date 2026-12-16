import json,shutil,subprocess
from encode import HERE,ROOT,sha,append_file
from oracle import scan_cnf,physical_model
from native import invoke,sat_check,save,IMAGE,BINARY
import check

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'control_native.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True)
    assert not live.stdout.strip(),'Inspect running jobs before starting native searches'
    old=ROOT/'experiments/naugam_core_s7_revisit';old_result=json.loads((old/'result.json').read_bytes());old_audit=json.loads((old/'audit.json').read_bytes())
    assert old_audit['status']=='PASS'and all(r['native']['status']=='UNKNOWN'for r in old_result['outcomes'])
    for p,v in old_result['hashes'].items():assert sha(ROOT/p)==v,p
    prior=old
    for name in ['fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py']:assert sha(HERE/name)==sha(prior/name)
    assert sha(HERE/'nested_core.py')==sha(old/'encode.py')and sha(HERE/'nested_oracle.py')==sha(old/'oracle.py')
    assert (HERE/'native.py').read_text().replace('eyes-maxcore-n893-','eyes-core-n892-').rstrip('\n')==(old/'native.py').read_text().rstrip('\n')
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    # Reuse the hash-pinned binary identity of this immutable image; no new build.
    assert json.loads((old/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(old/'binary.json',HERE/'binary.json')
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    certificate=check.semantics();save('semantic_audit_before_native.json',certificate)
    shutil.copyfile(old/'source.json',HERE/'source.json');shutil.copyfile(old/'control_known.bin',HERE/'control_known.bin')
    source=json.loads((HERE/'source.json').read_bytes());schema=json.loads((old/'control_schema.json').read_bytes())
    z=append_file('control',old/'control.cnf',schema);assert z['variables']==703531 and z['clauses']==3376938 and z['maximal_added_clauses']==984
    ext=check.extension('control',old);t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t);physical=physical_model(z,t)
    assert physical['key']==source['key']and physical['inputs']==source['words']and check.stationary(source['rows'],source['key'],[83,34,7,41])==source['words']
    save('known_before_native.json',dict(extension=ext,all_clauses=True,all_states=physical['states_checked'],key_sha256=__import__('hashlib').sha256(json.dumps(source['key'],sort_keys=True,separators=(',',':')).encode()).hexdigest()))
    inputs=HERE/'inputs';inputs.mkdir();shutil.copyfile(HERE/'control.cnf',inputs/'control.cnf')
    paths=list(HERE.glob('*.py'))+[HERE/'PLAN.md',HERE/'preflight.json',HERE/'source.json',HERE/'control_known.bin',HERE/'control.cnf',HERE/'control_schema.json',old/'audit.json',old/'result.json',HERE/'semantic_audit_before_native.json',HERE/'known_before_native.json']
    frozen={str(p.relative_to(ROOT)):sha(p)for p in paths};smokes=[]
    print('FULL KNOWN CERTIFICATE + INDEPENDENT SEMANTICS PASS BEFORE NATIVE',flush=True)
    for tag in ['tiny14','tiny1','tiny15']:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30)
        expected=next(r for r in pre['cases']if r['tag']==tag)['valid_keys'];assert rec['status']==('SATISFIABLE'if expected else'UNSATISFIABLE')
        if expected:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];rec=invoke('control',600,660)
    if rec['status']=='SATISFIABLE':rec['validation']=sat_check('control',z)
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Full positive certificate contradicted or missing terminal status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],rec['seconds'],flush=True)
    actual_run=rec['status']=='SATISFIABLE'
    if actual_run:
        z=append_file('actual',old/'actual.cnf',json.loads((old/'actual_schema.json').read_bytes()));check.extension('actual',old)
        corpus=json.loads((ROOT/'data/corpus.json').read_bytes());assert z['rows']==[corpus['full'][n]for n in corpus['names']]and sum(map(len,z['rows']))==1036
        shutil.copyfile(HERE/'actual.cnf',inputs/'actual.cnf');rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',z)
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
        for p in[HERE/'actual.cnf',HERE/'actual_schema.json']:frozen[str(p.relative_to(ROOT))]=sha(p)
    save('result.json',dict(status='TERMINAL',actual_run=actual_run,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
