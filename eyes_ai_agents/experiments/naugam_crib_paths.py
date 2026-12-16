"""SAT test: enforce the whole path of each returning card with shared head differences."""
import hashlib
import json
from itertools import combinations
from pathlib import Path
import random

from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from hermetic_naugam_returns import N, ROOT, gaps, screen, values


def solve(text,ct,rate,limit):
    domains=screen(text,ct,rate)
    assert domains
    letters=sorted(set(text))
    anchor=min(letters,key=lambda a:sum(domains[a,b].bit_count() for b in letters))
    pool=IDPool()
    clauses=[]
    def one(options):
        clauses.append(options)
        if len(options)>1:
            clauses.extend(CardEnc.atmost(options,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    heads={a:{v:pool.id(('h',a,v)) for v in values(domains[anchor,a])} for a in letters}
    for h in heads.values():
        one(list(h.values()))
    # Encode only differences actually consulted by marked-card paths.
    differences={}
    def diff(a,b,k):
        if a>b:
            return diff(b,a,(-k)%N)
        key=a,b,k
        if key not in differences:
            atom=pool.id(('d',key))
            differences[key]=atom
            if a==b or not (domains[a,b]>>k & 1):
                clauses.append([atom if a==b and k==0 else -atom])
            else:
                for v,h in heads[a].items():
                    w=heads[b].get((v+k)%N)
                    clauses.append([-h,-atom]+([w] if w else []))
                    if w:
                        clauses.append([-h,-w,atom])
        return differences[key]
    for a,b in combinations(letters,2):
        for v,h in heads[a].items():
            for w,g in heads[b].items():
                if not domains[a,b]>>((w-v)%N)&1:
                    clauses.append([-h,-g])
    for n,word in enumerate(gaps(text,ct)):
        states={(1+rate)%N:pool.id(('start',n))}
        clauses.append(list(states.values()))
        for step,b in enumerate(word[1:-1],1):
            following={}
            def node(v):
                if v not in following:
                    following[v]=pool.id(('p',n,step,v))
                return following[v]
            for v,active in states.items():
                clauses.append([-active,-diff(word[0],b,v)])
                passive=diff(word[0],b,(v-1)%N)
                clauses.append([-active,-passive,node((v-1+rate)%N)])
                clauses.append([-active,passive,node((v+rate)%N)])
            states=following
        for v,active in states.items():
            clauses.append([-active,diff(word[0],word[-1],v)])
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        # Positive paths suffice for exclusion. A SAT model must separately
        # pass physical replay, including unequal ciphertext pairs.
        for trial in range(30):
            solver.conf_budget(limit)
            result=solver.solve_limited()
            if result is not True:
                return dict(status='excluded' if result is False else 'capped',trial=trial)
            model=set(solver.get_model())
            h={a:next(v for v,g in row.items() if g in model) for a,row in heads.items()}
            deck=list(range(N)); trace=[]
            for a in text:
                u=h[a];v=(u+1)%N
                trace.append(deck[u])
                deck[u],deck[v]=deck[v],deck[u]
                deck=deck[-rate:]+deck[:-rate] if rate else deck
            if len(set(zip(ct,trace)))==len(set(ct))==len(set(trace)):
                return dict(status='fit',heads=h,start_cards=dict(zip(trace,ct)),trial=trial)
            # Two distinct labels collide. Only the intervening inputs matter
            # to this return; forbid that assignment on the intervening letters.
            i,j=next((i,j) for j in range(len(ct)) for i in range(j)
                     if trace[i]==trace[j] and ct[i]!=ct[j])
            selected=set(text[i:j+1])
            solver.add_clause([-heads[c][h[c]] for c in selected])
    return dict(status='model cap')


if __name__=='__main__':
    prior=Path(__file__).with_name('hermetic_naugam_returns.json')
    corpus=ROOT/'data/corpus.json'
    raw=json.loads(corpus.read_bytes())['full']
    rng=random.Random(1414)
    for rate in (0,28,43):
        text=rng.choices('abcdef',k=36)
        deck=rng.sample(range(N),N); chart=dict(zip('abcdef',rng.sample(range(N),6))); ct=[]
        for c in text:
            u=chart[c];v=(u+1)%N
            ct.append(deck[u]);deck[u],deck[v]=deck[v],deck[u]
            deck=deck[-rate:]+deck[:-rate] if rate else deck
        assert solve(text,ct,rate,5000)['status']=='fit'
    out=[]
    for row in json.loads(prior.read_bytes())['cases']:
        for name in ('target','rotated'):
            ct=raw['E1'][32:99] if len(row['text'])==67 else raw['E4'][1:]
            if name=='rotated':
                ct=ct[1:]+ct[:1]
            for rate,branch in row[name]['branches'].items():
                if branch['status']=='capped':
                    result=solve(row['text'],ct,int(rate),50000)
                    print(name,rate,result['status'],flush=True)
                    out.append(dict(text=row['text'],case=name,rate=rate,result=result))
    files=[prior,corpus,Path(__file__),Path(__file__).with_name('hermetic_naugam_returns.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=out,hashes={
        f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2))
