import hashlib
import itertools
import json
from pathlib import Path
import random
import model
from prepare import read,save,sha,digest
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def direct(row,n,H,order,bits):
    # Inverse ownership avoids producer owner(card)->token construction.
    owners={t:t for t in order};top=H;history={};seen=set();ranks=[]
    for c in row:
        t=next(t for t,v in owners.items() if v==c);between={v for v,j in history.items() if j>history.get(t,-1)}
        if t in seen:
            same=sum(bits[order.index(v)]==bits[order.index(t)] for v in between);ranks.append((-1 if bits[order.index(t)] else 1)*(1+same))
        owners[t]=top;top=c;seen.add(t);history[t]=len(seen)+sum(history.values())+1
        # The increasing counter's value is irrelevant, only ordering matters.
    return ranks
def oracle(rows,n,H,order,cap):
    best=n;solutions=[]
    for tail in itertools.product([0,1],repeat=n-2):
        bits=[0]+list(tail);ranks=[v for row in rows for v in direct(row,n,H,order,bits)];cost=len(set(ranks));best=min(best,cost)
        if cost<=cap:solutions.append(bits)
    return best,solutions
def main():
    prep=read(OUT/'preparation.json');assert prep['status']=='PREPARED';rng=random.Random(10420261103);cases=[]
    for i in range(64):
        n=5;deck=list(range(n));rng.shuffle(deck);k=rng.randrange(n);H=deck[k];order=[v for v in range(n) if v!=H];cap=1+i%2;rows=[]
        S=rng.sample([p for p in range(n) if p!=k],cap)
        for _ in range(3):
            row=[];d=list(deck);top=H
            for j in range(12):
                if i<32:c=d.pop(rng.choice(S));d.insert(k,c)
                else:c=rng.choice([v for v in range(n) if v!=top])
                row.append(c);top=c
            rows.append(row)
        data=dict(n=n,H=H,label_order=order,cap=cap,rows=rows,wall=7,seed=i);best,solutions=oracle(rows,n,H,order,cap);r=model.solve(data);assert (r['witness'] is not None)==bool(solutions) and r['status'] in ['OPTIMAL','FEASIBLE','INFEASIBLE']
        events=model.events(rows,n,H,order)
        if r['witness']:
            bits=r['witness']['bank'];assert bits in solutions and r['witness']['ranks']==[v for row in rows for v in direct(row,n,H,order,bits)]
        for tail in itertools.product([0,1],repeat=n-2):
            bits=[0]+list(tail);assert [model.decode(bits,e) for e in events]==[v for row in rows for v in direct(row,n,H,order,bits)]
        cases.append(dict(input=data,oracle_best=best,oracle_solutions=solutions,result=r))
    fixed=[]
    for name in [v for v in prep['jobs'] if v.endswith('original')]:
        folder=OUT/name;s=read(folder/'source.json');data=read(folder/'input.json');left=set(s['deck'][:s['k']]);bits=[int(v in left) for v in data['label_order']]
        if bits[0]:bits=[1-v for v in bits]
        data=dict(data,wall=10);r=model.solve(data,bits);assert r['witness'] and r['status'] in ['OPTIMAL','FEASIBLE'];fixed.append(dict(case=name,input_sha256=sha(folder/'input.json'),source_sha256=sha(folder/'source.json'),fixed_bank=bits,result=r))
    save(OUT/'preflight.json',dict(status='PASS',cases=cases,fixed=fixed,preparation_sha256=sha(OUT/'preparation.json'),hashes={f:sha(HERE/f) for f in ['model.py','preflight.py']}));print('N104 preflight PASS64 exhaustive-bank fixtures and4 fixed true-bank SAT checks.')
if __name__=='__main__':main()
