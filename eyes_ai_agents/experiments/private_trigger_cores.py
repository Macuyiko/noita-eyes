"""Sparse single trigger head with two fixed cyclic cuts and private starting decks."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from scipy.optimize import linear_sum_assignment
from private_commuting_passages import FULL,trim,relations
from private_period_clock import analyze,P

HERE=Path(__file__).resolve().parent

def partition(rows,wins):
    parent={(p,t):(p,t) for p,row in rows.items() for t in range(len(row))}
    def root(x):
        if parent[x]!=x:parent[x]=root(parent[x])
        return parent[x]
    for p,t,q,s,n in wins:
        for i in range(n):parent[root((p,t+i))]=root((q,s+i))
    groups=defaultdict(list)
    for x in parent:groups[root(x)].append(x)
    return list(groups.values())

def offsets(parts,delta):
    return [{u:int(v@delta)%P for u,v in part.items()} for part in parts]

def fit(rows,parts,steps,adv,triggers,budget=3000):
    # steps[p][t] = clock displacement with origin at raw1. The private
    # origin of a card must be steps[p][t] exactly when it reads head 0.
    eligible={}
    for p,row in rows.items():
        bycard=defaultdict(list)
        for t,c in enumerate(row):bycard[c].append(t)
        for c,ts in bycard.items():
            pins={steps[p][t] for t in ts if (p,t) in triggers}
            forbidden={steps[p][t] for t in ts if (p,t) not in triggers}
            if len(pins)>1 or pins&forbidden:return None,False
            eligible[p,c]=pins if pins else set(range(P))-forbidden
    used={p:set() for p in rows};chosen={}
    comps=[];tied=set()
    for part in parts:
        opts=set(range(P))
        for u,v in part.items():
            tied.add(u)
            opts&={(x-v)%P for x in eligible[u]}
        if not opts:return None,False
        comps.append((part,sorted(opts)))
    comps.sort(key=lambda cp:(len(cp[1]),-len(cp[0])))
    singles={p:[c for c in sorted(set(row)) if (p,c) not in tied] for p,row in rows.items()}
    def place(i):
        nonlocal budget
        budget-=1
        if budget<0:return None
        if i==len(comps):
            complete=chosen.copy()
            for p,cs in singles.items():
                if not cs:continue
                places=sorted(set(range(P))-used[p])
                if len(places)<len(cs):return None
                ok=np.array([[x in eligible[p,c] for x in places] for c in cs])
                rr,cc=linear_sum_assignment(~ok)
                if not np.all(ok[rr,cc]):return None
                complete.update({(p,cs[r]):places[c] for r,c in zip(rr,cc)})
            return complete
        part,opts=comps[i]
        for o in opts:
            slot=[(u,(v+o)%P) for u,v in part.items()]
            if any(x in used[u[0]] for u,x in slot):continue
            for u,x in slot:chosen[u]=x;used[u[0]].add(x)
            answer=place(i+1)
            if answer is not None:return answer
            for u,x in slot:del chosen[u];used[u[0]].remove(x)
            if budget<0:break
        return None
    answer=place(0)
    if answer is None:return None,budget<0
    roots={};decoded={}
    for p,row in rows.items():
        root=[None]*P
        for c in set(row):root[(answer[p,c]-steps[p][0])%P]=c
        spare=iter(sorted(set(range(P))-set(row)))
        root=[next(spare) if c is None else c for c in root]
        deck=root.copy();word=[]
        for t,c in enumerate(row):
            h=deck.index(c);word.append(h)
            assert (h==0)==((p,t) in triggers)
            move=(adv+int(h==0))%P
            deck=deck[move:]+deck[:move]
        roots[p]=root;decoded[p]=word
    return dict(ordinary=adv,special=(adv+1)%P,roots=roots,decoded=decoded),False

def main():
    source=HERE.parent/'data/corpus.json'
    allrows=json.loads(source.read_bytes())['full']
    assert sum(map(len,allrows.values()))==1036
    rows={p:allrows[p] for p in ('W1','E2')}
    wins=[FULL[0]]+[trim(rows,w) for w in FULL[1:]]
    _,links=relations(rows,wins)
    b,parts,collision=analyze(links,3)
    assert collision is None and np.array_equal(b,np.eye(3))
    neq=np.array([v-u for part in parts for (p,c),u in part.items()
                  for (q,d),v in part.items() if p==q and c<d])
    groups=partition(rows,wins)
    records=[];witness=None;cache={};calls=0
    def selections(left,start,selected):
        if left==0:
            yield selected
        else:
            for j in range(start,len(groups)):
                k=len(groups[j])
                if k<=left:yield from selections(left-k,j+1,selected+groups[j])
    for count in range(6):
        total=local=unknown=0
        for selection in selections(count,0,[]):
            total+=1
            if total>250000:break
            trig=set(selection)
            def hits(p,start,end):return sum(r==p and start<=t<end for r,t in trig)
            key=(hits('E2',39,74),hits('W1',34,64),hits('E2',1,35)-hits('W1',1,30))
            if key not in cache:
                delta=np.array([35,30,5])[:,None]*np.arange(P)+np.array(key)[:,None]
                cache[key]=[(int(a),offsets(parts,delta[:,a])) for a in np.flatnonzero(np.all(neq@delta%P!=0,axis=0))]
            if not cache[key]:continue
            local+=1
            cum={p:np.r_[0,np.cumsum([int((p,t) in trig) for t in range(len(row)-1)])] for p,row in rows.items()}
            for a,pos in cache[key]:
                steps={p:((a*(np.arange(len(row))-1)+cum[p]-cum[p][1])%P).tolist() for p,row in rows.items()}
                out,capped=fit(rows,pos,steps,a,trig)
                unknown+=int(capped);calls+=1
                if out:
                    for p,t,q,s,n in wins:assert out['decoded'][p][t:t+n]==out['decoded'][q][s:s+n]
                    witness=dict(key=out,triggers=sorted(trig))
                    break
            if witness or calls>=1200:break
        status='replay' if witness else 'unknown' if unknown or calls>=1200 or total>250000 else 'excluded'
        records.append(dict(trigger_count=count,status=status,selections=total,locally_possible=local,capped=unknown))
        print(records[-1],flush=True)
        if witness or calls>=1200 or total>250000:break
    # End-to-end recovery on a physical single-trigger plant with private decks,
    # including a deck that starts on the trigger and ordinary visits of its card.
    rng=random.Random(1681)
    roots={p:rng.sample(range(P),P) for p in rows};cts={};ts=set();walks={}
    for p,row in rows.items():
        deck=roots[p].copy();ct=[];clock=[]
        for t in range(len(row)):
            flag=t in (0,12,39) if p=='W1' else t in (8,39)
            h=0 if flag else rng.randrange(1,38)
            if flag:ts.add((p,t))
            ct.append(deck[h]);clock.append((19*t+sum(r==p and s<t for r,s in ts))%P)
            move=19+flag;deck=deck[move:]+deck[:move]
        walks[p]=[(v-clock[1])%P for v in clock];cts[p]=ct
    control,capped=fit(cts,[],walks,19,ts)
    assert control and not capped
    result=dict(records=records,witness=witness,calls=calls,windows=wins,scope='All W1 and E2 raw cells; other seven panels outside fit. One special read head, distinct cuts, ordinary cut including zero; normalized difference 1 by scaling. Preexposed, no universal guard.',
                plant_sha256=hashlib.sha256(json.dumps(roots).encode()).hexdigest(),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'private_commuting_passages.py',HERE/'private_period_clock.py')})
    if witness:result['key_sha256']=hashlib.sha256(json.dumps(witness,sort_keys=True).encode()).hexdigest()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    if witness:print(witness['triggers'],witness['key']['ordinary'])
if __name__=='__main__':main()
