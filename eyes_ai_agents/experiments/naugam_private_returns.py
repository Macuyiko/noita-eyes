"""Track ciphertext cards from their first emission; no initial permutation search."""
import hashlib
import json
from pathlib import Path
import random
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from naugam_full_domains import ROOT,propagate

N,K,D,S=83,37,40,2


def encode(text,cap,planted=None,tracked=None,k=K):
    if tracked is None:
        vp,_=propagate({'p':text},k,D,S)
        if not vp:return dict(status='propagation exclusion')
        dom=vp['p']
    else:
        dom=[[(1<<N)-1]*N for _ in text]
    pool=IDPool(); clauses=[]
    heads=[]
    for i,c in enumerate(text):
        choices={p:pool.id(('h',i,p)) for p in range(k) if dom[i][c]>>p&1}
        lits=list(choices.values());clauses.append(lits)
        if len(lits)>1:
            clauses.extend(CardEnc.atmost(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        heads.append(choices)
    def solve_full(word):
        deck=list(range(N));origins=[]
        for h in word:
            origins.append(deck[h]);u=(h+D)%N;deck[h],deck[u]=deck[u],deck[h]
            deck=deck[-S:]+deck[:-S]
        if tracked is None:
            return len(set(zip(text,origins)))==len(set(text))==len(set(origins))
        for c in tracked:
            chosen={p for p,v in zip(origins,text) if v==c}
            start=text.index(c)
            if len(chosen)!=1 or any(p in chosen for p,v in zip(origins[start:],text[start:]) if v!=c):
                return False
        return True
    seen=set()
    for i,c in enumerate(text):
        if c in seen:continue
        seen.add(c)
        if tracked is not None and c not in tracked:continue
        # Only the actual position must activate. Horn implications propagate
        # it through every later step, and disallow hitting a different symbol.
        states={(h+D+S)%N:v for h,v in heads[i].items()}
        for j in range(i+1,len(text)):
            nxt={}
            def node(pos):
                if pos not in nxt:nxt[pos]=pool.id(('p',c,j+1,pos))
                return nxt[pos]
            for pos,var in states.items():
                if not dom[j][c]>>pos&1:
                    clauses.append([-var]);continue
                mark=heads[j].get(pos)
                if text[j]==c:
                    clauses.append([-var,mark] if mark else [-var])
                else:
                    if mark:clauses.append([-var,-mark])
                    passive=heads[j].get((pos-D)%N)
                    if j+1==len(text):continue
                    dest=node((pos+S)%N)
                    if passive:
                        clauses.append([-var,passive,dest])
                        clauses.append([-var,-passive,node((pos-D+S)%N)])
                    else:clauses.append([-var,dest])
            if text[j]==c:
                states={(h+D+S)%N:v for h,v in heads[j].items()}
            else:states=nxt
    if planted is not None:
        with Solver(name='cadical195',bootstrap_with=clauses) as sat:
            assert solve_full(planted)
            assert sat.solve(assumptions=[heads[i][h] for i,h in enumerate(planted)])
    with Solver(name='cadical195',bootstrap_with=clauses) as sat:
        sat.conf_budget(cap)
        result=sat.solve_limited()
        out=dict(status={True:'replayed',False:'excluded',None:'capped'}[result],
                 vars=pool.top,clauses=len(clauses),stats=sat.accum_stats())
        if result:
            model=set(sat.get_model())
            word=[next(h for h,v in ch.items() if v in model) for ch in heads]
            assert solve_full(word)
            out['word']=word
        return out


def run():
    rng=random.Random(1425)
    # Check the planted inputs and then attempt independent cold recovery.
    deck=rng.sample(range(N),N);ct=[];word=rng.choices(range(K),k=50)
    for h in word:
        ct.append(deck[h]);u=(h+D)%N;deck[h],deck[u]=deck[u],deck[h];deck=deck[-S:]+deck[:-S]
    plant=encode(ct,3000,word)
    assert plant['status']=='replayed'
    path=ROOT/'data/corpus.json';raw=json.loads(path.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    row=raw['E3'];cases=[]
    for a,b in ((0,40),(20,60),(0,70),(0,len(row)),(12,57),(13,57),(12,56)):
        ans=encode(row[a:b],3000)
        cases.append(dict(start=a,end=b,**ans))
        print(a,b,ans['status'],flush=True)
    core=encode(row[12:57],10000,tracked={13,60,67,71,75})
    assert core['status']=='excluded'
    widths={k:encode(row[1:],10000,k=k) for k in (38,39)}
    return dict(plant=plant,cases=cases,five_card_relaxation=core,body_widths=widths,
                coords='E3 raw0, half-open, private entry per window; retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,Path(__file__),Path(__file__).with_name('naugam_full_domains.py'))})


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(run(),indent=2))
