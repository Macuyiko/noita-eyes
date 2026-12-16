import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/pair_aux_wheel/run.py'
spec=importlib.util.spec_from_file_location('wheel_model',PREVIOUS)
W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)


def evaluate(rows,h):
    maps=W.H.maps(rows);choices=W.H.auxiliary_sets(maps);records=[]
    for aux in choices:
        selected=set(aux);events=[];certificate=None
        for panel,row in enumerate(rows):
            stream=[(i,x) for i,x in enumerate(row) if i>=h and x in selected]
            for (i,a),(j,b) in zip(stream,stream[1:]):
                events.append((a,b,(j-i-1)%5))
                if a==b and (j-i)%5==1 and certificate is None:
                    certificate=[panel,i,j,a]
        survivors=[]
        if certificate is None:
            for tail in itertools.permutations(aux[1:]):
                wheel=(aux[0],)+tail;phase={x:i for i,x in enumerate(wheel)}
                if any(len({(phase[b]-phase[a])%5 for a,b in m.items() if a in selected})>1 for m in maps):
                    continue
                for rate in range(5):
                    required={(phase[b]-phase[a]-rate*gap)%5 for a,b,gap in events}
                    for steps in W.STEPS:
                        if required<=set(steps):
                            survivors.append(dict(wheel=wheel,rate=rate,steps=steps))
        records.append(dict(auxiliary=aux,survivors=survivors,zero_step_witness=certificate))
    return dict(payload_raw_offset=h,tested_auxiliary_sets=len(choices),records=records,
                surviving_auxiliary_sets=sum(bool(r['survivors']) for r in records),
                surviving_keys=sum(len(r['survivors']) for r in records),
                zero_step_rejections=sum(r['zero_step_witness'] is not None for r in records))


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths];phases=[rng.randrange(5) for _ in lengths]
    steps=sorted(rng.sample(range(1,5),2));rate=rng.randrange(1,5)
    cells=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={x:x for x in cells}
    def root(x):
        while x!=parent[x]:
            x=parent[x]
        return x
    for a,s,b,t,n in W.H.WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.randrange(37) for x in cells};rows=[];inputs=[]
    for p,n in enumerate(lengths):
        cards=starts[p][:];z=phases[p];row=[];ops=[]
        for t in range(n):
            code=codes[root((p,t))];ops.append(code)
            if code>=35:
                z=(z+steps[code-35])%5;row.append(labels[78+z])
            else:
                i,j=W.HEADS[code]
                row.append(labels[W.PAIRS.index(tuple(sorted((cards[i],cards[j]))))])
                cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
                z=(z+rate)%5
        rows.append(row);inputs.append(ops)
    wheel=labels[78:];anchor=wheel.index(min(wheel));wheel=wheel[anchor:]+wheel[:anchor]
    key=dict(labels=labels,starts=starts,phases=phases,steps=steps,rate=rate)
    return dict(seed=seed,rows=rows,input_sha256=W.objhash(inputs),source_sha256=W.objhash(rows),
                key_sha256=W.objhash(key),normalized_wheel=wheel,rate=rate,steps=steps)


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in W.H.NAMES];assert sum(map(len,rows))==1036
    controls=[]
    for seed in range(641000,641004):
        src=source(seed,list(map(len,rows)));results=[]
        for h in (0,1,2):
            r=evaluate(src['rows'],h)
            true=next(x for x in r['records'] if x['auxiliary']==sorted(src['normalized_wheel']))
            assert any(list(s['wheel'])==src['normalized_wheel'] and s['rate']==src['rate'] and list(s['steps'])==src['steps'] for s in true['survivors'])
            results.append(r)
        controls.append(dict(source=src,results=results))
        print('source',seed,[(r['tested_auxiliary_sets'],r['surviving_auxiliary_sets'],r['surviving_keys']) for r in results],flush=True)
    results=[evaluate(rows,h) for h in (0,1,2)]
    print('target',[(r['tested_auxiliary_sets'],r['surviving_auxiliary_sets'],r['zero_step_rejections']) for r in results],flush=True)
    files=[ROOT/'data/corpus.json',PREVIOUS,W.HELPER,HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (HERE/'result.json').write_text(json.dumps(dict(hashes=hashes,controls=controls,results=results),separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
