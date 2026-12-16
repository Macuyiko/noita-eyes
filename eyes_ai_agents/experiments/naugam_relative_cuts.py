"""Root-independent necessary read-window and common-prefix tests for panel cuts."""
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import json
import random

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching


def rotate(x,d,n):
    d%=n
    return ((x<<d)|(x>>(n-d)))&((1<<n)-1)


def trie(rows):
    tree={}
    for i,row in enumerate(rows):
        node=tree
        for c in row:
            ids,node=node.setdefault(c,([],{}))
            ids.append(i)
    return tree


def step(c,child,h,n,d,s):
    # Bit x denotes the tracked card's position on the uncut deck before reading.
    full=(1<<n)-1
    passive=rotate(h,d,n)
    ordinary=full
    if h.bit_count()<3:
        ordinary=sum(1<<x for x in range(n) if h & ~(1<<x | 1<<((x-d)%n)))
    result=[(rotate(v,-s,n)&ordinary)|(rotate(v,d-s,n)&passive) for v in child]
    result[c]=rotate(child[c],-d-s,n)&h
    return result


def domains(tree,cuts,n,d,s,k):
    full=(1<<n)-1
    windows=[rotate((1<<k)-1,-a,n) for a in cuts]
    def visit(node):
        out=[full]*n
        for c,(ids,child) in node.items():
            h=full
            for i in ids:
                h &= windows[i]
            if not h:
                return [0]*n
            branch=step(c,visit(child),h,n,d,s)
            out=[x&y for x,y in zip(out,branch)]
            if not all(out):
                return [0]*n
        return out
    return visit(tree)


def match(ds,n):
    if not all(ds):
        return False
    block=(n+7)//8
    arr=np.frombuffer(b''.join(x.to_bytes(block,'little') for x in ds),dtype=np.uint8).reshape(n,block)
    graph=csr_matrix(np.unpackbits(arr,axis=1,bitorder='little')[:,:n])
    return bool((maximum_bipartite_matching(graph,perm_type='column')>=0).all())


def pairs(rows,n,d,s,k):
    # Cache long suffixes once. For the common prefix step together with intersected windows.
    result={}
    for i,j in combinations(range(len(rows)),2):
        a,b=rows[i],rows[j]
        l=next((x for x,(c,v) in enumerate(zip(a,b)) if c!=v),min(len(a),len(b)))
        h=(1<<k)-1
        def suffix(row):
            ds=[(1<<n)-1]*n
            for c in reversed(row[l:]):
                ds=step(c,ds,h,n,d,s)
            return ds
        left,right=suffix(a),suffix(b)
        allowed=[]
        for delta in range(n):
            common=h & rotate(h,-delta,n)
            if not common and l:
                continue
            ds=[x&rotate(y,-delta,n) for x,y in zip(left,right)]
            for c in reversed(a[:l]):
                if not all(ds):
                    break
                ds=step(c,ds,common,n,d,s)
            if match(ds,n):
                allowed.append(delta)
        result[i,j]=allowed
    return result


def plant(template,cuts,n,d,s,k,rng):
    tree=trie(template)
    deck=rng.sample(range(n),n)
    rows=[[] for _ in template]
    def visit(node,state):
        used=set()
        for _,(ids,child) in node.items():
            possible=[h for h in range(n) if h not in used and all((h+cuts[i])%n<k for i in ids)]
            h=rng.choice(possible)
            used.add(h)
            for i in ids:
                rows[i].append(state[h])
            nxt=state.copy()
            j=(h+d)%n
            nxt[h],nxt[j]=nxt[j],nxt[h]
            visit(child,nxt[-s:]+nxt[:-s])
    visit(tree,deck)
    return rows,deck


if __name__=='__main__':
    rng=random.Random(1967001)
    for _ in range(25):
        n=5
        rows=[[rng.randrange(n) for _ in range(5)] for _ in range(2)]
        got=pairs(rows,n,1,1,2)[0,1]
        for delta in range(n):
            ds=domains(trie(rows),[0,delta],n,1,1,2)
            assert match(ds,n)==(delta in got)
            for key in permutations(range(n)):
                for row,cut in zip(rows,[0,delta]):
                    deck=list(key)
                    for c in row:
                        h=deck.index(c)
                        if (h+cut)%n>=2:
                            break
                        j=(h+1)%n
                        deck[h],deck[j]=deck[j],deck[h]
                        deck=deck[-1:]+deck[:-1]
                    else:
                        continue
                    break
                else:
                    assert all(ds[c] & (1<<key.index(c)) for c in range(n)) and delta in got
    src=Path(__file__).resolve().parents[1]/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    names=list(full)
    rows=[full[n][1:] for n in names]
    cuts=list(range(9))
    control,key=plant(rows,cuts,83,33,8,41,rng)
    positive=domains(trie(control),cuts,83,33,8,41)
    assert all(positive[c] & (1<<key.index(c)) for c in range(83))
    pospairs=pairs(control,83,33,8,41)
    assert all((cuts[j]-cuts[i])%83 in v for (i,j),v in pospairs.items())
    allowed=pairs(rows,83,33,8,41)
    tree=trie(rows)
    schedules={}
    for label,seq in [('ordinal',list(range(9))),('header',[full[n][0] for n in names])]:
        survived=[]
        pairpass=[]
        for slope in range(83):
            phases=[slope*(x-seq[0])%83 for x in seq]
            if all((phases[j]-phases[i])%83 in v for (i,j),v in allowed.items()):
                pairpass.append(slope)
                if match(domains(tree,phases,83,33,8,41),83):
                    survived.append(slope)
        schedules[label]=dict(pairpass=pairpass,globalpass=survived)
    print(schedules)
    print(sorted((len(v),names[i],names[j]) for (i,j),v in allowed.items())[:8])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(schedules=schedules,
        allowed={names[i]+'/'+names[j]:v for (i,j),v in allowed.items()},
        controls=dict(seed=1967001,cuts=cuts,root_hash=sha256(bytes(key)).hexdigest()),
        coordinates='All raw[1,end), common unknown 83-card circle, per-panel slot shifts, D33 S8 K41. No PT equalities. Necessary test; previously exposed.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))}),indent=1))
