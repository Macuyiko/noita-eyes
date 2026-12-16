"""One frozen16-worker shared-clause Kissat capability run."""
import hashlib,importlib.util,json,re,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];INPUT=ROOT/'experiments/naugam_kissat';OLD=ROOT/'experiments/naugam_eager_cnf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def invoke(image,tag,filename,budget,wall):
    name='eyes-painless-n825-'+tag;args=['docker','run','--name',name,'--cpus=16','--memory=64g','--mount',f'type=bind,source={INPUT},target=/input,readonly',image,'-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1',f'-t={budget}',filename]
    start=time.monotonic();samples=[];external=False
    with (HERE/(tag+'.log')).open('w')as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT);save(tag+'_live.json',dict(pid=proc.pid,container=name,args=args,started_unix=time.time()))
        while proc.poll()is None:
            try:proc.wait(timeout=min(25,max(.1,wall-(time.monotonic()-start))))
            except subprocess.TimeoutExpired:
                if time.monotonic()-start>=wall:
                    external=True;subprocess.run(['docker','stop','--time','5',name],capture_output=True,timeout=15);proc.wait(timeout=15);break
                stats=subprocess.run(['docker','stats','--no-stream','--format','{{json .}}',name],capture_output=True,text=True,timeout=15)
                top=subprocess.run(['docker','top',name,'-eo','pid,comm,nlwp'],capture_output=True,text=True,timeout=15)
                samples.append(dict(elapsed=time.monotonic()-start,stats=stats.stdout.strip(),top=top.stdout.strip()));save(tag+'_resources.json',samples)
                print(tag,'live',round(time.monotonic()-start,1),'s',stats.stdout.strip()[:180],flush=True)
    inspect=subprocess.run(['docker','inspect',name,'--format','{{json .}}'],capture_output=True,text=True,timeout=15);container=json.loads(inspect.stdout)if inspect.returncode==0 else dict(error=inspect.stderr)
    subprocess.run(['docker','rm',name],capture_output=True,timeout=15)
    text=(HERE/(tag+'.log')).read_text();clean=re.sub(r'\x1b\[[0-9;]*m','',text);statuses=re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',clean,re.M)
    result=dict(tag=tag,args=args,exit_code=proc.returncode,seconds=time.monotonic()-start,external_stop=external,status=statuses[-1]if statuses else'NO_STATUS',container=container,resources=samples,log_sha256=sha(HERE/(tag+'.log')))
    save(tag+'.json',result);return result
def main():
    begin=time.monotonic();helper=module('literal_validator',INPUT/'run.py');imageinfo=json.loads(subprocess.check_output(['docker','image','inspect','eyes-painless-n825'],text=True))[0];image=imageinfo['Id'];save('image.json',imageinfo)
    meta=subprocess.check_output(['docker','run','--rm','--entrypoint','sh',image,'-c','sha256sum /opt/painless/build/release/painless_release; gcc --version; mpic++ --showme:version; cat /opt/painless/solvers/kissat/VERSION; dpkg-query -W libboost-dev libopenmpi-dev'],text=True);(HERE/'versions.txt').write_text(meta)
    helptext=subprocess.check_output(['docker','run','--rm',image,'-help'],text=True);(HERE/'help.log').write_text(helptext)
    assert sha(OLD/'control.cnf')=='fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0'
    adapters=json.loads((INPUT/'adapters.json').read_text());assert all(sha(INPUT/'inputs'/(r['tag']+'.cnf'))==r['file_sha256']for r in adapters)
    preflight=[]
    for tag,path,expected in [('sat','/input/sat.cnf','SATISFIABLE'),('unsat','/input/unsat.cnf','UNSATISFIABLE')]+[(f'tiny{i}',f'/input/inputs/tiny{i}.cnf','SATISFIABLE')for i in range(12)]:
        rec=invoke(image,tag,path,10,30);assert rec['status']==expected,(tag,rec['status'])
        if expected=='SATISFIABLE':rec['literal_check']=helper.check_sat(HERE/(tag+'.log'),INPUT/'sat.cnf'if tag=='sat'else OLD/(tag+'.cnf'))
        preflight.append(rec)
    save('preflight.json',preflight);print('PREFLIGHT PASS14 formulas with frozen16-worker options',flush=True)
    rec=invoke(image,'control','/input/inputs/control.cnf',600,660);evaluation=dict(passed=False,reason='no Boolean model')
    if rec['status']=='SATISFIABLE':
        rec['literal_check']=helper.check_sat(HERE/'control.log',OLD/'control.cnf');save('control.json',rec);ind=module('physical_evaluator',INPUT/'check.py');evaluation=ind.physical(ind.literals(HERE/'control.log'));save('physical.json',evaluation)
    assert rec['status']!='UNSATISFIABLE','Unexpected UNSAT contradicts known source certificate'
    paths=[HERE/n for n in ['PLAN.md','Dockerfile','.dockerignore','source.tar.gz','build.json','build.log','run.py','image.json','versions.txt','help.log','preflight.json']]+[OLD/'control.cnf',OLD/'control_schema.json',OLD/'source.json',ROOT/'data/corpus.json',INPUT/'adapters.json',INPUT/'run.py',INPUT/'check.py']
    result=dict(engine='Painless Kissat-only16worker shared-clause portfolio',commit='31e6cf957cd2bb442b41f075cf2ece789f9f1d34',image=image,control=rec,preflight=preflight,physical_gate=evaluation,actual='UNRUN',seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    save('result.json',result);print('DONE',rec['status'],rec['exit_code'],round(rec['seconds'],3),'gate',evaluation['passed'],flush=True)
if __name__=='__main__':main()
