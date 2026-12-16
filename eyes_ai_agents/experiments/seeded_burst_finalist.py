import hashlib
from itertools import permutations,product
import json
from pathlib import Path
import numpy as np
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195
from seeded_three_class_stride import setup

HERE=Path(__file__).resolve().parent


def fit(rows,words,moves):
    histories=[]
    for word in words:
        seq=[np.arange(83)]
        for k in word:seq.append(moves[k,seq[-1]])
        histories.append(seq)
    pool=IDPool();labels=sorted(set(rows[0][25:50]+rows[1][25:50]))
    buckets=[[] for _ in range(83)];root={};head=lambda h,k:pool.id(('head',int(h),int(k)))
    with Cadical195() as sat:
        for h in range(83):sat.add_clause([head(h,k) for k in range(3)])
        for h in range(83):
            for k in range(3):
                for j in range(k):sat.add_clause([-head(h,k),-head(h,j)])
        for c in labels:
            domain=[]
            for s in range(83):
                if any(c in rows[0][lo:hi] and histories[0][t][s]!=histories[1][t][s] for lo,hi,t in [(29,33,4),(37,50,12)]):continue
                lit=pool.id(('root',c,s));root[c,s]=lit;domain.append(lit);buckets[s].append(lit)
                for p,row in enumerate(rows):
                    for t,k in enumerate(words[p]):
                        if row[25+t]==c:sat.add_clause([-lit,head(histories[p][t][s],k)])
            sat.add_clause(domain)
            sat.append_formula(CardEnc.atmost(domain,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        for bucket in buckets:sat.append_formula(CardEnc.atmost(bucket,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        if not sat.solve():return None
        model=set(sat.get_model())
        return {c:s for (c,s),lit in root.items() if lit in model}


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full'];rows=[data['E1'],data['W1']]
    prior=HERE/'seeded_double_burst.json';rec=json.loads(prior.read_bytes())['records'][-1]
    word=list(product(range(3),repeat=4));a,b,m,c,d=rec['examples'][2]
    choices=[word[a]+word[m]+word[c],word[b]+word[m]+word[d]]
    moves=setup(rec['seed'])[1:4];results=[fit(rows,choices,moves),fit(rows,choices[::-1],moves)]
    witnesses=[]
    for assignment,schedules in zip(results,[choices,choices[::-1]]):
        assert assignment is not None
        deck0=np.empty(83,dtype=int)
        for label,slot in assignment.items():deck0[slot]=label
        unused=iter(sorted(set(range(83))-set(assignment)))
        for slot in sorted(set(range(83))-set(assignment.values())):deck0[slot]=next(unused)
        assigned={};word_heads=[];decks=[]
        for row,schedule in zip(rows,schedules):
            deck=deck0.copy();heads=[]
            for t,k in enumerate(schedule):
                h=deck.tolist().index(row[25+t]);heads.append(h);assert assigned.setdefault(h,k)==k
                deck=deck[np.argsort(moves[k])]
            word_heads.append(heads);decks.append(deck)
        agreed=int(np.sum(decks[0]==decks[1]));assert agreed==10
        digits=min(range(3),key=lambda k:list(assigned.values()).count(k))
        caps=[10 if k==digits else 25 for k in range(3)]
        assert all(list(assigned.values()).count(k)<=caps[k] for k in range(3))
        for t in range(37,50):
            h=decks[0].tolist().index(rows[0][t])
            assert decks[1][h]==rows[1][t]
            if h not in assigned:assigned[h]=next(k for k in range(3) if list(assigned.values()).count(k)<caps[k])
            for i in range(2):
                word_heads[i].append(h)
                decks[i]=decks[i][np.argsort(moves[assigned[h]])]
        assert word_heads[0][4:8]==word_heads[1][4:8]
        assert decks[0].tolist().index(rows[0][50])!=decks[1].tolist().index(rows[1][50])
        for k,cap in enumerate(caps):
            while list(assigned.values()).count(k)<cap:assigned[next(h for h in range(83) if h not in assigned)]=k
        witnesses.append(dict(root=deck0.tolist(),tags=[assigned.get(h,-1) for h in range(83)],heads=word_heads,agreement_at_37=agreed))
    rng=np.random.default_rng(1666);tags=rng.integers(3,size=83);deck0=rng.permutation(83)
    plant=[[],[]];actions=[[],[]]
    for p in range(2):
        deck=deck0.copy()
        for t in range(25):
            h=(3*t+p) % 83 if t<4 else (t*5) % 83
            # A common class schedule keeps decks synchronized although the first inputs differ.
            if p==1 and t<4:h=next(j for j in range(83) if tags[j]==tags[(3*t)%83] and j!=(3*t)%83)
            plant[p].append(int(deck[h]));actions[p].append(int(tags[h]));deck=deck[np.argsort(moves[tags[h]])]
    assert fit([[0]*25+row for row in plant],[w[:12] for w in actions],moves) is not None
    files=[source,prior,Path(__file__),HERE/'seeded_three_class_stride.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(seed=rec['seed'],words=choices,root_results=results,witnesses=witnesses,coords='raw25 common arbitrary entry, no head alphabet cap, raw29:33 and raw37:50 equal plaintext',plant_key_hash=hashlib.sha256(bytes(deck0.tolist()+tags.tolist()+moves.flatten().tolist())).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print(choices,results)


if __name__=='__main__':main()
