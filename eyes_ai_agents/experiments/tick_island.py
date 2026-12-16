from tick_tree import ctrl_data,eq,D,Z,sha
"""A guarded active wheel sharing one update with an unguarded cycle of size 1 or 3."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from block_tree import prefix_tree
from one_double_cycle import source


def allowed(rows,m):
    fixed = {0} if m==1 else {0,1}
    return [[c for c in range(83) if all((t+x)%m in fixed for row in rows
            for t,value in enumerate(row) if value==c)] for x in range(m)]


def advance(deck,n,d,swap):
    s = deck.copy()
    if swap:
        s[0],s[d] = s[d],s[0]
    return s[1:n]+s[:1]+s[-1:]+s[n:-1]


def solve(rows,m,d,start,pins=None,cap=115000,cube=()):
    n = 83-m
    tree = prefix_tree(rows)
    top = 166
    clauses = []
    def var():
        nonlocal top
        top += 1
        return top
    root = [[var() for c in range(83)] for h in range(83)]
    for column in zip(*root):
        clauses.append(list(column))
    for row in root:
        enc = CardEnc.atmost(row,1,top_id=top)
        top = enc.nv
        clauses.extend(enc.clauses)
    for h in range(n):
        for b in (0,1):
            land = ((d-h if b and h in (0,d) else h)-1)%n
            clauses.append([-1-h,84+h if not b else -84-h,-1-land])
    for x,opts in enumerate(allowed(rows,m)):
        clauses.append([root[n+x][c] for c in opts])
        clauses.append([1+n+x if x in (0,1) else -1-n-x])
    parent = {}
    move = {}
    @lru_cache(None)
    def at(v,h,c):
        if not v:
            return root[h][c]
        p = parent[v]
        if h>=n:
            return at(p,n+(h-n-1)%m,c)
        orig = (h+1)%n
        a = at(p,orig,c)
        if orig not in (0,d):
            return a
        b = at(p,d-orig,c)
        y = var()
        for bit,x in ((move[v],a),(-move[v],b)):
            clauses.extend(([bit,-x,y],[bit,x,-y]))
        return y
    for v,edges in enumerate(tree):
        for c,w in edges.items():
            parent[w] = v
            bit = move[w] = var()
            for h in range(83):
                x = at(v,h,c)
                clauses.extend(([-x,1+h],[-x,84+h,-bit],[-x,-84-h,bit]))
    reads={};bits={};order=[]
    for k,row in zip(D,rows):
        v=0
        for i,c in enumerate(row,start):
            reads[k,i]=[at(v,h,c) for h in range(83)]
            v=tree[v][c]
            bits[k,i]=move[v];order.append(move[v])
    if not start:
        from wheel_header_coupling import opening_clauses
        clauses.extend(opening_clauses(rows,d,lambda h,c:root[h][c],order))
    for u,w in eq:
        for x,y in zip(reads[u]+[bits[u]],reads[w]+[bits[w]]):
            clauses.extend(([-x,y],[x,-y]))
    for k,b in cube:clauses.append([bits[k,start] if b else -bits[k,start]])
    assumptions = []
    if pins:
        deck,H,K = pins
        assumptions = [root[h][c] for h,c in enumerate(deck)]
        assumptions += [1+h if h in H else -1-h for h in range(83)]
        assumptions += [84+h if h in K else -84-h for h in H]
    with Cadical195(bootstrap_with=clauses) as sat:
        sat.conf_budget(cap)
        ok = sat.solve_limited(assumptions=assumptions)
        out = dict(status={None:'UNKNOWN',True:'SAT',False:'UNSAT'}[ok],stats=sat.accum_stats())
        if ok:
            model = set(sat.get_model())
            deck = [next(c for c,x in enumerate(row) if x in model) for row in root]
            H = [h for h in range(83) if h+1 in model]
            K = [h for h in H if 84+h in model]
            M={}
            for k,row in zip(D,rows):
                state = deck.copy()
                for i,c in enumerate(row,start):
                    h = state.index(c)
                    M[k,i]=h
                    assert h in H and reads[k,i][h] in model
                    state = advance(state,n,d,h in K)
            assert all(M[u]==M[w] for u,w in eq)
            assert sum(advance(list(range(83)),n,d,h in K).index(h) in H for h in H)==1
            out.update(deck=deck,heads=H,special=K)
    at.cache_clear()
    return out



B=Path(__file__)
def run(job):
    d,start,ctrl=job
    pins=None
    if ctrl:
        rng=random.Random(2202000+d+100*start)
        root=rng.sample(range(83),83)
        H=sorted((set(range(1,82,2))-{d})|{82})
        K=set(rng.sample(H,len(H)//2))
        inputs={(k,i):[rng.choice(H)] for k,r in D.items()for i in range(start,len(r))}
        for u,w in eq:
            old=inputs[w]
            for z in inputs:
                if inputs[z] is old:inputs[z]=inputs[u]
        rows=[]
        for k,r in D.items():
            state=root[:];out=[]
            for i in range(start,len(r)):
                h=inputs[k,i][0];out.append(state[h]);state=advance(state,82,d,h in K)
            rows.append(out)
        pins=(root,H,K)
    else:rows=[row[start:] for row in D.values()]
    r=solve(rows,1,d,start,pins)
    if ctrl:
        assert r['status']=='SAT'
        r['hash']=sha(json.dumps([rows,root,H,sorted(K)]).encode())
    r.update(d=d,start=start,control=ctrl)
    print(d,start,ctrl,r['status'],r['stats']['conflicts'],flush=True)
    return r
if __name__=='__main__':
    jobs=[(d,start,ctrl)for ctrl in [True,False]for d in range(1,42)for start in (0,1) if not ctrl or d in (1,2,7,21,41)]
    files=[Z,B,source,B.with_name('tick_tree.py'),B.with_name('fresh_clock.py')]+[Z.parent/'faro_mirrors'/(x+'.py')for x in ['one_double_cycle','block_tree','wheel_header_coupling']]
    rec=[]
    with ProcessPoolExecutor(5) as pool:
        for r in pool.map(run,jobs):
            rec.append(r)
            if len(rec)%10==0 or len(rec)==len(jobs):
                B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 or raw1 full, 60 weak ties, 82 active with one fixed point',results=rec))+'\n')
