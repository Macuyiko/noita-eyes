import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from run import graph,encrypt,physical_vector
PARAM=(83,33,8,41); GIB=2**30
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

class PMC(C.Structure):
    _fields_=[('cb',W.DWORD),('PageFaultCount',W.DWORD)]+[(n,C.c_size_t) for n in
        ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage',
         'QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage','PrivateUsage']]
class MemoryStatus(C.Structure):
    _fields_=[('length',W.DWORD),('load',W.DWORD)]+[(n,C.c_ulonglong) for n in
        ['total','available','total_page','available_page','total_virtual','available_virtual','extended']]
getmem=C.windll.psapi.GetProcessMemoryInfo
getmem.argtypes=[W.HANDLE,C.POINTER(PMC),W.DWORD]; getmem.restype=W.BOOL
globalmem=C.windll.kernel32.GlobalMemoryStatusEx
globalmem.argtypes=[C.POINTER(MemoryStatus)]; globalmem.restype=W.BOOL
gettimes=C.windll.kernel32.GetProcessTimes
gettimes.argtypes=[W.HANDLE]+[C.POINTER(W.FILETIME)]*4; gettimes.restype=W.BOOL

def sample(process,start):
    m=PMC(); m.cb=C.sizeof(m); g=MemoryStatus(); g.length=C.sizeof(g)
    assert globalmem(C.byref(g))
    if not getmem(W.HANDLE(process._handle),C.byref(m),C.sizeof(m)): return None
    a,b,k,u=[W.FILETIME() for _ in range(4)]
    assert gettimes(W.HANDLE(process._handle),*[C.byref(x) for x in [a,b,k,u]])
    seconds=lambda f:((f.dwHighDateTime<<32)+f.dwLowDateTime)/10**7
    return dict(elapsed=time.monotonic()-start,rss=int(m.WorkingSetSize),private=int(m.PrivateUsage),
                peak_rss=int(m.PeakWorkingSetSize),available=int(g.available),user_seconds=seconds(u),kernel_seconds=seconds(k))

def source(payload,seed):
    rng=random.Random(seed); key=rng.sample(range(83),83); children,edges=graph(payload)
    states=[None]*len(children); states[0]=key; output={}; heads={}
    for node,family in enumerate(children):
        selected=rng.sample(range(41),len(family))
        for (old,child),h in zip(family.items(),selected):
            deck=states[node][:]; output[child]=deck[h]; heads[child]=h; j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h]; states[child]=deck[-8:]+deck[:-8]
    rows=[]; inputs=[]
    for row in payload:
        node=0; out=[]; word=[]
        for old in row:
            node=children[node][old]; out.append(output[node]); word.append(heads[node])
        rows.append(out); inputs.append(word)
    assert encrypt(inputs,key,PARAM)==rows
    cuts=[4*len(r)//5 for r in rows]; train=[r[:n] for r,n in zip(rows,cuts)]
    return dict(seed=seed,key=key,inputs=inputs,rows=rows,cuts=cuts,train=train,
                train_labels=len({c for r in train for c in r}),train_heads=len({h for r,n in zip(inputs,cuts) for h in r[:n]}))

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]; assert sum(map(len,raw))==1036
    payload=[r[1:] for r in raw]; assert sum(map(len,payload))==1027
    sources=[source(payload,850000+i) for i in range(2)]; save('controls.json',sources); outcomes=[]
    for case,src in enumerate(sources):
        assert sum(map(len,src['train']))==817 and sum(len(r)-n for r,n in zip(src['rows'],src['cuts']))==210
        save(f'case{case}_request.json',dict(case=case,rows=src['train'],parameter=PARAM))
        children,edges=graph(src['train']); xcount=len(children)*83*83
        known=dict(nodes=len(children),edges=edges,xcount=xcount,variables=xcount+len(edges)*82*41)
        truth=physical_vector(src['train'],src['key'],known,PARAM).astype(np.uint8)
        np.savez_compressed(HERE/f'case{case}_truth.npz',primal=truth); del truth
        start=time.monotonic(); samples=[]; reason=None
        with (HERE/f'case{case}.log').open('w',encoding='utf-8') as log, (HERE/f'case{case}_resources.jsonl').open('w',encoding='utf-8') as resources:
            process=subprocess.Popen([sys.executable,'-B',str(HERE/'worker.py'),str(case)],stdout=log,stderr=subprocess.STDOUT)
            last_print=-30
            while process.poll() is None:
                row=sample(process,start)
                if row is not None:
                    samples.append(row); resources.write(json.dumps(row)+'\n'); resources.flush()
                    if row['rss']>=32*GIB: reason='RSS_32_GiB'
                    elif row['private']>=40*GIB: reason='PRIVATE_40_GiB'
                    elif row['available']<8*GIB: reason='SYSTEM_AVAILABLE_8_GiB'
                    if row['elapsed']-last_print>=30:
                        print('LIVE',case,round(row['elapsed'],1),'s','RSS',round(row['rss']/GIB,2),'GiB',flush=True); last_print=row['elapsed']
                if time.monotonic()-start>=780: reason='EXTERNAL_780_SECONDS'
                if reason: process.kill(); break
                time.sleep(1)
            code=process.wait()
        rec=dict(case=case,exitcode=code,external_seconds=time.monotonic()-start,external_stop=reason,
                 sampled_peak_rss=max((r['rss'] for r in samples),default=0),sampled_peak_private=max((r['private'] for r in samples),default=0),
                 sampled_minimum_available=min((r['available'] for r in samples),default=None),
                 resource_samples=len(samples),reserve_matches=None,exact_key=False,training_heads_equal=False,train_labels=src['train_labels'])
        path=HERE/f'case{case}_result.json'
        if path.exists():
            rec['native']=json.loads(path.read_bytes()); found=rec['native']['key']
            if found is not None:
                rec['exact_key']=found==src['key']; prediction=encrypt(src['inputs'],found,PARAM)
                rec['reserve_matches']=sum(a==b for r,s,n in zip(prediction,src['rows'],src['cuts']) for a,b in zip(r[n:],s[n:]))
                # Exact key fixes every numerical positional input; no arbitrary input renaming.
                rec['training_heads_equal']=rec['exact_key']
        outcomes.append(rec); print('CASE TERMINAL',rec,flush=True)
        save('result.json',dict(parameter=PARAM,outcomes=outcomes,actual_fit=False,
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [cp,HERE/'PLAN.md',HERE/'run.py',HERE/'worker.py',HERE/'controls.json',
               ROOT/'experiments/naugam_swap_flow/run.py']+[p for p in HERE.iterdir() if p.name.startswith('case') and p.is_file()]}))
        if not rec['exact_key'] or rec['reserve_matches']!=210 or rec['train_labels']!=83: break

if __name__=='__main__': main()
