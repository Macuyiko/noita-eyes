import hashlib,json,subprocess,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    data=json.loads((P/'inputs.json').read_text());worker=P.parent/'keyed_previous_omission/worker.py'
    freeze=dict(code={x.name:sha(x) for x in P.iterdir() if x.suffix in ['.py','.md']},inputs_sha256=sha(P/'inputs.json'),
                metadata={x.name:sha(x) for x in P.glob('*.input.json')},dependencies=data['dependencies'],python=sys.executable)
    assert not(P/'freeze.json').exists();(P/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    jobs=[]
    for case in data['cases']:
        name=case['name'];output=P/(name+'.fit.json');assert not output.exists();log=(P/(name+'.log')).open('w',encoding='utf-8')
        proc=subprocess.Popen([sys.executable,'-X','utf8','-B',str(worker),str((P/(name+'.input.json')).resolve()),str(output.resolve())],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        jobs.append(dict(name=name,process=proc,log=log,start=time.monotonic(),output=output,done=False))
    remaining=len(jobs)
    while remaining:
        for job in jobs:
            if job['done']:continue
            proc=job['process'];code=proc.poll();timeout=False
            if code is None and time.monotonic()-job['start']>150:proc.kill();code=proc.wait();timeout=True
            if code is not None:
                job['log'].close();job['done']=True;remaining-=1
                execution=dict(returncode=code,seconds=time.monotonic()-job['start'],timeout_killed_reaped=timeout)
                (P/(job['name']+'.execution.json')).write_text(json.dumps(execution,indent=2)+'\n');print(job['name'],execution,flush=True)
        if remaining:time.sleep(.2)
    out=dict(freeze_sha256=sha(P/'freeze.json'),jobs=[dict(name=j['name'],execution_sha256=sha(P/(j['name']+'.execution.json')),fit_sha256=sha(j['output']) if j['output'].exists() else None) for j in jobs])
    (P/'processes.json').write_text(json.dumps(out,indent=2)+'\n');print('ALL THREE CHILDREN TERMINAL',flush=True)
if __name__=='__main__':main()
