import hashlib
import json
import subprocess
import time
import numpy as np
from model import HERE,ROOT,dense,oracle,check_products,sha
from runtime import probe,direct_command,direct_environment,resources

PARAM=(29,12,2,14); GIB=2**30
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def digest(x): return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    launch=probe(); save('launch_probe.json',launch); print('DIRECT_PROBE',launch,flush=True)
    pre=json.loads((HERE/'preflight.json').read_bytes()); assert pre['status']=='PASS'
    for name,value in pre['hashes'].items():assert sha(ROOT/name)==value
    sourcepath=ROOT/'experiments/naugam_flow29/controls.json'; (HERE/'controls.json').write_bytes(sourcepath.read_bytes())
    sources=json.loads(sourcepath.read_bytes()); outcomes=[]
    for case,source in enumerate(sources):
        save(f'case{case}_request.json',dict(case=case,rows=source['train'],parameter=PARAM))
        children,edges=dense.graph(source['train']); xcount=len(children)*29*29
        shape=dict(nodes=len(children),edges=edges,xcount=xcount,variables=xcount+len(edges)*28*14)
        truth=dense.physical_vector(source['train'],source['key'],shape,PARAM)
        error=oracle.check_primal(source['train'],PARAM,truth); check_products(source['train'],PARAM,truth); assert error==0
        np.savez_compressed(HERE/f'case{case}_truth.npz',primal=truth)
        save(f'case{case}_known_check.json',dict(residual=error,checked_before_fit=True))
        start=time.monotonic(); reason=None; count=0
        with (HERE/f'case{case}.log').open('w',encoding='utf-8') as log,(HERE/f'case{case}_resources.jsonl').open('w',encoding='utf-8') as stream:
            process=subprocess.Popen(direct_command(HERE/'worker.py',case),env=direct_environment(),stdout=log,stderr=subprocess.STDOUT)
            while process.poll() is None:
                try:row=resources(process)
                except AssertionError:
                    if process.poll() is not None:break
                    raise
                row['elapsed']=time.monotonic()-start; row['pid']=process.pid
                stream.write(json.dumps(row)+'\n'); stream.flush(); count+=1
                if row['rss']>=32*GIB:reason='RSS_32_GiB'
                elif row['private']>=40*GIB:reason='PRIVATE_40_GiB'
                elif row['available']<8*GIB:reason='SYSTEM_AVAILABLE_8_GiB'
                elif row['elapsed']>=180:reason='EXTERNAL_180_SECONDS'
                if reason:process.kill(); break
                time.sleep(1)
            code=process.wait()
        rec=dict(case=case,exitcode=code,external_seconds=time.monotonic()-start,external_stop=reason,native_pid=process.pid,resource_samples=count,
                 exact_key=False,reserve_matches=None,source_key_sha256=digest(source['key']),training_rows_sha256=digest(source['train']))
        path=HERE/f'case{case}_result.json'
        if path.exists():
            rec['native']=json.loads(path.read_bytes()); key=rec['native']['key']
            if key is not None:
                forecast=oracle.replay(source['words'],key,PARAM); rec['exact_key']=key==source['key']
                rec['reserve_matches']=sum(a==b for r,s in zip(forecast,source['full']) for a,b in zip(r[87:],s[87:]))
        outcomes.append(rec); print('CASE TERMINAL',rec,flush=True)
        paths=[cp,sourcepath,HERE/'PLAN.md',HERE/'model.py',HERE/'preflight.json',HERE/'runtime.py',HERE/'worker.py',HERE/'run.py',
               HERE/'controls.json',HERE/'launch_probe.json',ROOT/'experiments/naugam_swap_flow/run.py']+[p for p in HERE.iterdir() if p.name.startswith('case') and p.is_file()]
        save('result.json',dict(parameter=PARAM,outcomes=outcomes,actual_fit=False,hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}))
        if not rec['exact_key'] or rec['reserve_matches']!=87:break

if __name__=='__main__':main()
