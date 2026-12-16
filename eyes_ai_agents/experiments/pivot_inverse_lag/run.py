import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/pair_hole_charts/run.py'
spec=importlib.util.spec_from_file_location('inverse_lag_auxiliary',HELPER)
H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
NAMES=H.NAMES;WINDOWS=H.WINDOWS;PAIRS=list(itertools.combinations(range(13),2))


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def census(rows,aux,h,proof):
    auxiliary=set(aux);graph={c:set() for c in range(83) if c not in auxiliary};witness={}
    for p,row in enumerate(rows):
        events=[(i,row[i]) for i in range(h,len(row)) if row[i] not in auxiliary]
        for a,b,c in zip(events,events[1:],events[2:]):
            x,y=a[1],c[1]
            if x==y:
                continue
            graph[x].add(y);graph[y].add(x)
            if proof:
                raw=[p,a[0],b[0],c[0]]
                witness.setdefault((x,y),raw);witness.setdefault((y,x),raw)
    high=next((c for c in sorted(graph) if len(graph[c])>22),None)
    if high is None:
        return dict(status='DEGREE_RELAXATION_SURVIVES',max_degree=max(map(len,graph.values())))
    result=dict(status='DEGREE_CONTRADICTION',eye=high,degree=len(graph[high]))
    if proof:
        result['neighbors']=[dict(eye=d,raw_events=witness[high,d]) for d in sorted(graph[high])[:23]]
    return result


def evaluate(rows,h,proof):
    choices=H.auxiliary_sets(H.maps(rows));survivors=[];rejections=[]
    for i,aux in enumerate(choices):
        if i>=100000:
            return dict(status='UNKNOWN_CAP',choices=choices,survivors=survivors,rejections=rejections,tested=i)
        result=census(rows,aux,h,proof)
        if result['status']=='DEGREE_RELAXATION_SURVIVES':
            survivors.append(dict(auxiliary=aux,**result))
        elif proof:
            rejections.append(dict(auxiliary=aux,**result))
    return dict(status='ALL_REJECTED' if not survivors else 'NECESSARY_SURVIVORS',
                choices=choices,survivors=survivors,rejections=rejections,tested=len(choices))


def tiny():
    checked=0;equal_lag2=0
    for n in range(3,14):
        for word in itertools.product(range(2,n),repeat=3):
            state=list(range(n));out=[]
            for j in word:
                out.append({state[1],state[j]})
                state[0],state[1],state[j]=state[j],state[0],state[1]
            assert out[0]&out[2]
            equal_lag2+=out[0]==out[2];checked+=1
    assert equal_lag2>0
    return dict(words=checked,identical_lag2=equal_lag2)


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths];aux_starts=[rng.randrange(5) for _ in lengths]
    positions=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.randrange(16) for x in positions};rows=[];inputs=[];cyclic=seed%2==1
    for p,n in enumerate(lengths):
        state=starts[p][:];z=aux_starts[p] if cyclic else 0;row=[];ops=[]
        for t in range(n):
            code=codes[root((p,t))];ops.append(code)
            if code>=11:
                row.append(labels[78+(code-11+z)%5]);z=(z+1)%5 if cyclic else 0
            else:
                j=code+2;row.append(labels[PAIRS.index(tuple(sorted((state[1],state[j]))))])
                state[0],state[1],state[j]=state[j],state[0],state[1]
        rows.append(row);inputs.append(ops)
    return dict(seed=seed,rows=rows,auxiliary=sorted(labels[78:]),cyclic_auxiliary=cyclic,
                source_sha256=objhash(rows),input_sha256=objhash(inputs),
                key_sha256=objhash(dict(labels=labels,starts=starts,aux_starts=aux_starts,cyclic=cyclic)))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES];small=tiny();controls=[]
    for i in range(4):
        generated=source(638000+i,list(map(len,raw)));results=[]
        for h in (0,1,2):
            result=evaluate(generated['rows'],h,False)
            assert result['status']=='NECESSARY_SURVIVORS'
            assert any(s['auxiliary']==generated['auxiliary'] for s in result['survivors'])
            results.append(dict(payload_raw_offset=h,**result))
        controls.append(dict(source=generated,results=results))
        print('control',i,[(r['tested'],len(r['survivors'])) for r in results],flush=True)
    results=[]
    for h in (0,1,2):
        result=evaluate(raw,h,True);results.append(dict(payload_raw_offset=h,**result))
        print('target',h,result['status'],result['tested'],len(result['survivors']),flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',HELPER,Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; named payload offset',
             full_corpus_symbols=1036,tiny=small,controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
