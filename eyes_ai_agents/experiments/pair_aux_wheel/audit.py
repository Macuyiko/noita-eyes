import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/pair_cycle_shapes/audit.py'
spec=importlib.util.spec_from_file_location('independent_map_audit',PREVIOUS)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
WINDOWS=A.WINDOWS;NAMES=A.NAMES


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def regenerate(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in lengths];phases=[rng.randrange(5) for _ in lengths]
    steps=sorted(rng.sample(range(1,5),2))
    cells=[(p,t) for p,n in enumerate(lengths) for t in range(n)]
    adjacency={c:set() for c in cells}
    for a,s,b,t,n in WINDOWS:
        for k in range(1,n):
            x,y=(a,s+k),(b,t+k);adjacency[x].add(y);adjacency[y].add(x)
    remaining=set(cells);owner={};group=0
    while remaining:
        found=set();stack=[min(remaining)]
        while stack:
            x=stack.pop()
            if x not in found:
                found.add(x);stack.extend(adjacency[x]-found)
        for x in found:
            owner[x]=group
        remaining-=found;group+=1
    codes={}
    for x in cells:
        codes[owner[x]]=rng.randrange(37)
    heads=list(itertools.combinations(range(1,13),2))[:35];rows=[];inputs=[]
    for p,n in enumerate(lengths):
        position=[starts[p].index(c) for c in range(13)];z=phases[p];row=[];ops=[]
        for t in range(n):
            code=codes[owner[p,t]];ops.append(code)
            if code>=35:
                z=(z+steps[code-35])%5;row.append(labels[78+z])
            else:
                i,j=heads[code];pivot=position.index(0);a=position.index(i);b=position.index(j)
                lo,hi=sorted((a,b));row.append(labels[lo*(25-lo)//2+hi-lo-1])
                position[a]=0;position[b]=i;position[pivot]=j
        rows.append(row);inputs.append(ops)
    key=dict(labels=labels,starts=starts,phases=phases,steps=steps)
    return rows,inputs,key


def keys(aux,edges,maps):
    answer=[]
    for tail in itertools.permutations(aux[1:]):
        cycle=(aux[0],)+tail
        successor=dict(zip(cycle,cycle[1:]+cycle[:1]))
        powers=[{a:a for a in aux}]
        for k in range(1,5):
            powers.append({a:successor[powers[-1][a]] for a in aux})
        # Each partial relative map must extend to a power of this five-cycle.
        if any(not any(all(power[a]==b for a,b in m.items() if a in aux) for power in powers) for m in maps):
            continue
        for size in (1,2):
            for steps in itertools.combinations(range(1,5),size):
                allowed={(a,powers[k][a]) for a in aux for k in steps}
                if edges<=allowed:
                    answer.append(dict(wheel=list(cycle),steps=list(steps)))
    return sorted(answer,key=lambda x:(x['wheel'],len(x['steps']),x['steps']))


def tiny():
    # All six-input wheel words for every permitted step set and initial phase.
    checked=0
    for size in (1,2):
        for steps in itertools.combinations(range(1,5),size):
            for word in itertools.product(steps,repeat=6):
                reference=None
                for start in range(5):
                    z=start;out=[]
                    for step in word:
                        before=z;z=(z+step)%5;out.append(z)
                        assert z!=before and (z-step)%5==before
                        assert [s for s in steps if (before+s)%5==z]==[step]
                    pattern=[out.index(x) for x in out]
                    if reference is None:
                        reference=pattern
                    assert pattern==reference
                    assert all(a!=b for a,b in zip(out,out[1:]))
                    checked+=1
    return checked


def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[n] for n in NAMES];assert sum(map(len,rows))==1036
    datasets=[(rows,receipt['results'])];moves=0
    for c in receipt['controls']:
        src=c['source'];rr,inputs,key=regenerate(src['seed'],list(map(len,rows)))
        assert rr==src['rows'] and digest(rr)==src['source_sha256']
        assert digest(inputs)==src['input_sha256'] and digest(key)==src['key_sha256']
        assert all(a!=b for row in rr for a,b in zip(row,row[1:]))
        datasets.append((rr,c['results']));moves+=sum(map(len,rr))
    checked=0;target_diagnostics=[];certificates=[]
    for dataset_index,(rr,results) in enumerate(datasets):
        maps=A.rawmaps(rr);choices=A.auxsets(maps)
        for r in results:
            assert r['tested_auxiliary_sets']==len(choices)
            assert [x['auxiliary'] for x in r['records']]==choices
            surviving=0;key_count=0;loops=0;branching=0;chart_fail=0
            for saved in r['records']:
                aux=saved['auxiliary'];selected=set(aux);edges=set()
                witness=None
                for panel,row in enumerate(rr):
                    previous=None
                    for position in range(r['payload_raw_offset'],len(row)):
                        symbol=row[position]
                        if symbol in selected:
                            if previous is not None:
                                edges.add((previous[1],symbol))
                                if symbol==previous[1] and witness is None:
                                    witness=[panel,previous[0],position,symbol]
                            previous=(position,symbol)
                if any(a==b for a,b in edges):
                    found=[];loops+=1
                    if dataset_index==0 and r['payload_raw_offset']==2:
                        p,i,j,symbol=witness
                        assert 2<=i<j<len(rr[p]) and rr[p][i]==rr[p][j]==symbol
                        assert symbol in selected and all(x not in selected for x in rr[p][i+1:j])
                        certificates.append(dict(auxiliary=aux,witness=witness))
                else:
                    found=keys(aux,edges,maps)
                    if not found:
                        if max(sum(a==v for a,b in edges) for v in aux)>2:
                            branching+=1
                        else:
                            chart_fail+=1
                expected=sorted(saved['survivors'],key=lambda x:(x['wheel'],len(x['steps']),x['steps']))
                assert found==expected
                surviving+=bool(found);key_count+=len(found);checked+=1
            assert surviving==r['surviving_auxiliary_sets'] and key_count==r['surviving_keys']
            if dataset_index==0:
                assert surviving==0
                target_diagnostics.append(dict(h=r['payload_raw_offset'],loops=loops,branching=branching,chart_fail=chart_fail))
        print('dataset',dataset_index,'classes',len(choices),'checked',flush=True)
    assert len(certificates)==1573
    certificate_path=HERE/'loop_certificates.json'
    certificate_path.write_text(json.dumps(certificates,separators=(',',':'))+'\n',encoding='utf-8')
    report=dict(status='PASS',auxiliary_class_framings=checked,independent_source_moves=moves,
                tiny_wheel_words=tiny(),target_diagnostics=target_diagnostics,
                loop_certificate_sha256=hashlib.sha256(certificate_path.read_bytes()).hexdigest(),
                reused_independent_audit_sha256=hashlib.sha256(PREVIOUS.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
