import hashlib
import itertools
import json
from pathlib import Path
import time
from ortools.sat.python import cp_model
import model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PRIOR=ROOT/'experiments/joint_token_order/results';OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def decode(deck,k,row):
    d=list(deck);q=[]
    for c in row:p=d.index(c);q.append(p);d.pop(p);d.insert(k,c)
    return q
def identities(deck,k,row):
    pos={b:i for i,b in enumerate(deck)};H=deck[k];left=set(deck[:k]);tokens=model.T.selected_tokens(row,H,len(deck));values=[]
    for token,event in zip(tokens,model.T.masks(tokens)):
        assert token is not None
        D={b for b in pos if event['mask']>>b&1};l=int(token in left);count=len(D&left)
        if event['first']:
            less=sum(pos[u]<pos[token] for u in D)
            old=pos[token]-less if l else pos[token]+len(D)-less
            new=pos[token]+len(D)*(1-l)-less
        else:old=k-1-count if l else k+1+len(D)-count;new=k+1+len(D)-count-(len(D)+2)*l
        assert old==new;values.append(new)
    assert values==decode(deck,k,row)
def solve(m):
    s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.max_time_in_seconds=7;status=s.Solve(m);return s,status
def main():
    start=time.monotonic();OUT.mkdir();traces=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if row[0]==deck[k] or any(a==b for a,b in zip(row,row[1:])):continue
                identities(deck,k,row);traces+=1
    assert traces==7776;old=read(PRIOR/'preflight.json');tiny=[]
    for case in old['tiny']:
        assert time.monotonic()-start<120
        m,p,k,S,q,counts=model.build(case['rows'],4,case['cap'],case['H']);assert m.Validate()=='';s,status=solve(m)
        assert s.StatusName(status)==case['status'];tiny.append(dict(status=s.StatusName(status),proto_sha256=model.proto_hash(m)))
    fixed=[]
    for i in range(4):
        source=read(PRIOR/f'plant{i}_original/source.json');data=read(PRIOR/f'plant{i}_original/input.json');key=source['key'];m,p,k,S,q,counts=model.build(data['rows'],83,26,data['H'])
        d=key['deck'];depth=key['depth'];active=key['active']
        if depth>41:d=d[::-1];depth=82-depth;active=[82-v for v in active]
        for c,v in enumerate(p):m.Add(v==d.index(c))
        for j,v in enumerate(S):m.Add(v==int(j in active))
        s,status=solve(m);assert status==cp_model.OPTIMAL
        assert [[s.Value(v) for v in row] for row in q]==[decode(d,depth,row) for row in data['rows']]
        fixed.append(dict(case=i,status=s.StatusName(status),source_sha256=sha(PRIOR/f'plant{i}_original/source.json'),proto_sha256=model.proto_hash(m)))
    worker=ROOT/'experiments/joint_token_order/worker.py';assert sha(worker)=='f8c2987acee2146c1d384cc1c98a3cda9eeb5e8415d2caf487b77f081bfa8fef'
    with (HERE/'worker.py').open('xb') as f:f.write(worker.read_bytes())
    report=dict(status='PASS',identity_traces=traces,identity_cells=traces*4,tiny=tiny,fixed_truth=fixed,elapsed=time.monotonic()-start,
        prior_preflight_sha256=sha(PRIOR/'preflight.json'),hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','model.py','preflight.py','worker.py']})
    with (OUT/'preflight.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print('N94PASS7776algebratraces+64nativeoracles+4fixedtruthSAT',report['elapsed'],flush=True)
if __name__=='__main__':main()
