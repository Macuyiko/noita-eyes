from column_orbit import C,D,fixed
from pathlib import Path
import json,hashlib,random,itertools
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
P=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
def solve(job):
    R,edges,t,cap=job
    segs=[('W1',0,t+1),('W1',t+1,len(R['W1'])),('E2',0,len(R['E2']))]
    eq=defaultdict(list);obs={}
    for s,(k,a,b) in enumerate(segs):
        for i in range(a,b):
            obs[k,i]=(s,R[k][i]),i-a
            eq[s,R[k][i]]
    for u,v in edges:
        x,i=obs[u];y,j=obs[v]
        eq[x].append((y,j-i));eq[y].append((x,i-j))
    out=dict(trigger=t)
    def finish(v):out['status']=v;return out
    marked=R['W1'][t]
    if (1,marked) not in eq:eq[1,marked]=[]
    head=defaultdict(list)
    for u,(x,i) in obs.items():head[x].append((i,u==('W1',t)))
    groups=[];seen=set()
    for x in eq:
        if x in seen:continue
        pos={x:0};q=[x]
        for y in q:
            for z,d in eq[y]:
                h=(pos[y]+d)%83
                if z not in pos:pos[z]=h;q.append(z)
                if pos[z]!=h:return finish('cycle')
        seen.update(q)
        if len(set((s,p) for (s,c),p in pos.items()))<len(pos):return finish('collision')
        opts=[]
        for a in range(83):
            hh=[((pos[y]+a-i)%83,b) for y in q for i,b in head[y]]
            if any((v==0)!=b for v,b in hh):continue
            H=set(v for v,b in hh)
            if any(v and v-1 in H for v in H):continue
            opts.append(({y:(h+a)%83 for y,h in pos.items()},H))
        if not opts:return finish('local')
        groups.append(opts)
    with Cadical195() as solver:
        top=83
        def amo(v):
            nonlocal top
            if len(v)<2:return
            f=CardEnc.atmost(v,1,top_id=top)
            solver.append_formula(f.clauses);top=f.nv
        for i in range(1,83):solver.add_clause([-i,-i-1])
        enc=CardEnc.atmost(list(range(1,84)),37,top_id=top,encoding=EncType.cardnetwrk)
        top=enc.nv;solver.append_formula(enc.clauses)
        slots=defaultdict(list);options={}
        for opts in groups:
            vv=[]
            for pos,H in opts:
                top+=1;v=top;vv.append(v);options[v]=pos
                for h in H:solver.add_clause([-v,h+1])
                for (s,c),h in pos.items():
                    slots[s,h].append(v)
                    if s==1 and c==marked:solver.add_clause([-v,-1-h])
            solver.add_clause(vv);amo(vv)
        for v in slots.values():amo(v)
        solver.conf_budget(cap)
        ok=solver.solve_limited()
        out['stats']=solver.accum_stats()
        if not ok:return finish('UNSAT' if ok==False else 'UNKNOWN')
        model=set(solver.get_model());decks=[]
        for s in range(3):
            used={h:c for v,pos in options.items() if v in model for (j,c),h in pos.items() if j==s}
            free=iter(sorted(set(range(83))-set(used.values())))
            decks.append([used[h] if h in used else next(free) for h in range(83)])
        before=decks[0][t:]+decks[0][:t] if t<83 else decks[0][t%83:]+decks[0][:t%83]
        perm=[before.index(c) for c in decks[1]]
        M={};hits=[]
        for k,r in R.items():
            state=decks[0 if k=='W1' else 2]
            for i,c in enumerate(r):
                h=M[k,i]=state.index(c)
                if h==0:hits.append((k,i))
                state=state[1:]+state[:1] if h else [state[x] for x in perm]
        assert hits==[('W1',t)]
        H=set(M.values())
        assert len(H)<=37 and all((h-1 if h else perm.index(0)) not in H for h in H)
        assert all(M[u]==M[v] for u,v in edges)
        key=[decks[0],decks[2],perm,sorted(H)]
        out.update(key=key,sha=sha(json.dumps(key).encode()))
        return finish('SAT')
def main():
    rng=random.Random(2173)
    R={k:D[k] for k in ('W1','E2')}
    times=[*range(59,69),*range(89,99)]
    edges=[(u,v) for u,v,_ in fixed]
    rename=rng.sample(range(83),83)
    ctrl={k:[rename[c] for c in row] for k,row in R.items()}
    jobs=[(d,edges,t,100000) for d in (R,ctrl) for t in times]
    plants=[]
    for t in times:
        if any(('W1',t) in pair for pair in edges):continue
        H=[0]+rng.sample(list(range(2,83,2)),36)
        perm=rng.sample(range(83),83)
        while perm.index(0) in H:perm=rng.sample(range(83),83)
        from fresh_clock import components
        M={(k,i):rng.choice(H[1:]) for k,r in R.items() for i in range(len(r))}
        for g in components(edges):
            for u in g:M[u]=M[g[0]]
        M['W1',t]=0
        data={};roots=[]
        for k,r in R.items():
            st=rng.sample(range(83),83);roots.append(st);data[k]=[]
            for i in range(len(r)):
                h=M[k,i];data[k].append(st[h]);st=st[1:]+st[:1] if h else [st[x] for x in perm]
        plants.append(sha(json.dumps([roots,perm,H,M['W1',t]]).encode()))
        jobs.append((data,edges,t,100000))
    with ProcessPoolExecutor(8) as ex:rec=list(ex.map(solve,jobs))
    for batch in (rec[:20],rec[20:40],rec[40:]):print([(x['trigger'],x['status'],len(x['key'][3]) if 'key'in x else 0) for x in batch])
    assert not any(x['status'] not in ('SAT','UNKNOWN') for x in rec[40:])
    out=dict(hashes={x.name:sha(x.read_bytes()) for x in (P,C,P.with_name('column_orbit.py'),P.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full through end. first20 target, next20 renaming, last plants',seed=2173,cap=100000,plants=plants,results=rec)
    P.with_suffix('.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
