import importlib.util
import itertools
import json
import random
import time
from collections import Counter
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/isomorph_context_null/run.py'
spec=importlib.util.spec_from_file_location('frozen_euler',HELPER);H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
ANCHORS={'E4':(68,102),'W4':(71,105)}
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def occurrences(a,path):return sum(a[i:i+len(path)]==path for i in range(len(a)-len(path)+1))
def statistic(c):
    suffix=[(name,i,row[i:],H.canonical(row[i:])) for name,row in c.items() for i in range(len(row))]
    best=dict(R=0,length=0,distinct=0,witness=None)
    for k,(an,i,a,pa) in enumerate(suffix):
        for bn,j,b,pb in suffix[k+1:]:
            if an=='E4' and bn=='W4' and j-i==3:continue
            bound=min(len(a),len(b),j-i if an==bn else 100000)
            if bound<=best['R']:continue
            q=distinct=0
            while q<bound and a[q]!=b[q] and pa[q]==pb[q]:
                if pa[q]==distinct:distinct+=1
                q+=1
            if (q-distinct,q)>(best['R'],best['length']):best=dict(R=q-distinct,length=q,distinct=distinct,witness=[an,i,bn,j,q])
    return best
def main():
    start=time.monotonic();corpus=ROOT/'data/corpus.json';c=json.loads(corpus.read_bytes())['full'];assert sum(map(len,c.values()))==1036
    protected=H.repeated(c);paths={name:[p for p in H.atoms(a,protected) if len(p)>=4] for name,a in c.items()}
    controls=[];seen={json.dumps(c,sort_keys=True)}
    for seed in range(759000,759016):
        rng=random.Random(seed);record=dict(seed=seed,status='UNKNOWN_ADMISSION')
        for attempt in range(32):
            out={}
            for name,a in c.items():
                if name in ANCHORS:
                    s,e=ANCHORS[name];left=H.trail(a[:s+1],rng,protected);right=H.trail(a[e-1:],rng,protected)
                    out[name]=left[:-1]+a[s:e]+right[1:]
                else:out[name]=H.trail(a,rng,protected)
            record['attempts']=attempt+1
            changed=sum(x!=y for name in c for x,y in zip(c[name],out[name],strict=True));key=json.dumps(out,sort_keys=True)
            if changed<64 or key in seen or H.repeated(out)!=protected:continue
            if any(occurrences(out[name],p)!=occurrences(c[name],p) for name in c for p in paths[name]):continue
            for name,a in c.items():
                b=out[name];assert Counter(a)==Counter(b) and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
                assert a[:4]==b[:4] and a[-1]==b[-1]
            for name,(s,e) in ANCHORS.items():assert out[name][s:e]==c[name][s:e]
            seen.add(key);record.update(status='ADMITTED',changed=changed,full=out);break
        controls.append(record)
    save('controls.json',controls)
    plant=[(7*i+i//9)%17 for i in range(40)]
    positive=statistic({'A':plant,'B':[(x+29)%83 for x in plant]});assert positive['R']==23
    negative=statistic({'A':list(range(60)),'B':[(x+29)%83 for x in range(60)]});assert negative['R']==0
    actual=statistic(c);evaluated=[]
    for record in controls:
        assert time.monotonic()-start<180,'Budget exhausted; partial run, no aggregate claim'
        if record['status']=='ADMITTED':
            r=statistic(record['full']);evaluated.append(dict(seed=record['seed'],statistic=r));print(record['seed'],r,flush=True)
    result=dict(actual=actual,controls=evaluated,admitted=len(evaluated),at_least_actual=sum(r['statistic']['R']>=actual['R'] for r in evaluated),
                seconds=time.monotonic()-start,calibration=dict(positive=positive,all_distinct=negative),
                coordinates='zero-based/header-inclusive/half-open',
                hashes={str(p.relative_to(ROOT)):sha(p) for p in [corpus,HELPER,HERE/'PLAN.md',Path(__file__),HERE/'controls.json']})
    save('result.json',result);print(json.dumps(dict(actual=actual,admitted=len(evaluated),at_least_actual=result['at_least_actual'],seconds=result['seconds'])))
if __name__=='__main__':main()
