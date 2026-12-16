import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/pair_hole_charts/run.py'
spec=importlib.util.spec_from_file_location('aux_wheel_helper',HELPER)
H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
STEPS=[s for k in (1,2) for s in itertools.combinations(range(1,5),k)]
PAIRS=list(itertools.combinations(range(13),2))
HEADS=list(itertools.combinations(range(1,13),2))[:35]


def objhash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def evaluate(rows,h):
    ops=H.maps(rows);choices=H.auxiliary_sets(ops);records=[]
    for aux in choices:
        selected=set(aux);edges=set()
        for row in rows:
            events=[x for x in row[h:] if x in selected]
            edges.update(zip(events,events[1:]))
        survivors=[]
        # A loop or three distinct successors cannot be represented by <=2 nonzero steps.
        if not any(a==b for a,b in edges) and all(sum(a==x for a,b in edges)<=2 for x in aux):
            for tail in itertools.permutations(aux[1:]):
                wheel=(aux[0],)+tail;phase={c:i for i,c in enumerate(wheel)}
                shifts=[{(phase[b]-phase[a])%5 for a,b in m.items() if a in selected} for m in ops]
                if any(len(s)>1 for s in shifts):
                    continue
                required={(phase[b]-phase[a])%5 for a,b in edges}
                for steps in STEPS:
                    if required<=set(steps):
                        survivors.append(dict(wheel=wheel,steps=steps))
        records.append(dict(auxiliary=aux,survivors=survivors))
    return dict(payload_raw_offset=h,tested_auxiliary_sets=len(choices),records=records,
                surviving_auxiliary_sets=sum(bool(r['survivors']) for r in records),
                surviving_keys=sum(len(r['survivors']) for r in records))


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths];phases=[rng.randrange(5) for _ in lengths]
    steps=sorted(rng.sample(range(1,5),2))
    cells=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={c:c for c in cells}
    def root(x):
        while x!=parent[x]:
            x=parent[x]
        return x
    for a,s,b,t,n in H.WINDOWS:
        for k in range(1,n):
            parent[root((a,s+k))]=root((b,t+k))
    codes={root(c):rng.randrange(37) for c in cells};rows=[];inputs=[]
    for p,n in enumerate(lengths):
        state=starts[p][:];z=phases[p];row=[];ops=[]
        for t in range(n):
            code=codes[root((p,t))];ops.append(code)
            if code>=35:
                z=(z+steps[code-35])%5;row.append(labels[78+z])
            else:
                i,j=HEADS[code];row.append(labels[PAIRS.index(tuple(sorted((state[i],state[j]))))])
                state[0],state[i],state[j]=state[i],state[j],state[0]
        rows.append(row);inputs.append(ops)
    wheel=labels[78:];anchor=wheel.index(min(wheel));wheel=wheel[anchor:]+wheel[:anchor]
    key=dict(labels=labels,starts=starts,phases=phases,steps=steps)
    return dict(seed=seed,rows=rows,input_sha256=objhash(inputs),source_sha256=objhash(rows),
                key_sha256=objhash(key),normalized_wheel=wheel,steps=steps)


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in H.NAMES];assert sum(map(len,rows))==1036
    controls=[]
    for seed in range(640000,640004):
        src=source(seed,list(map(len,rows)));results=[]
        for h in (0,1,2):
            r=evaluate(src['rows'],h)
            true=next(x for x in r['records'] if x['auxiliary']==sorted(src['normalized_wheel']))
            assert any(list(s['wheel'])==src['normalized_wheel'] and list(s['steps'])==src['steps'] for s in true['survivors'])
            results.append(r)
        controls.append(dict(source=src,results=results))
        print('source',seed,[(r['tested_auxiliary_sets'],r['surviving_auxiliary_sets'],r['surviving_keys']) for r in results],flush=True)
    results=[evaluate(rows,h) for h in (0,1,2)]
    print('target',[(r['tested_auxiliary_sets'],r['surviving_auxiliary_sets'],r['surviving_keys']) for r in results],flush=True)
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT/'data/corpus.json',HELPER,HERE/'PLAN.md',Path(__file__)]}
    (HERE/'result.json').write_text(json.dumps(dict(hashes=hashes,controls=controls,results=results),separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
