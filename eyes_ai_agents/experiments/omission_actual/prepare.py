import hashlib,importlib.util,json,random
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('unchanged_omission',P.parent/'keyed_previous_omission/engine.py');e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
def repeated(rows):
    x=Counter(tuple(a[i:i+4]) for a in rows for i in range(len(a)-3));return {k:v for k,v in x.items() if v>1}
def rearrange(a,rng,protected):
    flags=[False]*(len(a)-1)
    for i in range(len(a)-3):
        if tuple(a[i:i+4]) in protected:flags[i:i+3]=[True]*3
    flags[:3]=[True]*3;flags[-3:]=[True]*3
    paths=[];i=0
    while i<len(flags):
        j=i+1
        if flags[i]:
            while j<len(flags) and flags[j]:j+=1
        paths.append(a[i:j+1]);i=j
    if len(paths)<3:return a.copy()
    first,last=paths[0],paths[-1];middle=paths[1:-1];adj=defaultdict(list)
    for i,x in enumerate(middle):adj[x[0]].append(i)
    for v in adj.values():rng.shuffle(v)
    stack=[first[-1]];incoming=[];out=[]
    while stack:
        v=stack[-1]
        if adj[v]:
            k=adj[v].pop();incoming.append(k);stack.append(middle[k][-1])
        else:
            stack.pop()
            if incoming:out.append(incoming.pop())
    result=first.copy()
    for k in reversed(out):assert result[-1]==middle[k][0];result.extend(middle[k][1:])
    assert result[-1]==last[0];result.extend(last[1:]);assert len(result)==len(a)
    return result
def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text());names=c['names'];rows=[c['full'][n] for n in names];assert sum(map(len,rows))==1036
    protected=repeated(rows);rng=random.Random(242000);control=None
    for attempt in range(32):
        candidate=[]
        for a in rows:
            cut=2*len(a)//3;candidate.append(rearrange(a[:cut],rng,protected)+rearrange(a[cut:],rng,protected))
        changed=sum(x!=y for a,b in zip(rows,candidate) for x,y in zip(a,b))
        if changed<64 or repeated(candidate)!=protected:continue
        for a,b in zip(rows,candidate):
            cut=2*len(a)//3
            for x,y in [(a[:cut],b[:cut]),(a[cut:],b[cut:])]:
                assert Counter(x)==Counter(y) and Counter(zip(x,x[1:]))==Counter(zip(y,y[1:])) and x[:4]==y[:4] and x[-4:]==y[-4:]
        control=dict(rows=candidate,seed=242000,attempt=attempt+1,changed=changed);break
    assert control is not None,'UNKNOWN_CONTROL_ADMISSION'
    old=P.parent/'keyed_previous_omission';model=old/'en_letters_model.npz'
    plantnpz=old/'en_letters_0_original_input.npz';meta=json.loads((old/'en_letters_0_original_input.json').read_text())
    assert meta['input_sha256']==sha(plantnpz) and meta['model_sha256']==sha(model)
    M=np.load(model);assert len(M['p1'])==26
    cases=[]
    for name,full,seed in [('actual',rows,242101),('control',control['rows'],242201)]:
        prefix=[a[:2*len(a)//3] for a in full];raw,prev,starts,lengths,windows,pw,ps=e.layout(prefix)
        dest=P/(name+'.npz');np.savez(dest,raw=raw,prev=prev,starts=starts,lengths=lengths,windows=windows,pw=pw,ps=ps)
        cases.append(dict(name=name,full=full,npz=str(dest),seed=seed))
    cases.append(dict(name='retained_plant',npz=str(plantnpz),seed=242301))
    for case in cases:
        case['npz']=str(Path(case['npz']).resolve())
        job=dict(input_npz=case['npz'],input_sha256=sha(Path(case['npz'])),model_npz=str(model.resolve()),model_sha256=sha(model),fit_seed=case['seed'],restarts=16,proposals=1000000,seconds=600)
        (P/(case['name']+'.input.json')).write_text(json.dumps(job,indent=2)+'\n')
    # Mechanical roundtrip on the retained plant; never supply truth to worker.
    sources=json.loads((old/'sources.json').read_text());plant=sources['sources']['en_letters'][0]
    assert e.decode(plant['raw'],plant['C'])==plant['codes'] and e.encode(plant['codes'],plant['C'])==plant['raw']
    previous_audit=json.loads((old/'audit.json').read_text())
    data=dict(names=names,cases=cases,control=control,input_sha256=sha(cp),model_sha256=sha(model),
              sources_sha256=sha(old/'sources.json'),prior_audit_sha256=sha(old/'audit.json'),
              dependencies={str(x.relative_to(ROOT)).replace('\\','/'):sha(x) for x in [old/'engine.py',old/'worker.py',old/'native_trace.npz',P.parent/'keyed_rank/run.py',P.parent/'homophonic_language/language.py']},
              prior_audit_status=previous_audit.get('status'),prepare_sha256=sha(Path(__file__)))
    (P/'inputs.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(dict(control_changes=control['changed'],attempt=control['attempt'],cases=[x['name'] for x in cases])))
if __name__=='__main__':main()
