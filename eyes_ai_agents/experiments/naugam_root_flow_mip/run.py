import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def main():
    sourcepath=ROOT/'experiments/naugam_swap_flow/ramp13_controls.json'; sources=json.loads(sourcepath.read_bytes()); outcomes=[]
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    for case,source in enumerate(sources):
        save(f'case{case}_request.json',dict(case=case,rows=source['train'],parameter=[13,5,1,6]))
        start=time.monotonic()
        with (HERE/f'case{case}.log').open('w',encoding='utf-8') as log:
            process=subprocess.Popen([sys.executable,'-B',str(HERE/'worker.py'),str(case)],stdout=log,stderr=subprocess.STDOUT)
            timeout=False
            try: exitcode=process.wait(timeout=90)
            except subprocess.TimeoutExpired:
                timeout=True; process.kill(); exitcode=process.wait()
        rec=dict(case=case,external_seconds=time.monotonic()-start,exitcode=exitcode,external_stop=timeout)
        path=HERE/f'case{case}_result.json'
        if path.exists(): rec['native']=json.loads(path.read_bytes())
        outcomes.append(rec); print('CASE TERMINAL',rec,flush=True)
        save('result.json',dict(outcomes=outcomes,parameter=[13,5,1,6],actual_fit=False,
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [sourcepath,HERE/'PLAN.md',HERE/'run.py',HERE/'worker.py',
               ROOT/'experiments/naugam_swap_flow/run.py',ROOT/'data/corpus.json']+
               [p for p in HERE.iterdir() if p.name.startswith('case') and p.is_file()]}))

if __name__=='__main__': main()
