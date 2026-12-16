import functools
import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; INF=10**7
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def independent_tree(rows):
    histories={()}
    for row in rows:
        for n in range(1,len(row)+1): histories.add(tuple(row[:n]))
    order=sorted(histories,key=lambda x:(len(x),x)); index={x:i for i,x in enumerate(order)}
    children=[{} for _ in order]
    for word in order[1:]: children[index[word[:-1]]][word[-1]]=index[word]
    return children

def enumerate_touch_choices(children,card,param):
    p,d,s,k=param; assert k>=max(map(len,children))+2
    dp=[[0]*p for _ in children]
    for node in reversed(range(len(children))):
        if not children[node]: continue
        for x in range(p):
            selected=children[node].get(card)
            if selected is not None and x>=k: dp[node][x]=INF; continue
            others=[j for c,j in children[node].items() if c!=card]
            choices=[None]+(others if (x-d)%p<k else [])
            best=INF
            for touch in choices:
                cost=0 if selected is None else dp[selected][(x+d+s)%p]
                for child in others: cost+=dp[child][(x+s-d if child==touch else x+s)%p]
                if touch is not None: cost+=1
                best=min(best,cost)
            dp[node][x]=best
    return dp[0]

def literal_head_oracle(children,card,param):
    p,d,s,k=param
    @functools.lru_cache(None)
    def value(node,pos):
        if not children[node]: return 0
        best=INF; branches=list(children[node].items())
        for heads in it.permutations(range(k),len(branches)):
            cost=0
            for (label,child),h in zip(branches,heads):
                if (label==card)!=(h==pos): break
                partner=(h+d)%p
                after=(partner if pos==h else h if pos==partner else pos)
                cost+=value(child,(after+s)%p)+(pos==partner)
            else: best=min(best,cost)
        return best
    return [value(0,x) for x in range(p)]

def unrotated_replay(children,key,param):
    p,d,s,k=param; loc=[key.index(c) for c in range(p)]
    states=[None]*len(children); states[0]=(list(key),loc,0)
    illegal=0; passive=[0]*p
    for node in range(len(children)):
        for c,child in children[node].items():
            deck,positions,clock=states[node]; deck=deck[:]; positions=positions[:]
            x=positions[c]; illegal+=(x+clock)%p>=k
            y=(x+d)%p; partner=deck[y]; passive[partner]+=1
            deck[x],deck[y]=deck[y],deck[x]; positions[c],positions[partner]=y,x
            states[child]=(deck,positions,(clock+s)%p)
    return dict(illegal=illegal,passive=passive)

def distance(key,truth):
    mapping={a:b for a,b in zip(key,truth)}; cycles=0
    while mapping:
        cycles+=1; x=next(iter(mapping))
        while x in mapping: x=mapping.pop(x)
    return len(key)-cycles

def main():
    begin=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); param=result['parameter']
    for name,digest in result['hashes'].items(): assert sha(ROOT/name)==digest
    # Exhaust all head assignments in each tiny projected problem; no cost recurrence reuse.
    rng=random.Random(845999); tiny=0; negative=0
    from run import cost_row,hungarian,tree
    for i in range(120):
        p=5 if i<60 else 7; d=rng.randrange(1,p); s=rng.randrange(p); k=4 if p==5 else 5
        rows=[[rng.randrange(p) for _ in range(rng.randrange(1,5))] for _ in range(2)]
        children=independent_tree(rows); assert max(map(len,children))<=2
        for card in range(p):
            oracle=literal_head_oracle(children,card,(p,d,s,k))
            assert oracle==cost_row(children,card,(p,d,s,k))
            assert oracle==enumerate_touch_choices(children,card,(p,d,s,k)); tiny+=p
    children=independent_tree([[0,0]])
    costs=[cost_row(children,c,(7,3,1,3)) for c in range(7)]
    assert hungarian(costs)['cost']>len(children)-1; negative+=1
    reports=[]
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes()); actual=[corpus['full'][n][1:] for n in corpus['names']]
    for rec in result['cases']:
        tr=independent_tree(rec['rows']); n=len(tr)-1; assert n==rec['edges']
        if rec['name']=='actual_external': assert rec['rows']==actual
        costs=[enumerate_touch_choices(tr,c,param) for c in range(83)]
        assert costs==rec['costs']
        match=rec['matching']; positions=match['positions']; u=match['u']; v=match['v']
        assert sorted(positions)==list(range(83))
        assert all(u[c]+v[q]<=costs[c][q] for c in range(83) for q in range(83))
        assert all(u[c]+v[positions[c]]==costs[c][positions[c]] for c in range(83))
        assert match['cost']==sum(u)+sum(v)==sum(costs[c][positions[c]] for c in range(83))
        key=rec['estimated_key']; assert all(key[q]==c for c,q in enumerate(positions))
        assert unrotated_replay(tr,key,param)==rec['estimate']
        assert rec['slack']==n-match['cost']
        if 'truth' in rec:
            truth=rec['truth']; replay=unrotated_replay(tr,truth,param)
            assert replay==rec['truth_physical'] and replay['illegal']==0 and sum(replay['passive'])==n
            assert all(costs[c][truth.index(c)]<=replay['passive'][c] for c in range(83))
            assert sum(costs[c][truth.index(c)] for c in range(83))==rec['truth_min_cost']
            assert distance(key,truth)==rec['estimate_cayley']
            rng=random.Random(rec['baseline_seed'])
            for row in rec['baseline']:
                candidate=rng.sample(range(83),83)
                assert row==dict(cayley=distance(candidate,truth),illegal=unrotated_replay(tr,candidate,param)['illegal'])
        reports.append(dict(name=rec['name'],all_card_costs_recomputed=True,dual_certificate=True,replay=True))
        print('AUDIT',rec['name'],'PASS',flush=True)
    audit=dict(status='PASS',cases=reports,tiny_start_states=tiny,negative_cases=negative,seconds=time.monotonic()-begin,
               hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'PLAN.md',HERE/'run.py',HERE/'check.py',HERE/'result.json',ROOT/'data/corpus.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print('PASS',audit['seconds'],flush=True)

if __name__=='__main__': main()
