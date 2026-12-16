import hashlib
import importlib.util
import json
import random
from collections import Counter
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('small_euler',P.parent/'isomorph_context_null/run.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def statistic(c):
    suffix=[(n,i,a[i:],h.canonical(a[i:])) for n,a in c.items() for i in range(len(a))]
    best=dict(score=0,length=0,distinct=0,witness=None)
    for k,(an,i,a,pa) in enumerate(suffix):
        for bn,j,b,pb in suffix[k+1:]:
            bound=min(len(a),len(b))
            if bound<=best['score']:continue
            q=d=0
            while q<bound and a[q]!=b[q] and pa[q]==pb[q]:
                if pa[q]==d:d+=1
                q+=1
            if (q-d,q)>(best['score'],best['length']):
                best=dict(score=q-d,length=q,distinct=d,witness=[an,i,bn,j,q])
    return best

def main():
    raw=(ROOT/'data/corpus.json').read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(raw)['full'];assert sum(map(len,c.values()))==1036
    protected=h.repeated(c);controls=[];seen={json.dumps(c,sort_keys=True)}
    for j in range(16):
        rng=random.Random(234000+j);record=dict(seed=234000+j,status='UNKNOWN_ADMISSION',attempts=0)
        for attempt in range(32):
            out={n:h.trail(a,rng,protected) for n,a in c.items()}
            changed=sum(x!=y for n in c for x,y in zip(c[n],out[n]));record['attempts']=attempt+1
            key=json.dumps(out,sort_keys=True)
            if changed<64 or key in seen or h.repeated(out)!=protected:continue
            for n,a in c.items():
                b=out[n];assert Counter(a)==Counter(b) and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
                assert a[:4]==b[:4] and a[-1]==b[-1]
            seen.add(key);record.update(status='ADMITTED',changed=changed,full=out);break
        controls.append(record)
    (P/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
    source=[(7*i+i//9)%17 for i in range(40)]
    positive=statistic({'A':source,'B':[(x+29)%83 for x in source]})
    assert positive['score']==40-len(set(source)) and positive['length']==40
    negative=statistic({'A':list(range(60)),'B':[(x+29)%83 for x in range(60)]})
    assert negative['score']==0
    actual=statistic(c);evaluated=[]
    for record in controls:
        if record['status']=='ADMITTED':
            s=statistic(record['full']);evaluated.append(dict(seed=record['seed'],statistic=s));print(record['seed'],s,flush=True)
    r=dict(input_sha256=sha(raw),plan_sha256=sha((P/'PLAN.md').read_bytes()),
           code_sha256=sha(Path(__file__).read_bytes()),helper_sha256=sha((P.parent/'isomorph_context_null/run.py').read_bytes()),
           controls_sha256=sha((P/'controls.json').read_bytes()),calibration=dict(positive=positive,all_distinct=negative),
           actual=actual,controls=evaluated,at_least_actual=sum(x['statistic']['score']>=actual['score'] for x in evaluated))
    (P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(actual=actual,at_least_actual=r['at_least_actual'],admitted=len(evaluated))))
if __name__=='__main__':main()
