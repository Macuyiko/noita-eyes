import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/pair_aux_wheel/audit.py'
spec=importlib.util.spec_from_file_location('independent_wheel_audit',PREVIOUS)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
A=P.A


def regenerate(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths];phases=[rng.randrange(5) for _ in lengths]
    steps=sorted(rng.sample(range(1,5),2));rate=rng.randrange(1,5)
    cells=[(p,t) for p,n in enumerate(lengths) for t in range(n)]
    graph={x:set() for x in cells}
    for a,s,b,t,n in A.WINDOWS:
        for k in range(1,n):
            x,y=(a,s+k),(b,t+k);graph[x].add(y);graph[y].add(x)
    remaining=set(cells);owner={};group=0
    while remaining:
        found=set();stack=[min(remaining)]
        while stack:
            x=stack.pop()
            if x not in found:
                found.add(x);stack.extend(graph[x]-found)
        for x in found:
            owner[x]=group
        group+=1;remaining-=found
    codes={}
    for x in cells:
        codes[owner[x]]=rng.randrange(37)
    heads=list(itertools.combinations(range(1,13),2))[:35];rows=[];inputs=[]
    for p,n in enumerate(lengths):
        position=[starts[p].index(c) for c in range(13)];z=phases[p];row=[];ops=[]
        for t in range(n):
            code=codes[owner[p,t]];ops.append(code)
            if code<35:
                i,j=heads[code];pivot=position.index(0);a=position.index(i);b=position.index(j)
                lo,hi=sorted((a,b));row.append(labels[lo*(25-lo)//2+hi-lo-1])
                position[a]=0;position[b]=i;position[pivot]=j
                z=(z+rate)%5
            else:
                z=(z+steps[code-35])%5;row.append(labels[78+z])
        rows.append(row);inputs.append(ops)
    key=dict(labels=labels,starts=starts,phases=phases,steps=steps,rate=rate)
    return rows,inputs,key


def keys(aux,events,maps):
    answer=[]
    for tail in itertools.permutations(aux[1:]):
        cycle=(aux[0],)+tail;successor=dict(zip(cycle,cycle[1:]+cycle[:1]))
        powers=[{a:a for a in aux}]
        for k in range(1,5):
            powers.append({a:successor[powers[-1][a]] for a in aux})
        if any(not any(all(power[a]==b for a,b in m.items() if a in aux) for power in powers) for m in maps):
            continue
        for rate in range(5):
            for size in (1,2):
                for steps in itertools.combinations(range(1,5),size):
                    if all(any(powers[(rate*gap+step)%5][a]==b for step in steps) for a,b,gap in events):
                        answer.append(dict(wheel=list(cycle),rate=rate,steps=list(steps)))
    return sorted(answer,key=lambda x:(x['wheel'],x['rate'],len(x['steps']),x['steps']))


def tiny():
    checked=0
    for rate in range(5):
        for size in (1,2):
            for steps in itertools.combinations(range(1,5),size):
                for word in itertools.product((-1,)+steps,repeat=6):
                    reference=None
                    for start in range(5):
                        z=start;aux=[];last_aux=None;previous_category=None
                        for t,step in enumerate(word):
                            before=z
                            if step==-1:
                                z=(z+rate)%5
                                assert (z-rate)%5==before
                            else:
                                z=(z+step)%5;aux.append(z)
                                assert (z-step)%5==before
                                assert [s for s in steps if (before+s)%5==z]==[step]
                                if previous_category=='aux':
                                    assert z!=last_aux[1]
                                if last_aux is not None:
                                    previous_t,previous_z=last_aux
                                    assert (z-previous_z-rate*(t-previous_t-1))%5==step
                                last_aux=(t,z)
                            previous_category='pair' if step==-1 else 'aux'
                        pattern=[aux.index(x) for x in aux]
                        if reference is None:
                            reference=pattern
                        assert pattern==reference
                        checked+=1
    return checked


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for path,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in A.NAMES];assert sum(map(len,rows))==1036
    datasets=[(rows,d['results'])];source_moves=0
    for c in d['controls']:
        src=c['source'];rr,inputs,key=regenerate(src['seed'],list(map(len,rows)))
        assert rr==src['rows'] and P.digest(rr)==src['source_sha256']
        assert P.digest(inputs)==src['input_sha256'] and P.digest(key)==src['key_sha256']
        assert all(a!=b for row in rr for a,b in zip(row,row[1:]))
        datasets.append((rr,c['results']));source_moves+=sum(map(len,rr))
    checked=0;zero_witnesses=0
    for dataset_index,(rr,results) in enumerate(datasets):
        maps=A.rawmaps(rr);choices=A.auxsets(maps)
        for r in results:
            assert [s['auxiliary'] for s in r['records']]==choices
            assert len(choices)==r['tested_auxiliary_sets']
            key_count=classes=zero_count=0
            for saved in r['records']:
                aux=saved['auxiliary'];selected=set(aux);events=set();has_zero=False
                for row in rr:
                    previous=None
                    for t in range(r['payload_raw_offset'],len(row)):
                        eye=row[t]
                        if eye in selected:
                            if previous is not None:
                                old_t,old_eye=previous;events.add((old_eye,eye,(t-old_t-1)%5))
                                has_zero |= old_eye==eye and (t-old_t)%5==1
                            previous=(t,eye)
                assert has_zero==(saved['zero_step_witness'] is not None)
                if has_zero:
                    p,i,j,x=saved['zero_step_witness']
                    assert r['payload_raw_offset']<=i<j<len(rr[p]) and (j-i)%5==1
                    assert rr[p][i]==rr[p][j]==x and x in selected
                    assert all(y not in selected for y in rr[p][i+1:j])
                    found=[];zero_count+=1;zero_witnesses+=1
                else:
                    found=keys(aux,events,maps)
                expected=sorted(saved['survivors'],key=lambda x:(x['wheel'],x['rate'],len(x['steps']),x['steps']))
                assert found==expected
                key_count+=len(found);classes+=bool(found);checked+=1
            assert key_count==r['surviving_keys'] and classes==r['surviving_auxiliary_sets']
            assert zero_count==r['zero_step_rejections']
            if dataset_index==0:
                assert classes==0
        print('dataset',dataset_index,'classes',len(choices),'checked',flush=True)
    report=dict(status='PASS',auxiliary_class_framings=checked,zero_step_raw_certificates=zero_witnesses,
                independent_source_moves=source_moves,tiny_category_words=tiny(),
                reused_independent_audit_sha256=hashlib.sha256(PREVIOUS.read_bytes()).hexdigest(),
                reused_map_class_audit_sha256=hashlib.sha256((ROOT/'experiments/pair_cycle_shapes/audit.py').read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
