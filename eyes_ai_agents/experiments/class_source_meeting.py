"""Learn class inequalities from paths meeting at the same intermediate slot."""
import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path
import z3
from class_source_returns import ROOT,constraints


def meetings(raw,plain,depth):
    nodes={}
    def node(h,sign,word):
        key=(h,sign if word else 0,tuple(word))
        return nodes.setdefault(key,len(nodes))
    pos=set()
    neg=set()
    for p,row in raw.items():
        s=plain[p]
        for i in range(len(row)):
            for j in range(i+1,min(i+2*depth+1,len(row))):
                target=pos if row[i]==row[j] else neg
                for m in range(max(i,j-depth),min(j,i+depth)+1):
                    target.add((node(s[i],1,s[i:m]),node(s[j],-1,s[m:j][::-1])))
    return list(nodes),sorted(pos),sorted(neg)


def conflicts(data,cls):
    nodes,pos,neg=data
    groups={}
    parent=list(range(len(nodes)))
    forest=[[] for _ in nodes]
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    def join(x,y,why):
        a,b=root(x),root(y)
        if a!=b:
            parent[a]=b
            forest[x].append((y,why))
            forest[y].append((x,why))
    for x,y in pos:
        join(x,y,())
    for i,(h,d,w) in enumerate(nodes):
        key=(h,d,tuple(cls[c] for c in w))
        j=groups.setdefault(key,i)
        if j!=i:
            why=tuple(tuple(sorted((a,b))) for a,b in zip(w,nodes[j][2]) if a!=b)
            join(i,j,why)
    found=set()
    for x,y in neg:
        if root(x)!=root(y):
            continue
        queue=deque([x])
        pred={x:None}
        while y not in pred:
            t=queue.popleft()
            for nxt,why in forest[t]:
                if nxt not in pred:
                    pred[nxt]=(t,why)
                    queue.append(nxt)
        reason=set()
        while y!=x:
            y,why=pred[y]
            reason.update(why)
        found.add(frozenset(reason))
        if len(found)>=32:
            break
    return found


def solve(raw,plain,k,depth,budget):
    data=meetings(raw,plain,depth)
    letters=sorted(set(itertools.chain.from_iterable(plain.values())))
    var={c:z3.Int(f'x{i}') for i,c in enumerate(letters)}
    s=z3.Solver()
    s.set(timeout=4000)
    for i,c in enumerate(letters):
        s.add(var[c]>=0,var[c]<min(i+1,k))
    learned=set()
    def block(clause):
        s.add(z3.Or(*(var[a]!=var[b] for a,b in sorted(clause))))
    for clause in constraints(raw,plain,max_lag=5):
        block(clause)
    for i in range(budget+1):
        verdict=s.check()
        if verdict==z3.unsat:
            return dict(status='unsat',rounds=i,clauses=len(learned))
        if verdict==z3.unknown or i==budget:
            return dict(status='unknown',rounds=i,clauses=len(learned))
        m=s.model()
        cls={c:m.eval(v).as_long() for c,v in var.items()}
        bad=conflicts(data,cls)
        if not bad:
            return dict(status='passes',classes=cls,rounds=i,clauses=len(learned))
        for clause in bad:
            assert clause not in learned
            block(clause)
            learned.add(clause)


def case_data(raw,stored):
    plain={p:[None]*len(row) for p,row in raw.items()}
    for e in stored['result']['events']:
        for j,c in enumerate(e['pair'],e['source_input_start']-1):
            plain[e['panel']][j]=c
    assert all(None not in r for r in plain.values())
    return plain


def calibration():
    rng=random.Random(1376)
    for _ in range(12):
        cls={i:i%2 for i in range(5)}
        perms=[rng.sample(range(9),9) for _ in range(2)]
        raw={}
        pt={}
        for p in range(3):
            deck=rng.sample(range(9),9)
            pt[p]=rng.choices(range(5),k=18)
            raw[p]=[]
            for h in pt[p]:
                raw[p].append(deck[h])
                deck=[deck[i] for i in perms[cls[h]]]
        data=meetings(raw,pt,2)
        assert not conflicts(data,cls)
        for g in itertools.product(range(2),repeat=5):
            bad=conflicts(data,dict(enumerate(g)))
            assert all(any(cls[a]!=cls[b] for a,b in clause) for clause in bad)
        assert solve(raw,pt,2,2,100)['status']=='passes'


if __name__=='__main__':
    calibration()
    path=ROOT/'data/corpus.json'
    prior=ROOT/'experiments/inverse_successor_head/result.json'
    ctrl=ROOT/'experiments/omission_actual/inputs.json'
    base=json.loads(path.read_text())['full']
    control=dict(zip(base,next(c['full'] for c in json.loads(ctrl.read_text())['cases'] if c['name']=='control')))
    results=[]
    for case in json.loads(prior.read_text(encoding='utf-8'))['cases']:
        if case['profile']!='printable':
            continue
        raw={p:r[2:] for p,r in (base if case['name']=='actual' else control).items()}
        plain=case_data(raw,case)
        for k in [3,4]:
            r=solve(raw,plain,k,3,100)
            print(case['name'],k,r,flush=True)
            results.append(dict(case=case['name'],k=k,**r))
    output=dict(results=results,coords='raw2:end; all exposed; frozen printable source, independent panel starts',
                hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,prior,ctrl,Path(__file__),Path(__file__).with_name('class_source_returns.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
