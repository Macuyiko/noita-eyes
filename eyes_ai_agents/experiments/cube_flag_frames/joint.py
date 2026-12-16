import json
import random
import time
from collections import deque
from run import HERE,ROOT,geometry,signature,digest,save

def compile_components(maps):
    adj=[[] for _ in range(84)]; eid=0
    for colour,edges in enumerate(maps):
        for a,b in edges:
            adj[a].append((b,colour,0,eid)); adj[b].append((a,colour,1,eid)); eid+=1
    visited=set(); components=[]
    for root in [30]+list(range(84)):
        if root in visited: continue
        visited.add(root); queue=deque([root]); used=set(); steps=[]; nodes=[root]
        while queue:
            a=queue.popleft()
            for b,c,inv,e in adj[a]:
                if e in used: continue
                used.add(e); new=b not in visited
                steps.append((a,b,c+3*inv,new))
                if new: visited.add(b); queue.append(b); nodes.append(b)
        components.append((root,nodes,steps))
    return components

def embed(component,perms,rootflag):
    root,nodes,steps=component; q=[-1]*84; q[root]=rootflag; used=1<<rootflag
    for a,b,c,new in steps:
        y=perms[c][q[a]]
        if new:
            if used>>y&1: return None
            used|=1<<y; q[b]=y
        elif q[b]!=y: return None
    return q,used

def remaining(components,perms,main):
    options=[]
    for comp in components[1:]:
        rows=[row for f in range(84) if (row:=embed(comp,perms,f)) is not None]
        if not rows: return None
        options.append((comp,rows))
    options.sort(key=lambda x:(-len(x[0][1]),len(x[1])))
    def visit(k,q,used):
        if k==len(options): return q
        comp,rows=options[k]
        for row,mask in rows:
            if used&mask: continue
            newq=q[:]
            for node in comp[1]: newq[node]=row[node]
            ans=visit(k+1,newq,used|mask)
            if ans is not None: return ans
        return None
    return visit(0,*main)

def search(maps,actions,candidates,limit=180):
    start=time.monotonic(); components=compile_components(maps)
    first=candidates[0][0]; p=actions[first]
    inverses=[tuple(row.index(x) for x in range(84)) for row in actions]
    fixed=[x for x in range(84) if p[x]==x]
    assert any(a==b==30 for a,b in maps[0])
    tuples=roots=main_ok=0
    for second in candidates[1]:
        for third in candidates[2]:
            if tuples%1024==0 and time.monotonic()-start>limit:
                return dict(status='UNKNOWN',tuples=tuples,roots=roots,main_embeddings=main_ok,seconds=time.monotonic()-start)
            tuples+=1
            perms=[p,actions[second],actions[third],inverses[first],inverses[second],inverses[third]]
            for f in fixed:
                roots+=1; main=embed(components[0],perms,f)
                if main is None: continue
                main_ok+=1; q=remaining(components,perms,main)
                if q is not None:
                    assert sorted(q)==list(range(84))
                    assert all(actions[g][q[a]]==q[b] for g,edges in zip([first,second,third],maps) for a,b in edges)
                    return dict(status='SAT',tuples=tuples,roots=roots,main_embeddings=main_ok,chart=q,
                                elements=[first,second,third],component_sizes=[len(c[1]) for c in components],seconds=time.monotonic()-start)
    return dict(status='UNSAT',tuples=tuples,roots=roots,main_embeddings=main_ok,
                component_sizes=[len(c[1]) for c in components],seconds=time.monotonic()-start)

def main():
    prior=json.loads((HERE/'result.json').read_bytes()); flags,points,actions=geometry()
    rows=[r for r in prior['target'] if r['offset']==0]
    candidates=[[i for i,p in enumerate(actions) if list(signature(p)) in [r['cycles'] for r in row['allowed_types']]] for row in rows]
    g=actions[candidates[0][0]]; inv=[tuple(p.index(x) for x in range(84)) for p in actions]
    conjugates={tuple(h[g[hinv[x]]] for x in range(84)) for h,hinv in zip(actions,inv)}
    assert conjugates=={actions[i] for i in candidates[0]}
    target=[]; controls=[]; sources=[]
    for h in range(3):
        maps=[r['edges'] for r in prior['target'] if r['offset']==h]
        outcome=search(maps,actions,candidates)
        target.append(dict(offset=h,**outcome)); print('TARGET',h,outcome,flush=True)
        rng=random.Random(844100+h); elements=[candidates[0][0],rng.choice(candidates[1]),rng.choice(candidates[2])]
        chart=list(range(84)); fixed=next(x for x in range(84) if g[x]==x)
        rest=[x for x in range(84) if x!=fixed]; rng.shuffle(rest)
        chart=[fixed if i==30 else rest.pop() for i in range(84)]; inverse=[chart.index(x) for x in range(84)]
        generated=[[(a,inverse[actions[j][chart[a]]]) for a,b in edges] for j,edges in zip(elements,maps)]
        sources.append(dict(offset=h,seed=844100+h,elements=elements,chart=chart,maps=generated))
        outcome=search(generated,actions,candidates)
        assert outcome['status']=='SAT'
        controls.append(dict(offset=h,**outcome)); print('SOURCE',h,'SAT',outcome['tuples'],'SECONDS',outcome['seconds'],flush=True)
    save('sources.json',sources)
    save('joint.json',dict(candidate_counts=list(map(len,candidates)),conjugacy_class=len(conjugates),target=target,controls=controls,
        hashes={str(p.relative_to(ROOT)):digest(p) for p in [HERE/'PLAN.md',HERE/'JOINT_PLAN.md',HERE/'run.py',HERE/'joint.py',HERE/'result.json',HERE/'sources.json']}))

if __name__=='__main__': main()
