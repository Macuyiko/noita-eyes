import itertools
import json
from pathlib import Path
import random
from ortools.sat.python import cp_model
import generate
import model

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def decode(deck,k,rows):
    result=[]
    for row in rows:
        d=list(deck);q=[]
        for c in row:p=d.index(c);q.append(p);d.pop(p);d.insert(k,c)
        result.append(q)
    return result
def oracle(rows,H,cap):
    for d in itertools.permutations(range(4)):
        k=d.index(H);q=decode(d,k,rows);S={v for row in q for v in row}
        if k in S or len(S)>cap:continue
        if min(S|{k})==0 and max(S|{k})==3:return True
    return False
def solver(m,wall):
    s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.max_time_in_seconds=wall
    status=s.Solve(m);return s,status
def main():
    names=generate.create();rng=random.Random(9301);tiny=[]
    for i in range(64):
        H=rng.randrange(4);cap=2 if i<32 else 1+i%2
        if i<32:
            d=list(range(4));rng.shuffle(d);k=d.index(H);forced={0,3}-{k};pool=sorted(set(range(4))-{k}-forced);S=sorted(forced|set(rng.sample(pool,2-len(forced))));rows=[]
            for _ in range(2):
                deck=list(d);row=[]
                for __ in range(8):p=rng.choice(S);c=deck.pop(p);deck.insert(k,c);row.append(c)
                rows.append(row)
        else:
            rows=[]
            for _ in range(2):
                row=[]
                for j in range(8):row.append(rng.choice([c for c in range(4) if c!=(row[-1] if j else H)]))
                rows.append(row)
        expected=oracle(rows,H,cap);m,p,k,S,q,counts=model.build(rows,4,cap,H);assert m.Validate()=='';s,status=solver(m,7);sat=status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
        assert s.StatusName(status)==('OPTIMAL' if expected else 'INFEASIBLE')
        if sat:
            deck=[None]*4
            for c,v in enumerate(p):deck[s.Value(v)]=c
            assert decode(deck,s.Value(k),rows)==[[s.Value(v) for v in row] for row in q]
        tiny.append(dict(rows=rows,H=H,cap=cap,expected=expected,status=s.StatusName(status),proto_sha256=model.proto_hash(m)))
    fixed=[]
    for name in names[::2]:
        folder=OUT/name;source=read(folder/'source.json');data=read(folder/'input.json');key=source['key'];m,p,k,S,q,counts=model.build(data['rows'],83,26,data['H'])
        d=key['deck'];depth=key['depth'];active=key['active']
        if depth>41:d=d[::-1];depth=82-depth;active=[82-v for v in active]
        for c,v in enumerate(p):m.Add(v==d.index(c))
        for j,v in enumerate(S):m.Add(v==int(j in active))
        s,status=solver(m,7);assert status==cp_model.OPTIMAL
        actual=decode(d,depth,data['rows']);assert actual==[[s.Value(v) for v in row] for row in q]
        fixed.append(dict(case=name,status=s.StatusName(status),counts=counts,source_sha256=generate.sha(folder/'source.json'),input_sha256=generate.sha(folder/'input.json'),proto_sha256=model.proto_hash(m)))
    report=dict(status='PASS',tiny=tiny,fixed_truth=fixed,hashes={f:generate.sha(HERE/f) for f in ['PROTOCOL.md','model.py','generate.py','preflight.py']})
    generate.save(OUT/'preflight.json',report);print('PASS64fixed-Htinyoracles+4fullyfixedtruthchecks;NOTrecovery',flush=True)
if __name__=='__main__':main()
