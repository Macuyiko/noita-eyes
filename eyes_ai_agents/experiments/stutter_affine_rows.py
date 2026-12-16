"""Exhaust affine two-class shuffles up to common affine slot relabeling."""
import hashlib
import json
import random
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
P = 83

def forms(p):
    for a in range(1,p):
        for b in range(1,p):
            if a != 1:
                for v in (0,1):
                    yield a,0,b,v
            elif b != 1:
                for u in (0,1):
                    yield a,u,b,0
            else:
                yield 1,0,1,0
                yield 1,0,1,1
                for v in range(p):
                    yield 1,1,1,v

def graph(words,rows,group,p):
    letters = sorted(set(''.join(words)))
    kinds = [0]*len(letters)
    nodes = [('head',c) for c in letters]
    edges = defaultdict(list)
    tape = []
    for panel,(word,row) in enumerate(zip(words,rows)):
        assert len(word)==len(row)
        for t,(letter,card) in enumerate(zip(word,row)):
            name = (panel,card)
            if name not in nodes:
                nodes.append(name)
                kinds.append(panel+1)
            u,v = nodes.index(name),letters.index(letter)
            time = len(tape)
            tape.append((int(t==0),group[letter]))
            edges[u].append((u,v,time,1))
            edges[v].append((v,u,time,0))
    components = []
    visited = set()
    for start in range(len(nodes)):
        if start in visited:
            continue
        visited.add(start)
        q = deque([start])
        tree,cycles = [],[]
        while q:
            u = q.popleft()
            for edge in edges[u]:
                _,v,t,d = edge
                if v not in visited:
                    visited.add(v)
                    q.append(v)
                    tree.append(edge)
                elif d:
                    cycles.append(edge)
        # Some tree edges occur again here; all other edges occur once.
        ids = np.array([start]+[edge[1] for edge in tree])
        components.append((ids,np.array(tree).reshape(-1,4),np.array(cycles,dtype=np.int64).reshape(-1,4)))
    components.sort(key=lambda c:-len(c[0]))
    return nodes,np.array(kinds),np.array(tape),components

@njit
def allowed(key,tape,kinds,ids,tree,cycles,inv,p):
    a,u,b,v = key
    m,h = 1,0
    M = np.empty(len(tape),np.int64)
    B = np.empty_like(M)
    for t in range(len(tape)):
        if tape[t,0]:
            m,h = 1,0
        M[t],B[t] = m,h
        s,j = (a,u) if tape[t,1]==0 else (b,v)
        m,h = s*m%p,(s*h+j)%p
    A = np.ones(len(kinds),np.int64)
    D = np.zeros(len(kinds),np.int64)
    for x,y,t,f in tree:
        if f:
            A[y],D[y] = M[t]*A[x]%p,(M[t]*D[x]+B[t])%p
        else:
            A[y],D[y] = inv[M[t]]*A[x]%p,inv[M[t]]*(D[x]-B[t])%p
    fixed = -1
    out = []
    for x,y,t,f in cycles:
        coeff = (A[y]-M[t]*A[x])%p
        rhs = (M[t]*D[x]+B[t]-D[y])%p
        if coeff:
            val = rhs*inv[coeff]%p
            if fixed>=0 and val!=fixed:
                return out
            fixed = val
        elif rhs:
            return out
    for z in range(p):
        if fixed>=0 and z!=fixed:
            continue
        seen = np.zeros((3,p),np.uint8)
        ok = True
        for n in ids:
            val = (A[n]*z+D[n])%p
            if seen[kinds[n],val]:
                ok = False
                break
            seen[kinds[n],val] = 1
        if ok:
            out.append((A[ids]*z+D[ids])%p)
    return out

@njit
def screen(keys,tape,kinds,ids,tree,cycles,inv,p):
    survivors = []
    for i in range(len(keys)):
        if len(allowed(keys[i],tape,kinds,ids,tree,cycles,inv,p)):
            survivors.append(i)
    return survivors

def solve(words,rows,group,keys,p):
    nodes,kinds,tape,comps = graph(words,rows,group,p)
    inv = np.array([0]+[pow(i,-1,p) for i in range(1,p)])
    survivors = screen(keys,tape,kinds,*comps[0],inv,p)
    for i in survivors:
        opts = []
        for ids,tree,cycles in comps:
            opts.append([(list(zip(ids,vals)),{(kinds[n],v) for n,v in zip(ids,vals)})
                         for vals in allowed(keys[i],tape,kinds,ids,tree,cycles,inv,p)])
        opts.sort(key=len)
        def join(j,used):
            if j==len(opts):
                return []
            for assignments,slots in opts[j]:
                if used.isdisjoint(slots):
                    rest = join(j+1,used|slots)
                    if rest is not None:
                        return assignments+rest
            return None
        fit = join(0,set())
        if fit is not None:
            pos = {nodes[n]:int(v) for n,v in fit}
            a,u,b,v = map(int,keys[i])
            roots = []
            for panel,(word,row) in enumerate(zip(words,rows)):
                root = [None]*p
                for card in set(row):
                    root[pos[panel,card]] = card
                spare = iter(sorted(set(range(p))-set(row)))
                deck = [next(spare) if c is None else c for c in root]
                roots.append(deck)
                for letter,card in zip(word,row):
                    assert deck[pos['head',letter]]==card
                    s,j = (a,u) if group[letter]==0 else (b,v)
                    after = deck.copy()
                    for x,c in enumerate(deck):
                        after[(s*x+j)%p] = c
                    deck = after
            return dict(moves=[a,u,b,v],roots=roots,heads={l:pos['head',l] for l in group}),len(survivors)
    return None,len(survivors)

def main():
    src = HERE.parent/'data/corpus.json'
    prior = HERE/'stutter_binary_groups.json'
    placements = HERE/'stutter_fixed_continuations.json'
    data = json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows = [data[k][1:] for k in ('E1','W1')]
    keys = np.array(list(forms(P)))
    rng = random.Random(1673)
    records,plants = [],[]
    cases = json.loads(placements.read_bytes())['records']
    paths = [src,prior,placements,Path(__file__)]
    for i,r in enumerate(json.loads(prior.read_bytes())['records']):
        if not isinstance(r['case'],int) or not isinstance(r['result'],dict):
            continue
        case = cases[r['case']]
        path = HERE/'english_grimm_source'/('en_'+case['profile']+'.txt')
        paths.append(path)
        text = path.read_text(encoding='utf-8').strip()
        offsets = case['positions'][1::2]
        if case['reverse']:
            offsets.reverse()
        words = [text[t-24:t-24+len(row)] for t,row in zip(offsets,rows)]
        group = r['result']
        # Physical control with identical texts, class tape and search space.
        a,u,b,v = ((1,9,1,17) if not plants else
                   (1,9,11,7) if len(plants)==1 else
                   (rng.randrange(1,P),rng.randrange(P),rng.randrange(1,P),rng.randrange(P)))
        heads = dict(zip(sorted(group),rng.sample(range(P),len(group))))
        generated,roots = [],[]
        for word in words:
            deck = rng.sample(range(P),P)
            roots.append(deck)
            row = []
            for c in word:
                row.append(deck[heads[c]])
                s,j = (a,u) if group[c]==0 else (b,v)
                after = deck.copy()
                for x,card in enumerate(deck):
                    after[(s*x+j)%P] = card
                deck = after
            generated.append(row)
        witness,_ = solve(words,generated,group,keys,P)
        assert witness is not None
        plants.append(dict(moves=[a,u,b,v],roots=roots,heads=heads,recovered=witness))
        witness,n = solve(words,rows,group,keys,P)
        record = dict(case=r['case'],witness=witness,component_survivors=n)
        if r['prefix_fit']['full_pass']:
            prefix = {c:r['prefix_fit']['result'].get(c,0) for c in group}
            pw,pn = solve(words,rows,prefix,keys,P)
            record['frozen_prefix'] = dict(witness=pw,component_survivors=pn,same_split=prefix==group)
        records.append(record)
    out = dict(records=records,plants=plants,normal_forms=len(keys),physical_pairs=(P*(P-1))**2,
               scope='Independent roots; E1/W1 raw1:end; N1672 full-fit binary splits frozen; all exposed.',
               hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
               plant_keys_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(keys),len(records),sum(r['component_survivors'] for r in records),sum(r['witness'] is not None for r in records))
if __name__=='__main__':
    main()
