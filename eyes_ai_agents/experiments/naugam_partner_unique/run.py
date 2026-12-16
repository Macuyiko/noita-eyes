import json,shutil,subprocess
from encode import HERE,ROOT,sha,digest,append_file
from native import IMAGE,BINARY,invoke,sat_check,save
import check,core_check

def main():
    assert not(HERE/'result.json').exists()and not(HERE/'source.json').exists()
    live=subprocess.run(['docker','ps','--format','{{.Names}}'],capture_output=True,text=True,check=True);assert not live.stdout.strip()
    history=check.old_attempt();parent=ROOT/'experiments/naugam_nonce_resync_s8'
    assert (HERE/'native.py').read_text().replace('eyes-unique-n900-','eyes-resync-n899-')==(parent/'native.py').read_text()
    info=json.loads(subprocess.run(['docker','info','--format','{{json .}}'],capture_output=True,text=True,check=True).stdout);assert info['NCPU']>=24 and info['MemTotal']>=60*2**30;save('docker_info.json',info)
    image=json.loads(subprocess.run(['docker','image','inspect',IMAGE],capture_output=True,text=True,check=True).stdout)[0];assert image['Id']==IMAGE;save('image.json',image)
    assert json.loads((parent/'binary.json').read_bytes())['sha256']==BINARY;shutil.copyfile(parent/'binary.json',HERE/'binary.json')
    pre=check.small();shutil.copyfile(parent/'source.json',HERE/'source.json');shutil.copyfile(parent/'control_known.bin',HERE/'control_known.bin')
    schemas={};prefixes=[];formulas=[]
    for tag in ['control','actual']:
        z=append_file(tag,parent/(tag+'.cnf'),json.loads((parent/(tag+'_schema.json')).read_bytes()));schemas[tag]=z
        prefixes.append(check.old_prefix(tag,parent));formulas.append(check.exact(tag));print('FORMULA',tag,z['variables'],z['clauses'],z['unique_added_clauses'],flush=True)
    cert=check.source_identity();save('before_native.json',dict(history=history,small=pre,prefixes=prefixes,formulas=formulas,source=cert))
    src=json.loads((HERE/'source.json').read_bytes());corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());assert schemas['actual']['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,schemas['actual']['rows']))==1036
    save('manifest.json',dict(parameter=[83,33,8,41],source_seed=899000,reused_exact_source=True,source_hashes=dict(key=digest(src['key']),words=digest(src['words']),rows=digest(src['rows'])),actual_cells=1036,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,parent/'result.json',parent/'audit.json',HERE/'source.json',HERE/'control_known.bin',HERE/'before_native.json']}))
    files=list(HERE.glob('*.py'))+[HERE/name for name in ['PLAN.md','preflight.json','source.json','control_known.bin','control.cnf','control_schema.json','actual.cnf','actual_schema.json','before_native.json','manifest.json','setup_correction.json']]
    frozen={str(p.relative_to(ROOT)):sha(p)for p in files};inputs=HERE/'inputs';inputs.mkdir()
    for tag in ['control','actual']:shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
    print('SAME FULL SOURCE/TRUTH/ALL OLD CLAUSES + NEW UNIQUENESS/1037STATES PASS BEFORE NATIVE',flush=True)
    smokes=[]
    for tag,positive in [('tiny0',True),('tiny1',False),('tiny4',True)]:
        shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'));rec=invoke(tag,10,30);assert rec['status']==('SATISFIABLE'if positive else'UNSATISFIABLE')
        if positive:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        smokes.append(rec)
    save('smokes.json',smokes);outcomes=[];gate=False;rec=invoke('control',600,660)
    if rec['status']=='SATISFIABLE':
        rec['validation']=sat_check('control',schemas['control']);physical=rec['validation']['physical'];rec.update(key_equal=physical['key']==src['key'],heads_equal=physical['inputs']==src['words']);gate=rec['key_equal']and rec['heads_equal']
    assert rec['status']in ['SATISFIABLE','UNKNOWN'],'Full known certificate contradicted or missing native status'
    outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL control',rec['status'],'strictgate',gate,rec['seconds'],flush=True)
    if gate:
        rec=invoke('actual',600,660)
        if rec['status']=='SATISFIABLE':rec['validation']=sat_check('actual',schemas['actual'])
        outcomes.append(rec);save('progress.json',outcomes);print('TERMINAL actual',rec['status'],rec['seconds'],flush=True)
    save('result.json',dict(status='TERMINAL',parameter=[83,33,8,41],source_seed=899000,strict_gate=gate,actual_run=gate,smokes=smokes,outcomes=outcomes,image=IMAGE,binary=BINARY,hashes=frozen))
if __name__=='__main__':main()
