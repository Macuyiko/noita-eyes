"""Class partitions constrained by one through five plaintext-controlled moves."""
from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random
import z3

ROOT=Path(__file__).resolve().parents[1]


def constraints(raw,plain,start=0,max_lag=5):
    clauses={}
    for lag in range(1,max_lag+1):
        positives=[]
        by_start=defaultdict(list)
        by_end=defaultdict(list)
        for p,row in raw.items():
            text=plain[p]
            assert len(text)==len(row)
            for i in range(len(row)-lag):
                word=tuple(text[i:i+lag])
                x,y=text[i],text[i+lag]
                flag=row[i]==row[i+lag]
                entry=(word,x,y,flag,p,i+start)
                by_start[x].append(entry)
                if flag:
                    positives.append(entry)
                    by_end[y].append(entry)
        for a in positives:
            for b in itertools.chain(by_start[a[1]],by_end[a[2]]):
                _,x,y,hit,_,_=b
                if not (a[1]==x and ((a[2]==y)!=hit) or hit and a[2]==y and a[1]!=x):
                    continue
                clause=frozenset(tuple(sorted((u,v))) for u,v in zip(a[0],b[0]) if u!=v)
                if clause not in clauses:
                    clauses[clause]=dict(lag=lag,first=a,second=b)
    # A smaller disjunction implies any superset.
    minimal={}
    for clause in sorted(clauses,key=lambda c:(len(c),sorted(c))):
        if not any(frozenset(sub) in minimal for k in range(len(clause)) for sub in itertools.combinations(clause,k)):
            minimal[clause]=clauses[clause]
    return minimal


def solve(cs,plain):
    letters=sorted({c for text in plain.values() for c in text})
    if frozenset() in cs:
        return dict(impossible_even_separate=cs[frozenset()])
    variables={c:z3.Int(f'c{i}') for i,c in enumerate(letters)}
    for k in range(1,len(letters)+1):
        s=z3.Solver()
        s.set(timeout=3000)
        s.add(variables[letters[0]]==0)
        for i,x in enumerate(letters):
            s.add(variables[x]>=0,variables[x]<min(k,i+1))
        for clause in cs:
            s.add(z3.Or(*(variables[x]!=variables[y] for x,y in clause)))
        verdict=s.check()
        if verdict==z3.unknown:
            return dict(unknown_at=k)
        if verdict==z3.sat:
            m=s.model()
            assignment={x:m.eval(v).as_long() for x,v in variables.items()}
            assert all(any(assignment[x]!=assignment[y] for x,y in clause) for clause in cs)
            return dict(minimum=k,assignment=assignment)
    raise AssertionError


def check():
    rng=random.Random(1375)
    for _ in range(18):
        perm=[rng.sample(range(11),11) for _ in range(3)]
        cls=[0,1,2,0,1,2,0]
        raw={}
        plain={}
        for p in range(4):
            deck=rng.sample(range(11),11)
            row=[]
            heads=rng.choices(range(7),k=35)
            for h in heads:
                row.append(deck[h])
                deck=[deck[i] for i in perm[cls[h]]]
            raw[p]=row
            plain[p]=heads
        cs=constraints(raw,plain)
        assert all(any(cls[x]!=cls[y] for x,y in c) for c in cs)
        found=solve(cs,plain)['minimum']
        assert found<=3
        assert not any(all(any(g[x]!=g[y] for x,y in c) for c in cs)
                       for g in itertools.product(range(found-1),repeat=7))


if __name__=='__main__':
    check()
    corpus=ROOT/'data/corpus.json'
    prior=ROOT/'experiments/inverse_successor_head/result.json'
    control=ROOT/'experiments/omission_actual/inputs.json'
    real=json.loads(corpus.read_text())['full']
    cr=next(c['full'] for c in json.loads(control.read_text())['cases'] if c['name']=='control')
    ctrl=dict(zip(real,cr))
    report=[]
    for case in json.loads(prior.read_text(encoding='utf-8'))['cases']:
        raw={n:r[2:] for n,r in (real if case['name']=='actual' else ctrl).items()}
        p={n:[None]*len(row) for n,row in raw.items()}
        for event in case['result']['events']:
            row=p[event['panel']]
            for j,c in enumerate(event['pair'],event['source_input_start']-1):
                assert row[j] in (None,c)
                row[j]=c
        assert all(None not in row for row in p.values())
        cs=constraints(raw,p,2)
        answer=solve(cs,p)
        report.append(dict(profile=case['profile'],name=case['name'],clauses=len(cs),result=answer))
        print(case['name'],case['profile'],len(cs),answer)
    result=dict(cases=report,coords='raw2:end recovered from archived overlapping N319 source pairs; example indices raw zero-based',
                hashes={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [corpus,prior,control,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
