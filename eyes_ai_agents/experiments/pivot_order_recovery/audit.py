import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def replay(deck,rows):
    n=len(deck);heads=list(itertools.combinations(range(1,n),2));answers=[]
    for row in rows:
        positions=[deck.index(c) for c in range(n)];ops=[]
        for a,b in row:
            i,j=sorted((positions[a],positions[b]))
            if not i:
                return None
            left=positions.index(i);right=positions.index(j);pivot=positions.index(0)
            ops.append(heads.index((i,j)))
            positions[left]=0;positions[right]=i;positions[pivot]=j
        answers.append(ops)
    return answers


def source(seed,lengths):
    rng=random.Random(seed);labels=rng.sample(range(83),83);deck=rng.sample(range(13),13)
    inputs=[[rng.randrange(71) for _ in range(n)] for n in lengths]
    heads=list(itertools.combinations(range(1,13),2));rows=[]
    for ops in inputs:
        positions=[deck.index(c) for c in range(13)];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=heads[code];a=positions.index(i);b=positions.index(j);pivot=positions.index(0)
                lo,hi=sorted((a,b));row.append(labels[lo*(25-lo)//2+hi-lo-1])
                positions[a]=0;positions[b]=i;positions[pivot]=j
        rows.append(row)
    return labels,deck,inputs,rows


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for path,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];lengths=[len(full[n]) for n in names]
    assert sum(lengths)==1036 and d['train_panels']==[0,1,2,6,7,8] and d['reserve_panels']==[3,4,5]
    positives=negatives=keys=0
    for case in d['tiny']:
        n=case['n'];valid=[]
        for deck in itertools.permutations(range(n)):
            keys+=1
            if replay(deck,case['rows']) is not None:
                valid.append(deck)
        truth=bool(valid);assert truth==case['truth']
        assert case['result']['status']==('WITNESS' if truth else 'EXHAUSTED')
        if truth:
            assert tuple(case['result']['deck']) in valid;positives+=1
        else:
            negatives+=1
    for c in d['controls']:
        src=c['source'];labels,deck,inputs,rows=source(src['seed'],lengths)
        assert src['labels']==labels and src['deck']==deck and src['inputs']==inputs and src['rows']==rows
        assert digest(rows)==src['source_sha256'] and digest(inputs)==src['input_sha256']
        assert digest(dict(labels=labels,deck=deck))==src['key_sha256']
        inverse={x:i for i,x in enumerate(labels)};pairs=list(itertools.combinations(range(13),2))
        pair_rows=[[pairs[inverse[x]] for x in row if inverse[x]<78] for row in rows]
        decoded=replay(deck,pair_rows)
        assert decoded==[[x for x in ops if x<66] for ops in inputs]
        assert c['result']['status']=='UNKNOWN' and c['result']['nodes']==200001
        assert c['result']['seconds']<60 and not c['result']['reserve_exact']
    assert not d['gate_pass'] and d['actual_fits']==0
    report=dict(status='PASS',tiny_cases=len(d['tiny']),tiny_positive=positives,tiny_negative=negatives,
                exhaustive_tiny_decks=keys,independent_source_moves=4144,control_node_caps=4,
                no_recovery_claim=True,search_trees_independently_replayed=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
