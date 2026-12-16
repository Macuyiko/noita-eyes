import gc,json,os,subprocess,sys,time
from pathlib import Path
from bare_core import HERE,ROOT,sha
from engine import search,save

def worker(case):
    assert not(HERE/f'fit{case}'/'native.json').exists()
    z=json.loads((HERE/f'control{case}_schema.json').read_bytes());clauses=[]
    with(HERE/f'control{case}.cnf').open()as f:
        for line in f:
            if line.startswith('p'):continue
            row=list(map(int,line.split()));assert row.pop()==0;clauses.append(row)
    assert len(clauses)==z['clauses']
    search(clauses,z,HERE/f'fit{case}')

def main():
    if len(sys.argv)>1:return worker(int(sys.argv[1]))
    assert not(HERE/'result.json').exists()
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    outcomes=[]
    for case in range(2):
        begin=time.perf_counter();guard=False
        with(HERE/f'control{case}.log').open('w')as log:
            process=subprocess.Popen([sys.executable,'-B',str(HERE/'run.py'),str(case)],stdout=log,stderr=subprocess.STDOUT)
            save(HERE/'live.json',dict(case=case,pid=process.pid,started_unix=time.time()))
            while process.poll()is None:
                try:process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    elapsed=time.perf_counter()-begin;print('LIVE',case,round(elapsed,1),flush=True)
                    if elapsed>=900:guard=True;process.terminate();process.wait(timeout=30);break
        entry=dict(case=case,exitcode=process.returncode,outer_guard=guard,wall_seconds=time.perf_counter()-begin,log_sha256=sha(HERE/f'control{case}.log'))
        path=HERE/f'fit{case}'/'native.json'
        if path.exists():entry.update(status=json.loads(path.read_bytes())['status'],native_sha256=sha(path))
        else:entry['status']='OUTER_GUARD'if guard else'WORKER_ERROR'
        outcomes.append(entry);save(HERE/'progress.json',outcomes);print('TERMINAL',entry,flush=True)
    save(HERE/'result.json',dict(status='TERMINAL',actual_run=False,outcomes=outcomes,preflight_sha256=sha(HERE/'preflight.json')))
if __name__=='__main__':main()
