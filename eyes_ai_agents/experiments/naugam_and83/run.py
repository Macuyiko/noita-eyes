import hashlib
import importlib.util
import json
import subprocess
import time
from pathlib import Path
import numpy as np
from runtime import probe,direct_command,direct_environment,resources

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; MODEL_ROOT=ROOT/'experiments/naugam_explicit_and'
spec=importlib.util.spec_from_file_location('frozen_N853_for_parent',MODEL_ROOT/'model.py')
M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
PARAM=(83,33,8,41); GIB=2**30
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    pre=json.loads((MODEL_ROOT/'preflight.json').read_bytes()); audit=json.loads((MODEL_ROOT/'audit.json').read_bytes())
    assert pre['status']==audit['status']=='PASS' and all(c['exact_key'] and c['reserve']==87 for c in audit['cases'])
    for report in [pre,audit]:
        for name,value in report['hashes'].items():assert sha(ROOT/name)==value
    launch=probe(); save('launch_probe.json',launch); print('DIRECT_PROBE',launch,flush=True)
    sourcepath=ROOT/'experiments/naugam_binary_flow83/controls.json'; (HERE/'controls.json').write_bytes(sourcepath.read_bytes())
    sources=json.loads(sourcepath.read_bytes()); outcomes=[]
    for case,source in enumerate(sources):
        assert sum(map(len,source['train']))==817 and source['train_labels']==83
        save(f'case{case}_request.json',dict(case=case,rows=source['train'],parameter=PARAM))
        children,edges=M.dense.graph(source['train']); xcount=len(children)*83*83
        shape=dict(nodes=len(children),edges=edges,xcount=xcount,variables=xcount+len(edges)*82*41)
        truth=M.dense.physical_vector(source['train'],source['key'],shape,PARAM)
        error=M.oracle.check_primal(source['train'],PARAM,truth); M.check_products(source['train'],PARAM,truth); assert error==0
        np.savez_compressed(HERE/f'case{case}_truth.npz',primal=truth.astype(np.uint8)); del truth
        save(f'case{case}_known_check.json',dict(residual=error,all_products_checked=True,checked_before_fit=True,variables=shape['variables']))
        start=time.monotonic(); reason=None; count=0; last_print=-30
        with (HERE/f'case{case}.log').open('w',encoding='utf-8') as log,(HERE/f'case{case}_resources.jsonl').open('w',encoding='utf-8') as stream:
            process=subprocess.Popen(direct_command(HERE/'worker.py',case),env=direct_environment(),stdout=log,stderr=subprocess.STDOUT)
            while process.poll() is None:
                try:row=resources(process)
                except AssertionError:
                    if process.poll() is not None:break
                    raise
                row['elapsed']=time.monotonic()-start; row['pid']=process.pid
                stream.write(json.dumps(row)+'\n'); stream.flush(); count+=1
                if row['rss']>=36*GIB:reason='RSS_36_GiB'
                elif row['private']>=48*GIB:reason='PRIVATE_48_GiB'
                elif row['available']<8*GIB:reason='SYSTEM_AVAILABLE_8_GiB'
                elif row['elapsed']>=780:reason='EXTERNAL_780_SECONDS'
                if row['elapsed']-last_print>=30:
                    print('LIVE',case,round(row['elapsed'],1),'s','NATIVE_RSS',round(row['rss']/GIB,2),'GiB',flush=True); last_print=row['elapsed']
                if reason:process.kill(); break
                time.sleep(1)
            code=process.wait()
        rec=dict(case=case,exitcode=code,external_seconds=time.monotonic()-start,external_stop=reason,native_pid=process.pid,resource_samples=count,
                 exact_key=False,reserve_matches=None,training_heads_equal=False,source_key_sha256=digest(source['key']),training_rows_sha256=digest(source['train']))
        path=HERE/f'case{case}_result.json'
        if path.exists():
            rec['native']=json.loads(path.read_bytes()); key=rec['native']['key']
            if key is not None:
                forecast=M.oracle.replay(source['inputs'],key,PARAM); rec['exact_key']=key==source['key']
                rec['reserve_matches']=sum(a==b for r,s,n in zip(forecast,source['rows'],source['cuts']) for a,b in zip(r[n:],s[n:]))
                rec['training_heads_equal']=rec['exact_key']
        outcomes.append(rec); print('CASE TERMINAL',rec,flush=True)
        paths=[cp,sourcepath,HERE/'PLAN.md',HERE/'runtime.py',HERE/'worker.py',HERE/'run.py',HERE/'controls.json',HERE/'launch_probe.json',
               MODEL_ROOT/'model.py',MODEL_ROOT/'preflight.json',MODEL_ROOT/'audit.json']+[p for p in HERE.iterdir() if p.name.startswith('case') and p.is_file()]
        save('result.json',dict(parameter=PARAM,outcomes=outcomes,actual_fit=False,hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}))
        if not rec['exact_key'] or rec['reserve_matches']!=210:break

if __name__=='__main__':main()
