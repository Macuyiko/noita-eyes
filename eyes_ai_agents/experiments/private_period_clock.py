"""Eliminate unknown periodic clock advances using cycles of equal-input hypotheses."""
from collections import defaultdict,deque
from itertools import combinations,product
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from stutter_common_slope import reduce_rows

HERE=Path(__file__).resolve().parent
P=83
INV=np.array([0]+[pow(i,-1,P) for i in range(1,P)])
def edges(data,windows):
    result=[]
    for p,q in combinations(data,2):
        for i in range(1,min(len(data[p]),len(data[q]))):
            if data[p][i]!=data[q][i]:
                break
            result.append(((p,data[p][i]),i,(q,data[q][i]),i))
    for p,t,q,s,n in windows:
        for i in range(n):
            result.append(((p,data[p][t+i]),t+i,(q,data[q][s+i]),s+i))
    return result

def analyze(links,period):
    n=max(max(t,s) for _,t,_,s in links)+1
    clock=np.zeros((n,period),dtype=np.int64)
    for t in range(n-1):
        clock[t+1]=clock[t]
        clock[t+1,t%period]+=1
    adj=defaultdict(list)
    for u,t,v,s in links:
        delta=clock[s]-clock[t]
        adj[u].append((v,delta));adj[v].append((u,-delta))
    parts=[]
    seen=set()
    cycles=[]
    for first in adj:
        if first in seen:continue
        pos={first:np.zeros(period,dtype=np.int64)}
        queue=deque([first])
        while queue:
            u=queue.popleft()
            for v,d in adj[u]:
                target=(pos[u]+d)%P
                if v not in pos:
                    pos[v]=target
                    queue.append(v)
                elif np.any(target!=pos[v]):
                    cycles.append((target-pos[v])%P)
        seen.update(pos)
        parts.append(pos)
    mat=np.array(cycles,dtype=np.int64).reshape(-1,period)
    piv=reduce_rows(mat,INV,P)
    free=sorted(set(range(period))-set(piv))
    basis=np.zeros((period,len(free)),dtype=np.int64)
    basis[free,np.arange(len(free))]=1
    basis[piv]=-mat[:len(piv),free]%P
    expressions=[]
    for part in parts:
        pos={v:(d@basis)%P for v,d in part.items()}
        used={}
        for (p,c),value in pos.items():
            token=(p,tuple(value))
            if token in used:
                return basis,None,[p,used[token],c]
            used[token]=c
        expressions.append(pos)
    return basis,expressions,None

def pack(data,parts,steps,coeff,rng):
    phase=[0]
    for i in range(max(map(len,data.values()))):
        phase.append((phase[-1]+steps[i%len(steps)])%P)
    occupied=defaultdict(set)
    charts=defaultdict(dict)
    items=[]
    for part in sorted(parts,key=len,reverse=True):
        pos=[(p,c,int(expr@coeff)%P) for (p,c),expr in part.items()]
        if len({(p,d) for p,c,d in pos})!=len(pos):
            return
        items.append(pos)
    # Pairwise exclusion masks for the relative placement of two components.
    allbits=(1<<P)-1
    constraints=defaultdict(dict)
    for i,left in enumerate(items):
        for j,right in enumerate(items[:i]):
            diff={(v-w)%P for p,c,v in left for q,d,w in right if p==q}
            if len(diff)==P:return
            if diff:
                constraints[i][j]=sum(1<<d for d in diff)
                constraints[j][i]=sum(1<<((-d)%P) for d in diff)
    budget=5000
    def visit(dom):
        nonlocal budget
        if not dom:return {}
        if budget<=0:return None
        budget-=1
        i=min(dom,key=lambda j:dom[j].bit_count())
        choices=dom[i]
        while choices and budget>0:
            bit=choices&-choices
            choices^=bit
            offset=bit.bit_length()-1
            rest=dom.copy()
            del rest[i]
            for j,mask in constraints[i].items():
                if j in rest:
                    forbidden=((mask<<offset)|(mask>>(P-offset)))&allbits
                    rest[j]&=~forbidden
                    if not rest[j]:break
            else:
                result=visit(rest)
                if result is not None:
                    result[i]=offset
                    return result
        return None
    offsets=visit({i:1 if i==0 else allbits for i in range(len(items))})
    if offsets is None:return
    for i,pos in enumerate(items):
        for p,c,d in pos:
            slot=(d+offsets[i])%P
            assert slot not in occupied[p]
            occupied[p].add(slot)
            charts[p][c]=slot
    decoded={}
    for p,row in data.items():
        spare=sorted(set(range(P))-occupied[p]);rng.shuffle(spare)
        for c in range(P):
            if c not in charts[p]:charts[p][c]=spare.pop()
        decoded[p]=[(charts[p][c]-phase[t])%P for t,c in enumerate(row)]
        root={v:k for k,v in charts[p].items()}
        assert [root[(h+phase[t])%P] for t,h in enumerate(decoded[p])]==row
    return dict(steps=steps,charts=dict(charts),K=len(set().union(*map(set,decoded.values()))),decoded=decoded)

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    windows=json.loads(prior.read_bytes())['registered']
    links=edges(data,windows)
    rng=random.Random(1675)
    periods=list(range(1,41))+[max(map(len,data.values()))-1]
    records=[]
    first=None
    for period in periods:
        basis,parts,collision=analyze(links,period)
        r=dict(period=period,dimension=basis.shape[1],collision=collision)
        if parts is not None and first is None:
            lines=set()
            for part in parts:
                for u,v in combinations(part,2):
                    if u[0]!=v[0]:continue
                    delta=(part[u]-part[v])%P
                    lines.add(tuple(delta*pow(int(delta[np.flatnonzero(delta)[0]]),-1,P)%P))
            test=np.array(sorted(lines))
            generator=np.random.default_rng(1675+period)
            def feasible():
                for _ in range(200):
                    vals=generator.integers(P,size=(basis.shape[1],512))
                    for coeff in vals[:,np.all(test@vals%P!=0,axis=0)].T:
                        yield coeff
            for trial,coeff in enumerate(feasible()):
                if trial==1000:break
                steps=(basis@coeff%P).tolist()
                key=pack(data,parts,steps,coeff,rng)
                if key:
                    for (p,c),t,(q,d),s in links:
                        assert key['decoded'][p][t]==key['decoded'][q][s]
                    r['trial']=trial
                    first=dict(period=period,key=key)
                    break
        records.append(r)
    # Equality of step sizes is invariant under subtracting a constant and
    # scaling every step. Constant schedules belong to the linear subspace.
    basis,parts,_=analyze(links,35)
    assert np.all(basis@np.ones(basis.shape[1],dtype=np.int64)%P==1)
    profiles={}
    for distinct in (2,3):
        patterns=[]
        for x in product(range(distinct),repeat=basis.shape[1]):
            # Free coordinates can use fewer distinct values than the full
            # vector; name their values by first appearance.
            if x[0]!=0 or list(dict.fromkeys(x))!=list(range(max(x)+1)) or max(x)==0:
                continue
            for z in (range(2,P) if max(x)==2 else [2]):
                coeff=np.array([(0,1,z)[i] for i in x])
                full=basis@coeff%P
                if len(set(full))==distinct:
                    patterns.append(full.tolist())
        profiles[distinct]=patterns
    ternary=[]
    for shape in profiles[3]:
        # Recover free coefficients from identity rows (any duplicate works).
        free_rows=[next(j for j,row in enumerate(basis) if np.array_equal(row,unit)) for unit in np.eye(basis.shape[1],dtype=np.int64)]
        intrinsic=0; replay=None
        for offset in range(P):
            steps=[(h+offset)%P for h in shape]
            coeff=np.array(steps)[free_rows]
            def distinct_positions(part):
                return len({(p,int(vec@coeff)%P) for (p,c),vec in part.items()})==len(part)
            if all(distinct_positions(part) for part in parts):
                intrinsic+=1
                if replay is None:
                    key=pack(data,parts,steps,coeff,rng)
                    if key:
                        assert all(key['decoded'][p][t]==key['decoded'][q][s] for (p,c),t,(q,d),s in links)
                        replay=key
        ternary.append(dict(noncolliding=intrinsic,replay=replay))
    # Construct synthetic aligned cells directly with the original panel/time
    # pairs, preserving the equality graph of plaintext positions.
    parent={}
    def root(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=root(parent[x])
        return parent[x]
    for (p,c),t,(q,d),s in links:
        x,y=root((p,t)),root((q,s))
        parent[x]=y
    period=7; steps=[rng.randrange(P) for _ in range(period)]
    phase=[0]
    for i in range(136):phase.append((phase[-1]+steps[i%period])%P)
    decks={p:rng.sample(range(P),P) for p in data}
    heads={root(u):rng.randrange(37) for u in list(parent)}
    def emit(p,t):return decks[p][(heads[root((p,t))]+phase[t])%P]
    plant=[((p,emit(p,t)),t,(q,emit(q,s)),s) for (p,c),t,(q,d),s in links]
    basis,parts,collision=analyze(plant,period)
    assert collision is None
    # RREF construction gives identity rows on free coordinates. Verify the
    # planted steps belong to the computed subspace independently by rank.
    assert len(reduce_rows(np.vstack((basis.T,steps)),INV,P))==basis.shape[1]
    sensitivity=[]
    for j in range(len(windows)):
        sub=edges(data,windows[:j]+windows[j+1:])
        first_free=next((k for k in range(1,36) if analyze(sub,k)[2] is None),None)
        sensitivity.append(first_free)
    key_digest=hashlib.sha256(json.dumps(first['key'],sort_keys=True).encode()).hexdigest() if first else None
    print('omit-one first no forced collision',sensitivity)
    out=dict(key_sha256=key_digest,omit_one_first_linear_pass=sensitivity,records=records,first=first,windows=windows,period35_step_shapes=profiles,ternary=ternary,plant_sha256=hashlib.sha256(json.dumps([steps,decks,sorted(heads.items())]).encode()).hexdigest(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'stutter_common_slope.py')},
             scope='Shared advance by raw cell index, independent 83-slot decks; all openings and nine preselected ties, previous exposure; no alphabet cap or structural no-double assumption.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print([(r['period'],r['dimension'],r['collision']) for r in records])
    print('normalized step shapes',{k:len(v) for k,v in profiles.items()})
    print('ternary',[(x['noncolliding'],bool(x['replay'])) for x in ternary])
    print('first replay',None if not first else (first['period'],first['key']['K']))
if __name__=='__main__':main()
