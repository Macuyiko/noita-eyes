"""Frozen tiny exhaustive physical oracles and evaluation-budget boundaries."""
import hashlib
import itertools
import json
import random
from pathlib import Path
import engine

HERE=Path(__file__).resolve().parent

def replay(deck,k,rows):
    out=[]
    for row in rows:
        d=list(deck);slots=[]
        for c in row:
            p=d.index(c);slots.append(p);d.pop(p);d.insert(k,c)
        out.append(slots)
    return out

def valid(key,p):
    d=key['deck'];k=key['depth'];S=key['active']
    assert sorted(d)==list(range(p['n'])) and d[k]==p['H'] and set(d[:k])==set(p['left'])
    q=replay(d,k,p['rows']);used=set(x for row in q for x in row)
    assert sorted(used)==sorted(S) and len(used)<=p['cap']
    assert p['allow_center'] or k not in used
    assert all(q[a][s:s+l]==q[b][t:t+l] for a,s,b,t,l in p['alignments'])
    assert key['prefix_slots']==q

def oracle(p):
    right=set(range(p['n']))-{p['H']}-set(p['left']);k=len(p['left'])
    for a in itertools.permutations(p['left']):
        for b in itertools.permutations(sorted(right)):
            d=list(a)+[p['H']]+list(b);q=replay(d,k,p['rows']);used={x for row in q for x in row}
            if len(used)>p['cap'] or (not p['allow_center'] and k in used):continue
            if all(q[i][s:s+l]==q[j][t:t+l] for i,s,j,t,l in p['alignments']):return True
    return False

def main():
    rng=random.Random(8601);cases=[]
    for i in range(64):
        n=4;deck=list(range(n));rng.shuffle(deck);k=rng.randrange(n);allow=bool(i%2);cap=3 if allow else 2
        links=[[0,1,1,2,2],[1,4,2,1,2]] if i%4>=2 else []
        if i<32:
            active=([k]+rng.sample([x for x in range(n) if x!=k],2)) if allow else rng.sample([x for x in range(n) if x!=k],2)
            ops=[[rng.choice(active) for _ in range(8)] for _ in range(3)]
            for a,s,b,t,l in links:ops[b][t:t+l]=ops[a][s:s+l]
            rows=[]
            for op in ops:
                d=list(deck);row=[]
                for pos in op:c=d.pop(pos);row.append(c);d.insert(k,c)
                rows.append(row)
        else:rows=[[rng.randrange(n) for _ in range(8)] for _ in range(3)]
        p=dict(rows=rows,n=n,H=deck[k],left=sorted(deck[:k]),cap=cap,alignments=links,allow_center=allow)
        expected=oracle(p);r=engine.solve(**p,budget=100000,wall=7)
        assert r['status']==('SAT' if expected else 'UNSAT'),(i,r)
        if expected:valid(r['key'],p)
        cases.append(dict(input=p,expected=expected,result=r))
    p=dict(rows=[[1,2]],n=3,H=0,left=[],cap=2,alignments=[],allow_center=False)
    boundaries=[]
    for budget in [0,1,2,3,7]:
        r=engine.solve(**p,budget=budget,wall=7)
        assert r['status']==('UNKNOWN' if budget<3 else 'SAT') and r['tests']==min(budget,3)
        boundaries.append(dict(budget=budget,result=r))
    r=engine.solve([[0]],3,0,[],2,budget=100,wall=7)
    assert r['status']=='UNSAT' and r['reason']=='FORBIDDEN_CENTER_SELECTION'
    out=HERE/'results';out.mkdir(exist_ok=True)
    record=dict(status='PASS',seed=8601,tiny_cases=cases,boundaries=boundaries,forced_center=r,
                hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['PROTOCOL.md','engine.py','preflight.py']})
    with (out/'preflight.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
    print('PASS64physical exhaustive cases,5budget boundaries,forced-center contradiction',flush=True)

if __name__=='__main__':main()
