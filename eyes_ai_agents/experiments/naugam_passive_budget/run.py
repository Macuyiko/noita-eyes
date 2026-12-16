import hashlib
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
INF=10**7
PARAM=(83,33,8,41)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def tree(rows):
    children=[{}]
    for row in rows:
        node=0
        for c in row:
            if c not in children[node]: children[node][c]=len(children); children.append({})
            node=children[node][c]
    return children

def cost_row(children,card,param):
    p,d,s,k=param
    assert d%p and k>=max(map(len,children))+2
    plus=[(x+d+s)%p for x in range(p)]
    still=[(x+s)%p for x in range(p)]
    minus=[(x-d+s)%p for x in range(p)]
    can_touch=[(x-d)%p<k for x in range(p)]
    dp=[[0]*p for _ in children]
    for node in range(len(children)-1,-1,-1):
        branches=children[node]
        if not branches: continue
        selected=branches.get(card); others=[dp[j] for c,j in branches.items() if c!=card]
        for x in range(p):
            if selected is not None:
                if x>=k: dp[node][x]=INF; continue
                mandatory=dp[selected][plus[x]]
                if mandatory>=INF: dp[node][x]=INF; continue
            else: mandatory=0
            base=0; impossible=0; repair=INF; delta=0
            for child in others:
                a=child[still[x]]
                b=min(INF,child[minus[x]]+1) if can_touch[x] else INF
                if a>=INF: impossible+=1; repair=b
                else: base+=a; delta=min(delta,b-a)
            best=INF if impossible>1 else base+repair if impossible==1 else base+delta
            dp[node][x]=min(INF,mandatory+best)
    return dp[0]

def hungarian(cost):
    n=len(cost); u=[0]*(n+1); v=[0]*(n+1); p=[0]*(n+1); way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i; j0=0; minv=[INF*n]*(n+1); used=[False]*(n+1)
        while True:
            used[j0]=True; i0=p[j0]; delta=INF*n; j1=0
            for j in range(1,n+1):
                if used[j]: continue
                cur=cost[i0-1][j-1]-u[i0]-v[j]
                if cur<minv[j]: minv[j]=cur; way[j]=j0
                if minv[j]<delta: delta=minv[j]; j1=j
            for j in range(n+1):
                if used[j]: u[p[j]]+=delta; v[j]-=delta
                else: minv[j]-=delta
            j0=j1
            if p[j0]==0: break
        while True:
            j1=way[j0]; p[j0]=p[j1]; j0=j1
            if j0==0: break
    q=[None]*n
    for j in range(1,n+1): q[p[j]-1]=j-1
    return dict(positions=q,cost=sum(cost[c][q[c]] for c in range(n)),u=u[1:],v=v[1:])

def evaluate(children,key,param):
    p,d,s,k=param; states=[None]*len(children); states[0]=list(key)
    illegal=0; passive=[0]*p
    for node,branches in enumerate(children):
        for c,child in branches.items():
            deck=states[node][:]; h=deck.index(c); illegal+=h>=k
            j=(h+d)%p; passive[deck[j]]+=1; deck[h],deck[j]=deck[j],deck[h]
            states[child]=deck[-s:]+deck[:-s] if s else deck
    return dict(illegal=illegal,passive=passive)

def cayley(key,truth):
    inv={c:i for i,c in enumerate(truth)}; perm=[inv[c] for c in key]; seen=set(); cycles=0
    for root in range(len(key)):
        if root in seen: continue
        cycles+=1; x=root
        while x not in seen: seen.add(x); x=perm[x]
    return len(key)-cycles

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]; assert sum(map(len,raw))==1036
    sp=ROOT/'experiments/naugam_two_card_tree/sources.json'; sources=json.loads(sp.read_bytes())
    cases=[]
    datasets=[(f'source{i}',s['rows'],s['key']) for i,s in enumerate(sources)]+[('actual_external',[r[1:] for r in raw],None)]
    for name,rows,truth in datasets:
        start=time.monotonic(); tr=tree(rows); n=len(tr)-1
        costs=[cost_row(tr,c,PARAM) for c in range(83)]; match=hungarian(costs)
        assert sorted(match['positions'])==list(range(83))
        key=[None]*83
        for c,q in enumerate(match['positions']): key[q]=c
        evaluation=evaluate(tr,key,PARAM)
        rec=dict(name=name,rows=rows,edges=n,costs=costs,matching=match,estimated_key=key,estimate=evaluation,
                 slack=n-match['cost'],seconds=time.monotonic()-start)
        if truth is not None:
            physical=evaluate(tr,truth,PARAM); assert physical['illegal']==0 and sum(physical['passive'])==n
            assert all(costs[c][truth.index(c)]<=physical['passive'][c] for c in range(83))
            rng=random.Random(845000+len(cases)); baseline=[]
            for _ in range(128):
                candidate=rng.sample(range(83),83)
                baseline.append(dict(cayley=cayley(candidate,truth),illegal=evaluate(tr,candidate,PARAM)['illegal']))
            rec.update(truth=truth,truth_min_cost=sum(costs[c][truth.index(c)] for c in range(83)),truth_physical=physical,
                       estimate_cayley=cayley(key,truth),baseline=baseline,baseline_seed=845000+len(cases))
        cases.append(rec)
        print(name,'EDGES',n,'BOUND',match['cost'],'SLACK',rec['slack'],'ILLEGAL',evaluation['illegal'],
              'CAYLEY',rec.get('estimate_cayley'),'SECONDS',rec['seconds'],flush=True)
    save('result.json',dict(parameter=PARAM,cases=cases,hashes={str(p.relative_to(ROOT)):sha(p) for p in [cp,sp,HERE/'PLAN.md',HERE/'run.py']}))

if __name__=='__main__': main()
