"""Frozen same-CNF Kissat substitution. Keeps every old input immutable."""
import hashlib,json,re,subprocess,time,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/naugam_eager_cnf'
IMAGE='gapsystem/gap-container@sha256:b93bd242335adf5d0fc575e8e9d1bda840e711ff133b528722deb8b43f9fc66a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def command(name,filename,budget):
    return ['docker','run','--name',name,'--cpus=1','--memory=32g','--mount',f'type=bind,source={HERE},target=/work,readonly','--mount',f'type=bind,source={OLD},target=/input,readonly','--entrypoint','/work/kissat',IMAGE,'--relaxed',f'--time={budget}',filename]
def invoke(tag,filename,budget,wall):
    name='eyes-kissat-n824-'+tag;args=command(name,filename,budget);start=time.monotonic();guard=False
    with (HERE/(tag+'.log')).open('w')as log:
        process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        save(tag+'_live.json',dict(pid=process.pid,container=name,args=args,started_unix=time.time()))
        try:code=process.wait(timeout=wall)
        except subprocess.TimeoutExpired:
            guard=True;subprocess.run(['docker','stop','--time','5',name],capture_output=True,timeout=15);code=process.wait(timeout=15)
    inspect=subprocess.run(['docker','inspect',name,'--format','{{json .State}}'],capture_output=True,text=True,timeout=15)
    state=json.loads(inspect.stdout)if inspect.returncode==0 else dict(inspect_error=inspect.stderr)
    subprocess.run(['docker','rm',name],capture_output=True,timeout=15)
    text=(HERE/(tag+'.log')).read_text();status=re.findall(r'^s (.+)$',text,re.M)
    rec=dict(tag=tag,args=args,exit_code=code,seconds=time.monotonic()-start,external_stop=guard,state=state,status=status[-1]if status else 'NO_STATUS',log_sha256=sha(HERE/(tag+'.log')))
    save(tag+'.json',rec);return rec
def check_sat(log,cnf):
    assignment={}
    for line in log.read_text().splitlines():
        if line.startswith('v '):
            for s in line.split()[1:]:
                lit=int(s)
                if lit:assert abs(lit)not in assignment;assignment[abs(lit)]=lit>0
    assert assignment;count=0
    with cnf.open()as f:
        for line in f:
            if line.startswith(('c','p'))or not line.strip():continue
            lits=list(map(int,line.split()));assert lits[-1]==0
            assert any(assignment.get(abs(lit))==(lit>0)for lit in lits[:-1]);count+=1
    return dict(variables=len(assignment),clauses_checked=count)
def main():
    start=time.monotonic();assert sha(OLD/'control.cnf')=='fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0'
    (HERE/'sat.cnf').write_text('p cnf 2 2\n1 2 0\n-1 2 0\n');(HERE/'unsat.cnf').write_text('p cnf 1 2\n1 0\n-1 0\n');preflight=[]
    inputs=HERE/'inputs';inputs.mkdir(exist_ok=True);adapters=[]
    for tag in [f'tiny{i}'for i in range(12)]+['control']:
        old=OLD/(tag+'.cnf');new=inputs/(tag+'.cnf')
        if tag=='control':variables,clauses=3124773,12408575
        else:
            clauses=0;variables=0
            with old.open()as f:
                for line in f:
                    lits=list(map(int,line.split()));assert lits[-1]==0;variables=max(variables,max(map(abs,lits)));clauses+=1
        with new.open('wb')as target,old.open('rb')as source:
            target.write(f'p cnf {variables} {clauses}\n'.encode());shutil.copyfileobj(source,target)
        payload=hashlib.sha256()
        with new.open('rb')as stream:
            header=stream.readline().decode().strip()
            for block in iter(lambda:stream.read(1048576),b''):payload.update(block)
        assert payload.hexdigest()==sha(old)
        adapters.append(dict(tag=tag,header=header,payload_sha256=payload.hexdigest(),file_sha256=sha(new)))
    save('adapters.json',adapters)
    for tag,filename,expected in [('sat','/work/sat.cnf','SATISFIABLE'),('unsat','/work/unsat.cnf','UNSATISFIABLE')]+[(f'tiny{i}',f'/work/inputs/tiny{i}.cnf','SATISFIABLE')for i in range(12)]:
        rec=invoke(tag,filename,10,30);assert rec['status']==expected
        if expected=='SATISFIABLE':rec['literal_check']=check_sat(HERE/(tag+'.log'),HERE/'sat.cnf'if tag=='sat'else OLD/(tag+'.cnf'))
        preflight.append(rec)
    save('preflight.json',preflight);print('PREFLIGHT PASS build869 jobs; 12 original CNFs + SAT/UNSAT smoke',flush=True)
    rec=invoke('control','/work/inputs/control.cnf',600,630)
    if rec['status']=='SATISFIABLE':rec['literal_check']=check_sat(HERE/'control.log',OLD/'control.cnf');save('control.json',rec)
    paths=[HERE/'PLAN.md',HERE/'run.py',HERE/'source.tar.gz',HERE/'kissat',HERE/'build.json',HERE/'build.log',HERE/'preflight.json',HERE/'adapters.json',OLD/'control.cnf',OLD/'control_schema.json',OLD/'source.json',OLD/'control.json',ROOT/'data/corpus.json']
    result=dict(engine='Kissat4.0.4',commit='8af8e56f174b778aef3aa45af9f739b2a5f492c2',control=rec,preflight=preflight,seconds=time.monotonic()-start,gate=False,actual='UNRUN',hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    if rec['status']=='SATISFIABLE':result['physical_evaluation']='PENDING; SAT is not yet a recovered key'
    save('result.json',result);print('DONE',rec['status'],rec['exit_code'],round(rec['seconds'],3),flush=True)
if __name__=='__main__':main()
