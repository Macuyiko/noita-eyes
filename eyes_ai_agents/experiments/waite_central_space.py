"""Fold marked-card paths under a permutation commuting with every letter row."""
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]


def graph(texts,rows,commuting=None):
    groups=[]
    for text,row in zip(texts,rows,strict=True):
        assert len(row)==len(text)
        for card in set(row):
            s={a for a,y in zip(text,row) if y==card}
            for group in groups[:]:
                if group & s:
                    s.update(group)
                    groups.remove(group)
            groups.append(s)
    letters=max(groups,key=len)
    nodes={}
    def node(key):
        return nodes.setdefault(key,len(nodes))
    heads={a:node(('head',a)) for a in sorted(letters)}
    edges=[]
    equations=[]
    distinct=[list(heads.values())]
    for p,(text,row) in enumerate(zip(texts,rows)):
        origins=[]
        for card in sorted(set(row)):
            hits=[i for i,y in enumerate(row) if y==card]
            if text[hits[0]] not in heads:
                continue
            u=node((p,card,0))
            origins.append(u)
            offset=0
            for i in range(hits[-1]+1):
                a=text[i]
                if row[i]==card:
                    equations.append((heads[a],u,offset))
                if a==' ':
                    offset+=1
                elif i<hits[-1]:
                    if commuting is not None and a not in commuting and offset:
                        actual=node(('at',p,card,i))
                        equations.append((actual,u,offset))
                        u,offset=actual,0
                    v=node((p,card,i+1))
                    edges.append((u,a,v))
                    u=v
        distinct.append(origins)
    return len(nodes),equations,edges,distinct,sorted(letters)


def fold(data,m,commuting=None):
    n,eq,edges,distinct,_=data
    parent=list(range(n))
    offset=[0]*n
    def find(x):
        if parent[x]!=x:
            r,w=find(parent[x])
            offset[x]=reduce_offset(offset[x]+w)
            parent[x]=r
        return parent[x],offset[x]
    def merge(x,y,k):
        # x = space^k(y)
        a,i=find(x); b,j=find(y)
        diff=reduce_offset(j+k-i)
        if a==b:
            if diff and m is not None:
                raise ValueError('incompatible cycle distances')
            return False
        if a<b:
            parent[b]=a;offset[b]=reduce_offset(-diff)
        else:
            parent[a]=b;offset[a]=diff
        return True
    def reduce_offset(w):
        return w if m is None else w%m
    try:
        for x,y,k in eq:
            merge(x,y,k)
        changed=True
        while changed:
            changed=False
            for inv in (False,True):
                seen={}
                for x,g,y in edges:
                    if inv:
                        x,y=y,x
                    r,w=find(x)
                    commutes=commuting is None or g in commuting
                    key=(r,g) if commutes else (r,g,w)
                    if key in seen:
                        u,v=seen[key]
                        _,z=find(u)
                        # Images of two slots in one orbit retain their offset.
                        changed |= merge(y,v,w-z)
                    else:
                        seen[key]=(x,y)
            for group in distinct:
                if len({find(x) for x in group})!=len(group):
                    return 'distinct slots merged'
        return 'open'
    except ValueError as error:
        return str(error)


def single_orbit(data,m):
    # On a single orbit of length m, every commuting row is a translation.
    import z3
    texts,rows,letters=data
    heads={a:z3.Int(f'h{i}') for i,a in enumerate(letters)}
    shifts={a:z3.Int(f'd{i}') for i,a in enumerate(sorted(set(''.join(texts))))}
    s=z3.Solver();s.set(timeout=1500)
    for var in [*heads.values(),*shifts.values()]:
        s.add(var>=0,var<m)
    s.add(shifts[' ']==1,z3.Distinct(*heads.values()),heads[letters[0]]==0)
    for text,row in zip(texts,rows):
        phase=0;origins={}
        for a,card in zip(text,row):
            if a in heads:
                val=(heads[a]-phase)%m
                if card in origins:
                    s.add(origins[card]==val)
                else:
                    origins[card]=val
            phase=phase+shifts[a]
        s.add(z3.Distinct(*origins.values()))
    return str(s.check())


def assess(texts,rows,size):
    g=graph(texts,rows)
    out={}
    for m in range(1,size+1):
        capacity=(size//m)*m
        if max(map(len,g[3]))>capacity:
            status='capacity'
        else:
            status=fold(g,m)
            if status=='open' and size//m==1:
                status=single_orbit((texts,rows,g[-1]),m)
        out[m]=status
    return dict(letters=g[-1],counts=list(map(len,g[3])),cycles=out)


def sufficient(texts,rows):
    # Over integers, a nonzero cycle discrepancy is ignored. Every remaining
    # merge gives an exact power relation for a permutation of any order.
    def fails(chars):
        return fold(graph(texts,rows,chars),None,chars)=='distinct slots merged'
    chars=set(''.join(texts))-{' '}
    if not fails(chars):
        return None
    for c in sorted(chars):
        if fails(chars-{c}):
            chars.remove(c)
    return sorted(chars)


def run():
    source=Path(__file__).with_name('hermetic_charts.py')
    corpus=ROOT/'data/corpus.json'
    q=next(n.value.value for n in ast.parse(source.read_text()).body
           if isinstance(n,ast.Assign) and n.targets[0].id=='WAITE')
    d=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    texts=[q.replace(' ',''),q]
    rows=[d['E1'][32:99],d['E2'][37:118]]
    rng=random.Random(1415)
    for m in (1,2,3,5,7,13):
        for count in (1,3):
            size=m*count
            # Physical permutations on (orbit,phase) that commute with +1.
            letters='ab '[:min(3,size)]
            shuffles={}
            for c in letters:
                perm=rng.sample(range(count),count)
                shifts=[rng.randrange(m) for _ in perm]
                shuffles[c]=[perm[i]*m+(j+shifts[i])%m for i in range(count) for j in range(m)]
            shuffles[' ']=[i*m+(j+1)%m for i in range(count) for j in range(m)]
            t=[''.join(rng.choices(letters,k=36)) for _ in range(2)]
            rr=[]
            for text in t:
                deck=rng.sample(range(size),size);r=[]
                for c in text:
                    r.append(deck[letters.index(c)])
                    nxt=deck.copy()
                    for i,j in enumerate(shuffles[c]):
                        nxt[j]=deck[i]
                    deck=nxt
                rr.append(r)
            assert fold(graph(t,rr),m)=='open'
    for _ in range(12):
        size=15
        shuffles={' ': [(i//5)*5+(i+1)%5 for i in range(size)],
                  'a': [(i+5)%size for i in range(size)],
                  'b': rng.sample(range(size),size)}
        texts_plant=[''.join(rng.choices(' ab',k=45)) for _ in range(2)]
        outputs=[]
        for text in texts_plant:
            deck=rng.sample(range(size),size);out=[]
            for c in text:
                out.append(deck[' ab'.index(c)])
                nxt=deck.copy()
                for i,j in enumerate(shuffles[c]):
                    nxt[j]=deck[i]
                deck=nxt
            outputs.append(out)
        assert fold(graph(texts_plant,outputs,{'a'}),None,{'a'})=='open'
    return dict(coords='E1 raw32:99 E2 raw37:118; retrospective',plants=12,
                mixed_commutation_plants=12,
                sufficient_commutations=sufficient(texts,rows),
                separately=[sufficient([t],[r]) for t,r in zip(texts,rows)],
                target=assess(texts,rows,83),rotated=assess(texts,[rows[0],rows[1][1:]+rows[1][:1]],83),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))})


if __name__=='__main__':
    r=run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
    for name in ('target','rotated'):
        print(name,{s:[m for m,x in r[name]['cycles'].items() if x==s] for s in set(r[name]['cycles'].values())})
