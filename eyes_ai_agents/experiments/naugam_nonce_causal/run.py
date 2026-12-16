import gc,json,shutil,subprocess
from encode import HERE,ROOT,sha,digest,build,write,values,verify_clauses
from oracle import physical_model
from source import generate
from native import IMAGE,BINARY,invoke,sat_check,save
import check

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'source.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    old=ROOT/'experiments/naugam_full_nonce'
    assert sha(HERE/'bare_core.py')==sha(old/'encode.py')and sha(HERE/'bare_oracle.py')==sha(old/'oracle.py')
    oldpre=json.loads((old/'preflight.json').read_bytes());assert oldpre['status']=='PASS'
    for p,v in oldpre['hashes'].items():assert sha(ROOT/p)==v,p
    base=ROOT/'experiments/naugam_core_s7_revisit';assert json.loads((base/'binary.json').read_bytes())['sha256']==BINARY
    shutil.copyfile(base/'binary.json',HERE/'binary.json')
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    proof=check.proof_check();small=check.small_check();print('INDEPENDENT PROOF + SMALL ROOT/CLAUSE CHECKS PASS',flush=True)
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    parameter=[83,36,1,37];source=generate(actual,parameter,898000);save('source.json',source)
    c,z=build(source['rows'],parameter);write('control',c,z);truth=values(z,source['key'],source['words']);verify_clauses(c.clauses,truth);physical_model(z,truth);(HERE/'control_known.bin').write_bytes(truth)
    del c;gc.collect();formula=check.exact('control');source_cert=check.source_check();save('before_native.json',dict(proof=proof,small=small,formula=formula,source=source_cert))
    save('manifest.json',dict(parameter=parameter,seed=898000,source_hashes=dict(key=digest(source['key']),words=digest(source['words']),rows=digest(source['rows'])),
        first_domain=83,body_domain=37,actual_cells=1036,exposed_actual_opening_used=54,no_ordinary_first_channels=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,HERE/'PLAN.md',HERE/'proof.json',HERE/'preflight.json',HERE/'source.json',HERE/'control.cnf',HERE/'control_schema.json',HERE/'before_native.json']}))
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','proof.json','preflight.json','source.json','control_known.bin','control.cnf','control_schema.json','before_native.json','manifest.json']]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files};inputs=HERE/'inputs';inputs.mkdir();shutil.copyfile(HERE/'control.cnf',inputs/'control.cnf')
    print('SOURCE/ALL CLAUSES/1037 STATES/EXACT CAUSAL FORMULA PASS BEFORE NATIVE',z['variables'],z['clauses'],flush=True)
    smokes=[]
    for tag,positive in [('tiny0',True),('tiny1',False),('tiny4',True)]:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30);assert rec['status']==('SATISFIABLE'if positive else'UNSATISFIABLE')
        if positive:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];gate=False;rec=invoke('control',600,660)
    if rec['status']=='SATISFIABLE':
        rec['validation']=sat_check('control',z);physical=rec['validation']['physical'];rec.update(key_equal=physical['key']==source['key'],heads_equal=physical['inputs']==source['words']);gate=rec['key_equal']and rec['heads_equal']
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Known full control certificate contradicted or absent native status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        c,z=build(actual,parameter);write('actual',c,z);del c;gc.collect();check.exact('actual');shutil.copyfile(HERE/'actual.cnf',inputs/'actual.cnf')
        for p in[HERE/'actual.cnf',HERE/'actual_schema.json']:frozen[str(p.relative_to(ROOT))]=sha(p)
        rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',z)
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',parameter=parameter,first_domain=83,body_domain=37,strict_gate=gate,actual_run=gate,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
