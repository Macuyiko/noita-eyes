import hashlib
import json
import random
from pathlib import Path

from run import ROOT,HERE,R,NAMES,WINDOWS,aligns,certificate


def hash_object(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def compile_system(rows,alignment):
    events=[R.events([row],83,66)[0] for row in rows]
    parent={(p,x):(p,x) for p in range(9) for x in range(83) if x!=66}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    pairs=[];structural=[]
    for a,s,b,t,n in alignment:
        for i in range(n):
            ca=(a,s+i);cb=(b,t+i);pairs.append((ca,cb))
            x=events[a][s+i]['token'];y=events[b][t+i]['token']
            if (x is None)!=(y is None):
                structural.append(dict(kind='IDENTITY_MISMATCH',cells=[list(ca),list(cb)]))
            elif x is not None:
                parent[root((a,x))]=root((b,y))
    groups={}
    for key in parent:
        groups.setdefault(root(key),[]).append(key)
    components=sorted((sorted(g) for g in groups.values()),key=lambda g:g[0])
    col={tuple(x):j for j,g in enumerate(components) for x in g};equations=[]
    for ca,cb in pairs:
        a,i=ca;b,j=cb;left=events[a][i];right=events[b][j]
        if left['token'] is None or right['token'] is None or not(left['repeat'] and right['repeat']):
            continue
        delta=len(left['between'])-len(right['between']);coeff=[0]*len(components)
        for x in left['between']:
            coeff[col[a,x]]+=1
        for x in right['between']:
            coeff[col[b,x]]-=1
        coeff[col[a,left['token']]]+=delta
        equations.append(dict(cells=[list(ca),list(cb)],coefficients=coeff,rhs=delta))
    return dict(H=66,components=components,equations=equations,structural=structural)


def source(seed,lengths):
    rng=random.Random(seed);k=rng.randrange(1,82);decks=[]
    for p in range(9):
        deck=rng.sample(range(83),83);j=deck.index(66)
        deck[j],deck[k]=deck[k],deck[j];decks.append(deck)
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in aligns(2):
        for i in range(n):
            parent[root((a,s+i))]=root((b,t+i))
    # Exclude identity in these positive controls, a subset of the tested rule.
    available=[r for r in range(83) if r!=k]
    ops={root(x):rng.choice(available) for x in positions}
    rows=[];slots=[]
    for p,n in enumerate(lengths):
        d=decks[p][:];row=[];code=[]
        for i in range(n):
            r=ops[root((p,i))];c=d.pop(r);d.insert(k,c);row.append(c);code.append(r)
        rows.append(row);slots.append(code)
    problem=compile_system(rows,aligns(2));values=[]
    for group in problem['components']:
        colors={int(x in decks[p][:k]) for p,x in group}
        assert len(colors)==1;values.append(colors.pop())
    assert all(sum(a*b for a,b in zip(e['coefficients'],values))==e['rhs'] for e in problem['equations'])
    assert certificate(problem)['status']=='NO_PARITY_CONTRADICTION'
    return dict(seed=seed,source_sha256=hash_object(rows),input_slots_sha256=hash_object(slots),
                key_sha256=hash_object(dict(decks=decks,depth=k)),status='PASS')


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    rows=[full[p][2:] for p in NAMES]
    controls=[source(628000+i,list(map(len,rows))) for i in range(8)]
    results=[]
    for count in (3,4):
        problem=compile_system(rows,aligns(2)[:count])
        results.append(dict(windows=WINDOWS[:count],problem=problem,certificate=certificate(problem)))
    files=[ROOT/'data/corpus.json',HERE/'SEPARATE_PLAN.md',HERE/'run.py',
           ROOT/'experiments/bank_relations/relations.py',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; payload raw offset2',
             full_corpus_symbols=1036,controls=controls,results=results)
    (HERE/'separate.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print([(len(x['windows']),x['certificate']) for x in results])


if __name__=='__main__':
    main()
