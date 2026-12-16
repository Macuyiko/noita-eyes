import json
import re
import shutil
import subprocess
import time
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model,parse_model,encrypt

IMAGE='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
BINARY='a2dc2176ea91ab1c24558081de6a80154bed75bcb1509743c4f845c62442175f'
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def invoke(tag,seconds,outer):
    name='eyes-slotchannels-n857-'+tag
    exists=subprocess.run(['docker','inspect',name],capture_output=True,text=True,timeout=15)
    assert exists.returncode!=0,'Existing container must be inspected/resumed, not replaced'
    args=['docker','run','--name',name,'--cpus=16','--memory=32g','--mount',f'type=bind,source={HERE/"inputs"},target=/input,readonly',
          IMAGE,'-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1',f'-t={seconds}',f'/input/{tag}.cnf']
    start=time.monotonic(); external=False; samples=[]
    with (HERE/(tag+'.log')).open('w',encoding='utf-8') as log:
        process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        save(tag+'_live.json',dict(container=name,client_pid=process.pid,args=args,started_unix=time.time()))
        while process.poll()is None:
            try:process.wait(timeout=min(20,max(.1,outer-(time.monotonic()-start))))
            except subprocess.TimeoutExpired:
                if time.monotonic()-start>=outer:
                    external=True; subprocess.run(['docker','stop','--time','5',name],capture_output=True,timeout=20); process.wait(timeout=20); break
                stats=subprocess.run(['docker','stats','--no-stream','--format','{{json .}}',name],capture_output=True,text=True,timeout=15)
                top=subprocess.run(['docker','top',name,'-eo','pid,comm,nlwp'],capture_output=True,text=True,timeout=15)
                samples.append(dict(elapsed=time.monotonic()-start,stats=stats.stdout.strip(),top=top.stdout.strip()))
                save(tag+'_resources.json',samples); print('LIVE',tag,round(time.monotonic()-start,1),'s',stats.stdout.strip()[:180],flush=True)
    inspected=subprocess.run(['docker','inspect',name,'--format','{{json .}}'],capture_output=True,text=True,timeout=15)
    assert inspected.returncode==0,inspected.stderr
    container=json.loads(inspected.stdout); assert not container['State']['Running']
    subprocess.run(['docker','rm',name],capture_output=True,timeout=15,check=True)
    log=(HERE/(tag+'.log')).read_text(); clean=re.sub(r'\x1b\[[0-9;]*m','',log)
    statuses=re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',clean,re.M)
    rec=dict(tag=tag,args=args,exitcode=process.returncode,seconds=time.monotonic()-start,external_stop=external,
             status=statuses[-1]if statuses else'NO_STATUS',container=container,resources=samples,log_sha256=sha(HERE/(tag+'.log')))
    save(tag+'_native.json',rec); return rec

def sat_check(tag,schema):
    assignment=parse_model(HERE/(tag+'.log'),schema['variables']); literal=scan_cnf(HERE/(tag+'.cnf'),assignment)
    physical=physical_model(schema,assignment); (HERE/(tag+'_returned.bin')).write_bytes(assignment)
    return dict(literal=literal,physical=physical)

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    validated=ROOT/'experiments/naugam_slot_channels'
    audit=json.loads((validated/'audit.json').read_bytes()); assert audit['status']=='PASS'
    assert all(c['key_equal'] and c['reserve']==87 for c in audit['cases'])
    for path,value in audit['hashes'].items():assert sha(ROOT/path)==value
    assert sha(HERE/'encode.py')==sha(validated/'encode.py') and sha(HERE/'oracle.py')==sha(validated/'oracle.py')
    image=json.loads(subprocess.check_output(['docker','image','inspect',IMAGE],text=True))[0]; assert image['Id']==IMAGE; save('image.json',image)
    binary=subprocess.check_output(['docker','run','--rm','--entrypoint','sha256sum',IMAGE,'/opt/painless/build/release/painless_release'],text=True)
    assert binary.split()[0]==BINARY; (HERE/'binary.txt').write_text(binary)
    pre=json.loads((validated/'preflight.json').read_bytes()); assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value
    inputs=HERE/'inputs'; inputs.mkdir(exist_ok=True); natives=[]
    for case in pre['cases']:
        tag='tiny'+str(case['case']); shutil.copyfile(validated/(tag+'.cnf'),HERE/(tag+'.cnf')); shutil.copyfile(validated/(tag+'_schema.json'),HERE/(tag+'_schema.json')); shutil.copyfile(HERE/(tag+'.cnf'),inputs/(tag+'.cnf'))
        rec=invoke(tag,10,30); assert rec['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:rec['validation']=sat_check(tag,json.loads((HERE/(tag+'_schema.json')).read_bytes()))
        natives.append(rec)
    save('native_preflight.json',natives); print('NATIVE PREFLIGHTS PASS',flush=True)
    sourcepath=ROOT/'experiments/naugam_binary_flow83/controls.json'; (HERE/'controls.json').write_bytes(sourcepath.read_bytes()); sources=json.loads(sourcepath.read_bytes()); outcomes=[]
    for i,source in enumerate(sources):
        tag='source'+str(i); param=(83,33,8,41); circuit,schema=build(source['train'],param); cnf=write(tag,circuit,schema)
        words=[r[:n]for r,n in zip(source['inputs'],source['cuts'])]; known=values(schema,source['key'],words)
        assert physical_model(schema,known)['key']==source['key']; certificate=scan_cnf(cnf,known); (HERE/(tag+'_known.bin')).write_bytes(known)
        save(tag+'_known.json',dict(certificate=certificate,key_sha256=digest(source['key']),rows_sha256=digest(source['train']),
                                   cnf_sha256=sha(cnf),known_sha256=sha(HERE/(tag+'_known.bin'))))
        shutil.copyfile(cnf,inputs/(tag+'.cnf')); print('BUILT',tag,schema['variables'],'vars',schema['clauses'],'clauses',flush=True)
        rec=invoke(tag,600,660); rec['key_equal']=False; rec['reserve_matches']=None
        if rec['status']=='SATISFIABLE':
            validation=sat_check(tag,schema); rec['validation']=validation; key=validation['physical']['key']; rec['key_equal']=key==source['key']
            predicted=encrypt(source['inputs'],key,param); rec['reserve_matches']=sum(a==b for r,s,n in zip(predicted,source['rows'],source['cuts'])for a,b in zip(r[n:],s[n:]))
            rec['training_heads_equal']=validation['physical']['inputs']==words
        assert rec['status']!='UNSATISFIABLE','Contradicts full known-key CNF certificate'
        outcomes.append(rec); print('CASE TERMINAL',tag,rec['status'],'EXACT',rec['key_equal'],'RESERVE',rec['reserve_matches'],'SECONDS',rec['seconds'],flush=True)
        paths=([cp,sourcepath,HERE/'PLAN.md',HERE/'encode.py',HERE/'oracle.py',HERE/'run.py',validated/'preflight.json',validated/'comparison.json',validated/'audit.json',HERE/'native_preflight.json',HERE/'image.json',HERE/'binary.txt',HERE/'controls.json']+
            [p for p in HERE.iterdir()if p.name.startswith(('source','tiny'))and p.is_file()])
        save('result.json',dict(image=IMAGE,binary_sha256=BINARY,outcomes=outcomes,actual_fit=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}))
        if not rec['key_equal']or rec['reserve_matches']!=210 or not rec.get('training_heads_equal'):break

if __name__=='__main__':main()
