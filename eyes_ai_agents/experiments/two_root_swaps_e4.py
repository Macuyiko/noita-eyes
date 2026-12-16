"""Third topology: E4 is a common parent for separate W4 and E5 transpositions."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
from two_root_swaps import HERE,arrays,filter_swaps
from one_swap_third_panel import rename,accepts
from overlap_shared_entry_orbits import relations, conflict


def certificates(edges):
    from collections import defaultdict
    adj=defaultdict(list)
    for (_,x),(_,y),d,(_,p,q) in edges:
        v=sum(z*5**i for i,z in enumerate(d))
        support=frozenset((panel,label) for panel,label in ((p,x),(q,y)) if panel)
        adj[x].append((y,v,support))
        adj[y].append((x,-v,support))
    constraints=set()
    for x,neighbors in adj.items():
        seen=defaultdict(list)
        for m,d,s in neighbors:
            for y,e,t in adj[m]:
                support=s|t
                for other,u in seen[d+e]:
                    if y!=other:constraints.add(u|support)
                seen[d+e].append((y,support))
    return sorted(constraints,key=len)


def planted(seed):
    import random
    rng=random.Random(seed)
    template=rng.choices(range(26),k=45)
    edits=[(10,0),(39,2)]
    root=rng.sample(range(83),83)
    moves=rng.choices(range(83),k=29)
    swaps={p:rng.sample(root,2) for p in (1,2)}
    rows=[]
    for p in range(3):
        word=template.copy()
        for i,q in edits:
            if p==q:word[i]=26+p
        if p==1:word.insert(8,27)
        offset=rng.randrange(83)
        row=[]
        for h in word:
            row.append(root[(h-offset)%83])
            offset+=moves[h]
        rows.append(rename(row,swaps[p]) if p else row)
    clauses=certificates(relations(rows,edits,(0,1,2)))
    assert all(any(label in swaps[p] for p,label in c) for c in clauses)
    for p in (1,2):
        opts=np.array([swaps[p]])
        assert filter_swaps(*arrays(rows,edits,p,(0,p)),opts)[0]
        fixed=rows.copy()
        fixed[3-p]=rename(rows[3-p],swaps[3-p])
        assert filter_swaps(*arrays(fixed,edits,p),opts)[0]
    assert accepts([rows[0],rename(rows[1],swaps[1]),rename(rows[2],swaps[2])],edits,(0,1,2))
    return dict(clauses=len(clauses),keyhash=hashlib.sha256(json.dumps([root,moves,swaps,template]).encode()).hexdigest())


def main():
    source=HERE.parent/'data/corpus.json'
    shapes=HERE/'triple_branch_gap.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    cases=next(r['solutions'] for r in json.loads(shapes.read_bytes())['results'] if r['w4_omitted']==67)
    candidates=np.array(list(combinations(range(83),2)))
    controls=[planted(s) for s in range(64)]
    out=[]
    for case in cases:
        edits=list(map(tuple,case))
        choices=[]
        for p in (1,2):
            mask=filter_swaps(*arrays(rows,edits,p,(0,p)),candidates)
            choices.append(candidates[mask])
        first,second=sorted((1,2),key=lambda p:len(choices[p-1]))
        square=0
        passed=[]
        after_certificates=0
        clauses=certificates(relations(rows,edits,(0,1,2)))
        pools=[]
        for clause in clauses:
            active=[{label for side,label in clause if side==p} for p in (first,second)]
            hits=np.isin(choices[second-1],list(active[1])).any(axis=1)
            pools.append((active[0],hits))
        for s in choices[first-1]:
            possible=np.ones(len(choices[second-1]),dtype=bool)
            for active,hits in pools:
                if s[0] not in active and s[1] not in active:possible &= hits
            others=choices[second-1][possible]
            after_certificates+=len(others)
            if not len(others):continue
            fixed=rows.copy()
            fixed[first]=rename(rows[first],s)
            # If even the two fixed panels collide, no second swap can repair them.
            edges=[e for e in relations(fixed,edits,(0,1,2)) if second not in e[3][1:]]
            if conflict(edges):continue
            mask=filter_swaps(*arrays(fixed,edits,second),others)
            for t in others[mask]:
                square+=1
                fixed[second]=rename(rows[second],t)
                if accepts(fixed,edits,(0,1,2)):
                    passed.append({first:s.tolist(),second:t.tolist()})
        out.append(dict(edits=case,pair_counts=list(map(len,choices)),cert_survivors=after_certificates,square=square,passed=passed))
    print(sum(x['square'] for x in out),sum(len(x['passed']) for x in out))
    files=[source,shapes,Path(__file__),HERE/'two_root_swaps.py',HERE/'one_swap_third_panel.py',HERE/'overlap_shared_entry_orbits.py',HERE/'overlap_commuting_differences.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':
    main()


