import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];TRAIN=[0,1,2,6,7,8]


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def decode(rows,chart,n,u,cap):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2));p=len(pairs);h=len(heads)
    assert sorted(chart)==list(range(p+u))
    assert [v for v in chart if v>=p]==list(range(p,p+u))
    output=[];seen=set()
    for row in rows:
        positions=list(range(n));ops=[]
        for eye in row:
            value=chart[eye]
            if value>=p:
                code=h+value-p
            else:
                a,b=pairs[value];i,j=sorted((positions[a],positions[b]))
                if i==0:
                    return None
                left=positions.index(i);right=positions.index(j);pivot=positions.index(0)
                code=heads.index((i,j))
                positions[left]=0;positions[right]=i;positions[pivot]=j
            ops.append(code);seen.add(code)
            if len(seen)>cap:
                return None
        output.append(ops)
    return output


def oracle(rows,n,u,cap):
    p=n*(n-1)//2;tested=0
    for chart in itertools.permutations(range(p+u)):
        if [v for v in chart if v>=p]!=list(range(p,p+u)):
            continue
        tested+=1
        if decode(rows,chart,n,u,cap) is not None:
            return dict(sat=True,charts_checked=tested,witness=list(chart))
    return dict(sat=False,charts_checked=tested)


def regenerate(seed,n,u,cap,lengths):
    rng=random.Random(seed);pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    p,h=len(pairs),len(heads);labels=rng.sample(range(p+u),p+u);deck=rng.sample(range(n),n)
    palette=sorted(rng.sample(range(h),cap-u)+list(range(h,h+u)));inputs=[]
    for length in lengths:
        ops=[]
        while len(ops)<length:
            code=rng.choice(palette)
            if ops and code>=h and code==ops[-1]:
                continue
            ops.append(code)
        inputs.append(ops)
    rows=[]
    for ops in inputs:
        positions=[deck.index(c) for c in range(n)];row=[]
        for code in ops:
            if code>=h:
                row.append(labels[p+code-h]);continue
            i,j=heads[code];left=positions.index(i);right=positions.index(j);pivot=positions.index(0)
            row.append(labels[pairs.index(tuple(sorted((left,right))))])
            positions[left]=0;positions[right]=i;positions[pivot]=j
        rows.append(row)
    auxiliary_eyes=sorted(labels[p:]);canonical=[]
    for eye in range(p+u):
        value=labels.index(eye)
        if value>=p:
            canonical.append(p+auxiliary_eyes.index(eye))
        else:
            a,b=pairs[value];canonical.append(pairs.index(tuple(sorted((deck.index(a),deck.index(b))))))
    normalized=[[code if code<h else h+auxiliary_eyes.index(labels[p+code-h]) for code in ops] for ops in inputs]
    assert decode(rows,canonical,n,u,cap)==normalized
    return dict(seed=seed,n=n,u=u,cap=cap,labels=labels,physical_deck=deck,palette=palette,rows=rows,
                inputs=inputs,canonical_inputs=normalized,canonical_chart=canonical,
                source_sha256=digest(rows),input_sha256=digest(normalized),key_sha256=digest(canonical))


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    small=json.loads((HERE/'preflight.json').read_bytes());checked=positives=negatives=0
    for c in small:
        truth=oracle(c['rows'],c['n'],c['u'],c['cap'])
        assert truth==c['oracle'];checked+=truth['charts_checked']
        r=c['result'];assert bool(r['keys'])==truth['sat']
        for key in r['keys']:
            assert decode(c['rows'],key,c['n'],c['u'],c['cap']) is not None
        if truth['sat']:
            positives+=1
        else:
            negatives+=1;assert r['complete'] and r['solves'][-1]['status']=='INFEASIBLE'
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in NAMES]
    assert sum(lengths)==1036
    src=regenerate(650000,13,5,37,lengths)
    assert src==json.loads((HERE/'source.json').read_bytes())
    assert all(x!=y for row in src['rows'] for x,y in zip(row,row[1:]))
    assert len({x for ops in src['canonical_inputs'] for x in ops})<=37
    assert d['source_train_output_coverage']==len({x for p in TRAIN for x in src['rows'][p]})
    assert d['source_full_output_coverage']==len({x for row in src['rows'] for x in row})
    r=d['result'];assert digest(r['keys'])==r['freeze_sha256']
    assert len({tuple(x) for x in r['keys']})==len(r['keys'])
    assert r['complete']==bool(r['solves'] and r['solves'][-1]['status']=='INFEASIBLE')
    assert len(r['keys'])==sum(s['status'] in ('OPTIMAL','FEASIBLE') for s in r['solves'])
    valid=[]
    for key,saved in zip(r['keys'],d['frozen_decodes']):
        assert decode([src['rows'][p] for p in TRAIN],key,13,5,37) is not None
        decoded=decode(src['rows'],key,13,5,37)
        assert decoded==saved['all_decoded'] and digest(key)==saved['key_sha256']
        if decoded is not None:
            valid.append(decoded)
    exact=bool(valid) and all(x==src['canonical_inputs'] for x in valid)
    assert bool(r['complete'] and exact)==d['gate_pass'] and d['actual_fits']==0
    # A known physical key remains a positive source witness, regardless of timeout.
    assert decode(src['rows'],src['canonical_chart'],13,5,37)==src['canonical_inputs']
    report=dict(status='PASS',tiny_cases=len(small),tiny_positive=positives,tiny_negative=negatives,
                independently_tested_tiny_charts=checked,independently_regenerated_cells=1036,
                returned_large_keys=len(r['keys']),known_canonical_source_witness_valid=True,
                gate_pass=d['gate_pass'],actual_fits=0,native_complete=r['complete'],
                native_statuses=[s['status'] for s in r['solves']],
                large_native_completeness_independently_proved=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
