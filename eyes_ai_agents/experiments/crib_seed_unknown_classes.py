"""Seeded two-row projection with existential letter classes and injective read heads."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
import ast
import hashlib
import json
import random

from pysat.solvers import Cadical195

HERE=Path(__file__).resolve().parent
START=1602763853
N=83


def rows_for(seed):
    r=[seed]
    for _ in range(30):r.append(r[-1]*16807%2147483647)
    r+=r[:3]
    for i in range(34,344+164):r.append((r[i-31]+r[i-3])&0xffffffff)
    assert seed!=1 or r[344]>>1==1804289383
    k=344
    rows=[]
    for _ in range(2):
        row=list(range(N))
        for i in range(N-1,0,-1):
            j=(r[k]>>1)%(i+1)
            row[i],row[j]=row[j],row[i]
            k+=1
        rows.append(row)
    return rows


def query(job):
    kind,seed,pt,ct,strong,*extra=job
    width,budget=extra if extra else (14,18000)
    rows=rows_for(seed)
    alphabet=sorted(set(pt))
    cls={c:i+1 for i,c in enumerate(alphabet)}
    top=len(alphabet)
    def vector():
        nonlocal top
        out=list(range(top+1,top+N+1))
        top+=N
        return out
    heads={c:vector() for c in alphabet}
    with Cadical195() as sat:
        for h in heads.values():
            sat.add_clause(h)
            for x,y in combinations(h,2):sat.add_clause([-x,-y])
        for col in zip(*heads.values()):
            for x,y in combinations(col,2):sat.add_clause([-x,-y])
        if strong:
            for a,b,same in sorted({(pt[i],pt[i+1],ct[i]==ct[i+1]) for i in range(len(pt)-1)}):
                if same:continue
                for bit,row in enumerate(rows):
                    gate=cls[a] if bit==0 else -cls[a]
                    for i,j in enumerate(row):sat.add_clause([gate,-heads[a][i],-heads[b][j]])
        intervals=[]
        for j,c in enumerate(ct):
            i=next((k for k in range(j-1,max(-1,j-width-1),-1) if ct[k]==c),None)
            if i is not None:intervals.append((i,j))
        for i,j in intervals:
            v=heads[pt[i]]
            for t in range(i,j):
                w=heads[pt[j]] if t+1==j else vector()
                bit=cls[pt[t]]
                for b,row in enumerate(rows):
                    gate=bit if b==0 else -bit
                    for a,z in enumerate(row):
                        sat.add_clause([gate,-v[a],w[z]])
                        sat.add_clause([gate,v[a],-w[z]])
                v=w
        sat.conf_budget(budget)
        answer=sat.solve_limited()
        res=dict(kind=kind,width=width,budget=budget,strong=strong,seed=seed,intervals=len(intervals),answer=answer,conflicts=sat.accum_stats()['conflicts'])
        if answer:
            positive=set(v for v in sat.get_model() if v>0)
            h={c:next(i for i,v in enumerate(pos) if v in positive) for c,pos in heads.items()}
            groups={c:int(v in positive) for c,v in cls.items()}
            assert len(set(h.values()))==len(h)
            if strong:
                assert all(ct[t]==ct[t+1] or rows[groups[pt[t]]][h[pt[t]]]!=h[pt[t+1]] for t in range(len(pt)-1))
            for i,j in intervals:
                z=h[pt[i]]
                for c in pt[i:j]:z=rows[groups[c]][z]
                assert z==h[pt[j]]
            res.update(heads=h,classes=groups)
        return res


def main():
    source=HERE.parent/'data/corpus.json'
    quote=HERE/'naugam_transcribing_scan.py'
    q=next(ast.literal_eval(n.value) for n in ast.parse(quote.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='QUOTE')
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    ct=data['E3']
    pt=q.replace('\n',' ')[41:41+len(ct)]
    rng=random.Random(1617)
    alphabet=sorted(set(pt))
    h=dict(zip(alphabet,rng.sample(range(N),len(alphabet))))
    g={c:rng.randrange(2) for c in alphabet}
    deck=rng.sample(range(N),N)
    root=deck.copy()
    rows_for(1)
    true=START+7
    rows=rows_for(true)
    synth=[]
    for c in pt:
        synth.append(deck[h[c]])
        nxt=deck.copy()
        for i,j in enumerate(rows[g[c]]):nxt[j]=deck[i]
        deck=nxt
    jobs=[(kind,s,pt,row,strong) for strong in (False,True) for kind,row in [('plant',synth),('target',ct),('rotate',ct[len(ct)//2:]+ct[:len(ct)//2])] for s in range(START,START+16)]
    with ProcessPoolExecutor(max_workers=12) as pool:
        out=list(pool.map(query,jobs))
        excluded={(r["kind"],r["seed"]) for r in out if r["answer"] is False}
        follow=[(*job,22,120000) for job in jobs if job[-1] and job[:2] not in excluded]
        extra_results=list(pool.map(query,follow))
    print("extended",[(r["kind"],r["seed"],r["answer"]) for r in extra_results])
    assert next(r for r in out if r['kind']=='plant' and r['seed']==true)['answer'] is not False
    for kind in ('plant','target','rotate'):
        print(kind,[[sum(r['kind']==kind and r['strong']==flag and r['answer'] is x for r in out) for x in (True,False,None)] for flag in (False,True)])
    files=[source,quote,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,extended=extra_results,seed=true,plant_key_hash=hashlib.sha256(json.dumps([h,g,root,rows]).encode()).hexdigest(),coordinates='E3 raw0:137; source offset41 literal',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()



