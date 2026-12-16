"""Common label-chart transport of two sparse fork cycles, exhaustive binary histories."""
from pathlib import Path
import hashlib
import itertools
import json

import numpy as np
from numba import njit
from header_class_one_fork import partials
from crib_seed_unknown_classes import rows_for


def templates(m,other,first):
    arcs={x:y for x,y in m.items() if x!=y}
    paths=[]
    for x in sorted(set(arcs)-set(arcs.values())):
        path=[x]
        while path[-1] in arcs:path.append(arcs[path[-1]])
        paths.append(path)
    paths.sort(key=lambda p:(52 not in p,-len(p)))
    table={}
    constrained={x for x,y in other.items() if x!=y} | {y for x,y in other.items() if x!=y}
    fixed={x for x,y in other.items() if x==y}
    def place(i,cells):
        if i==len(paths):
            if first:
                free=[j for j,x in enumerate(cells) if x is None]
            else:
                free=[j for j,x in enumerate(cells) if x!=52 and x not in fixed]
            mask=1
            for j in free:mask|=1<<j
            sub=mask
            while sub:
                if sub&1:table.setdefault(sub,tuple(cells))
                sub=(sub-1)&mask
            return
        path=paths[i]
        for s in ([(-path.index(52))%16] if i==0 else range(16)):
            pos=[(s+j)%16 for j in range(len(path))]
            if any(cells[j] is not None for j in pos):continue
            for j,x in zip(pos,path):cells[j]=x
            place(i+1,cells)
            for j in pos:cells[j]=None
    assert (set(arcs)|set(arcs.values())) & constrained == {52}
    place(0,[None]*16)
    return table


def flags(table):
    out=np.zeros(65536,np.uint8)
    for mask in table:
        out[mask]=1
        rev=sum(((mask>>((-i)%16))&1)<<i for i in range(16))
        out[rev]=1
    return out


@njit
def inspect_word(cycle,pa,qa):
    inv=np.full(16,-1)
    for j in range(16):
        if cycle[j]<16:inv[cycle[j]]=j
    for anchor in range(16):
        b=inv[anchor]
        if b<0:continue
        ma=0;mb=0
        for j in range(16):
            if inv[(anchor+j)%16]>=0:ma|=1<<j
            if cycle[(b+j)%16]<16:mb|=1<<j
        if pa[ma] and qa[mb]:return anchor
    return -1


@njit
def scan(rows,depth,pa,qa):
    stack=np.empty((depth+1,16),np.int64)
    stack[0]=np.arange(16)
    tally=np.zeros(2,np.int64);first=np.full(2,-1,np.int64)
    for w in range(1<<depth):
        # Extend a shared prefix of the reversed word (last update applied first).
        changed=depth if w==0 else 1
        if w:
            x=w
            while x%2==0:changed+=1;x//=2
        for i in range(depth-changed,depth):
            bit=(w>>(depth-1-i))&1
            for j in range(16):stack[i+1,j]=rows[bit,stack[i,j]]
        if inspect_word(stack[depth],pa,qa)>=0:
            initial=w&1;tally[initial]+=1
            if first[initial]<0:first[initial]=w
    return tally,first


def certificate(cyc,p,q,ta,tb):
    for anchor in set(range(16))&set(cyc):
        for da,db in itertools.product((1,-1),repeat=2):
            a=[(anchor+da*j)%16 for j in range(16)]
            b=[cyc[(cyc.index(anchor)+db*j)%16] for j in range(16)]
            ma=sum((x in b)<<j for j,x in enumerate(a));mb=sum((x in a)<<j for j,x in enumerate(b))
            if ma not in ta or mb not in tb:continue
            root={x:l for x,l in zip(a,ta[ma]) if l is not None}
            for x,l in zip(b,tb[mb]):
                assert x not in root or root[x]==l
                root[x]=l
            fixed={x for x,y in p.items() if x==y}
            for x in a:
                if x not in root:root[x]=min(set(range(83))-set(root.values())-fixed)
            for x in range(83):
                if x not in root:root[x]=min(set(range(83))-set(root.values()))
            assert len(set(root.values()))==83
            for slots,m in ((a,p),(b,q)):
                rel=list(range(83))
                for x,y in zip(slots,slots[1:]+slots[:1]):rel[root[x]]=root[y]
                assert all(rel[x]==y for x,y in m.items())
            return dict(anchor=anchor,directions=[da,db],root=[root[i] for i in range(83)])
    raise AssertionError('missing chart')


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';r=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,r.values()))==1036
    left=list(partials(r['E1'],r['W1'],range(1,50),2,range(1,25)))
    right=list(partials(r['E4'],r['E5'],range(22,43),1,[]))
    tables=[]
    for l,v in itertools.product(left,right):
        p,q=l[1],v[1];ta=templates(p,q,True);tb=templates(q,p,False)
        tables.append((p,q,ta,tb))
    p,q,ta,tb=tables[0]
    assert all(set(a)==set(ta) and set(b)==set(tb) for _,_,a,b in tables)
    pa,qa=flags(ta),flags(tb)
    assert inspect_word(np.arange(16,32),pa,qa)<0 and inspect_word(np.arange(16),pa,qa)<0
    results=[]
    for seed in [None,*range(1602763853,1602763857)]:
        base=np.roll(np.arange(83),-1) if seed is None else np.array(rows_for(seed)[0])
        delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
        moves=np.array([base,delta[base]])
        tally,first=scan(moves,21,pa,qa)
        witnesses=[]
        for w in first:
            if w<0:continue
            tape=[(int(w)>>i)&1 for i in range(21)]
            u=np.arange(83)
            for bit in tape:u=u[moves[bit]]
            witnesses.append(dict(tape=tape,chart=certificate(u[:16].tolist(),p,q,ta,tb)))
        # Direct chronological product for every word on a smaller horizon.
        short,_=scan(moves,8,pa,qa);counts=[0,0]
        for word in itertools.product(range(2),repeat=8):
            u=np.arange(83)
            for bit in word:u=u[moves[bit]]
            if inspect_word(u[:16],pa,qa)>=0:counts[word[0]]+=1
        assert counts==short.tolist()
        constant=[]
        for bit in (0,1):
            u=np.arange(83)
            for _ in range(21):u=u[moves[bit]]
            anchor=inspect_word(u[:16],pa,qa)
            constant.append(None if anchor<0 else certificate(u[:16].tolist(),p,q,ta,tb))
        print(seed,tally.tolist(),'constant',[v is not None for v in constant],flush=True)
        results.append(dict(seed=seed,count=tally.tolist(),constant=constant,witnesses=witnesses,key_sha256=hashlib.sha256(moves.astype('uint8').tobytes()).hexdigest()))
    files=[Path(__file__),corpus,here/'header_class_one_fork.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('fork_cycle_transport.json').write_text(json.dumps(dict(results=results,anchors=[len(ta),len(tb)],
        coordinates='N1635 hard openings E1/W1 raw1:50 and E4/E5 raw1:43; pre-fork raw0:21. Retrospective.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

