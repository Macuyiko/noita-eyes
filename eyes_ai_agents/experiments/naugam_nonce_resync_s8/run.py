import gc,json,shutil,subprocess
from encode import HERE,ROOT,sha,digest,build,write,values,verify_clauses
from oracle import physical_model
from source import generate
from native import IMAGE,BINARY,invoke,sat_check,save
import check,core_check

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'source.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    reused=check.reused_semantics();parent=ROOT/'experiments/naugam_nonce_causal';old=ROOT/'experiments/naugam_full_nonce'
    assert (HERE/'native.py').read_text().replace('eyes-resync-n899-','eyes-causal-n898-')==(parent/'native.py').read_text()
    previous=json.loads((old/'result.json').read_bytes());assert previous['parameter']==[83,33,8,41]and all(v['status']=='UNKNOWN'for v in previous['outcomes'])
    for p,v in previous['hashes'].items():assert sha(ROOT/p)==v,p
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    assert json.loads((parent/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(parent/'binary.json',HERE/'binary.json')
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    parameter=[83,33,8,41];source=generate(actual,parameter,899000);save('source.json',source);schemas={};formulas=[]
    for tag,rows in [('control',source['rows']),('actual',actual)]:
        c,z=build(rows,parameter);write(tag,c,z);schemas[tag]=z
        if tag=='control':
            truth=values(z,source['key'],source['words']);verify_clauses(c.clauses,truth);physical_model(z,truth);(HERE/'control_known.bin').write_bytes(truth)
        del c;gc.collect();formulas.append(core_check.exact(tag));print('FORMULA CHECKED',tag,z['variables'],z['clauses'],flush=True)
    prefix=check.old_prefix();save('old_physical_prefix.json',prefix);cert=check.source_certificate();assert cert['hit_flags_true']>=4
    save('before_native.json',dict(reused_semantics=reused,old_prefix=prefix,formulas=formulas,source=cert))
    save('manifest.json',dict(parameter=parameter,seed=899000,first_domain=83,body_domain=41,actual_cells=1036,exposed_actual_opening_used=54,source_hashes=dict(key=digest(source['key']),words=digest(source['words']),rows=digest(source['rows'])),
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,HERE/'source.json',HERE/'control.cnf',HERE/'actual.cnf',HERE/'before_native.json',old/'result.json',old/'actual.cnf']}))
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','proof.json','preflight.json','source.json','control_known.bin','control.cnf','control_schema.json','actual.cnf','actual_schema.json','before_native.json','manifest.json','old_physical_prefix.json']]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files};inputs=HERE/'inputs';inputs.mkdir()
    for tag in ['control','actual']:shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
    print('FULL EXCEPTION+RESYNC SOURCE/EVERY CLAUSE/1037STATES/OLD PHYSICAL PREFIX PASS BEFORE NATIVE',flush=True)
    smokes=[]
    for tag,positive in [('tiny0',True),('tiny1',False),('tiny4',True)]:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30);assert rec['status']==('SATISFIABLE'if positive else'UNSATISFIABLE')
        if positive:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];gate=False;rec=invoke('control',600,660)
    if rec['status']=='SATISFIABLE':
        rec['validation']=sat_check('control',schemas['control']);physical=rec['validation']['physical'];rec.update(key_equal=physical['key']==source['key'],heads_equal=physical['inputs']==source['words']);gate=rec['key_equal']and rec['heads_equal']
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Known full source certificate contradicted or missing native status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',schemas['actual'])
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',parameter=parameter,first_domain=83,body_domain=41,strict_gate=gate,actual_run=gate,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
