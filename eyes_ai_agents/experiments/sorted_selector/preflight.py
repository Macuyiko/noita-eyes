import itertools
import json
from pathlib import Path
from ortools.sat.python import cp_model
import generate
import model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def physical(deck,k,rows):
    answer=[]
    for row in rows:
        d=list(deck);q=[]
        for c in row:p=d.index(c);q.append(p);d.pop(p);d.insert(k,c)
        answer.append(q)
    return answer
def oracle(rows,H,cap):
    for deck in itertools.permutations(range(4)):
        k=deck.index(H);q=physical(deck,k,rows);used={v for row in q for v in row};required={0,3}-{k}
        if k not in used and len(used|required)<=cap:return True
    return False
def solve(m):
    assert m.Validate()=='';s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.max_time_in_seconds=7;status=s.Solve(m);return s,status
def main():
    generate.create();padding=[]
    for n in range(2,7):
        for k in range(n):
            allowed=sorted(set(range(n))-{k})
            for bits in range(1,1<<(n-1)):
                used={b for j,b in enumerate(allowed) if bits>>j&1}
                for cap in range(1,n):
                    pads=[list(p) for p in itertools.combinations(allowed,cap) if used<=set(p)]
                    full=[p for p in pads if min(p+[k])==0 and max(p+[k])==n-1]
                    assert bool(pads)==(len(used)<=cap) and bool(full)==(len(used|({0,n-1}-{k}))<=cap)
                    padding.append(dict(n=n,k=k,used=sorted(used),cap=cap,pad_count=len(pads),full_pad_count=len(full)))
    oldpath=ROOT/'experiments/joint_token_order/results/preflight.json';old=read(oldpath);tiny=[]
    for case in old['tiny']:
        expected=oracle(case['rows'],case['H'],case['cap']);m,p,k,S,q,counts=model.build(case['rows'],4,case['cap'],case['H']);s,status=solve(m)
        assert s.StatusName(status)==('OPTIMAL' if expected else 'INFEASIBLE') and expected==case['expected']
        tiny.append(dict(status=s.StatusName(status),expected=expected,proto_sha256=model.proto_hash(m)))
    fixed=[]
    for i in range(4):
        folder=OUT/f'plant{i}_original';source=read(folder/'source.json');data=read(folder/'input.json');key=source['key'];m,p,k,S,q,counts=model.build(data['rows'],83,26,data['H'])
        deck=key['deck'];depth=key['depth'];active=key['active']
        if depth>41:deck=deck[::-1];depth=82-depth;active=[82-v for v in active]
        active=sorted(active)
        for c,v in enumerate(p):m.Add(v==deck.index(c))
        for j,v in enumerate(S):m.Add(v==active[j])
        s,status=solve(m);assert status==cp_model.OPTIMAL and [[s.Value(v) for v in row] for row in q]==physical(deck,depth,data['rows'])
        fixed.append(dict(case=i,status=s.StatusName(status),source_sha256=generate.sha(folder/'source.json'),proto_sha256=model.proto_hash(m),counts=counts))
    result=dict(status='PASS',padding=padding,tiny=tiny,fixed_truth=fixed,prior_tiny_sha256=generate.sha(oldpath),eligibility_sha256=generate.sha(OUT/'eligibility.json'),
        hashes={f:generate.sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','model.py','worker.py','generate.py','preflight.py']})
    generate.save(OUT/'preflight.json',result);print('N95PASS',len(padding),'paddingoracles64tiny4freshfixedtruth',flush=True)
if __name__=='__main__':main()
