"""Common-root completion with tied heads and fixed training class words."""
import hashlib
import json
from pathlib import Path
import random

import seeded_passage_free_completion as base


def components(dom, links):
    n=len(dom)
    edges=[[] for _ in dom]
    for a,b,perm in links:
        inv=sorted(range(n),key=perm.__getitem__)
        edges[a].append((b,perm))
        edges[b].append((a,inv))
    groups=[]
    pending=set(range(n))
    while pending:
        start=min(pending)
        members={start}
        todo=[start]
        while todo:
            for dest,_ in edges[todo.pop()]:
                if dest not in members:
                    members.add(dest)
                    todo.append(dest)
        pending-=members
        opts=[]
        for x in range(n):
            put={start:x}
            todo=[start]
            valid=True
            while todo and valid:
                c=todo.pop()
                if not dom[c]>>put[c]&1:
                    valid=False
                    break
                for dest,perm in edges[c]:
                    v=perm[put[c]]
                    if dest in put and put[dest]!=v:
                        valid=False
                        break
                    if dest not in put:
                        put[dest]=v
                        todo.append(dest)
            if valid and len(set(put.values()))==len(put):
                opts.append((sum(1<<v for v in put.values()),put))
        groups.append(opts)
    return groups


def solve(groups,seqs,rows,cls,cap):
    nodes=0
    n=len(cls)
    def tick():
        nonlocal nodes
        nodes+=1
        if nodes>cap:
            raise TimeoutError
    def pack(gs,used,put):
        tick()
        multis=[i for i,g in enumerate(gs) if len(g[0][1])>1]
        if multis:
            i=min(multis,key=lambda i:len(gs[i]))
            for bits,p in gs[i]:
                tail=[[o for o in g if not o[0]&bits] for k,g in enumerate(gs) if k!=i]
                if all(tail):
                    r=pack(tail,used|bits,put|p)
                    if r is not None:return r
            return None
        dom=[1<<put[c] if c in put else 0 for c in range(n)]
        for g in gs:
            c=next(iter(g[0][1]))
            dom[c]=sum(bits for bits,_ in g)
        d=[(1<<n)-1]*n
        m=list(range(n))
        for c in sorted(range(n),key=lambda c:dom[c].bit_count()):
            upd=base.narrowed(d,m,c,dom[c])
            if upd is None:return None
            d,m=upd
        return m
    if not all(groups):return 'no',nodes,None
    index={c:i for i,g in enumerate(groups) for c in g[0][1]}
    def walk(gs,states):
        tick()
        if not states:return pack(gs,0,{})
        best=None
        for seq,perm in states:
            c=seq[0]
            options={}
            for opt in gs[index[c]]:
                j=cls[perm[opt[1][c]]]
                if j>=0:options.setdefault(j,[]).append(opt)
            if not options:return None
            if best is None or len(options)<best[0]:best=len(options),seq,perm,options
        _,seq,perm,opts=best
        c=seq[0]
        for j,g in opts.items():
            nxt=tuple(rows[j][h] for h in perm)
            states2=[]
            for s,q in states:
                if s[0]==c and q==perm:
                    if len(s)>1:states2.append((s[1:],nxt))
                else:states2.append((s,q))
            gs2=gs.copy()
            gs2[index[c]]=g
            if len(g)<len(gs[index[c]]):
                forced=g[0][0]
                for mask,_ in g[1:]:forced &= mask
                if forced:
                    gs2=[opts2 if idx==index[c] else [o for o in opts2 if not o[0]&forced]
                         for idx,opts2 in enumerate(gs2)]
                    if not all(gs2):continue
            r=walk(gs2,states2)
            if r is not None:return r
        return None
    try:
        r=walk(groups,[(s,tuple(range(n))) for s in seqs])
        return ('yes' if r is not None else 'no'),nodes,r
    except TimeoutError:return 'unknown',nodes,None


def main():
    data=json.loads(base.SRC.read_bytes())['full']
    w=json.loads(base.SYNC.read_bytes())['witness']
    deck=json.loads(base.H5.read_bytes())['results']['27']['full']
    rng=base.rng(int(w['seed']))
    rows=[base.shuffled(83,rng) for _ in range(3)]
    cls=w['classes']
    ends={'E1':50,'W1':57,'E2':62}
    dom,root,reads=base.train(data,deck,ends,rows,cls,'classes')
    def state(k,i):
        perm=list(range(83))
        for h in reads[k][:i-1]:perm=[rows[cls[h]][v] for v in perm]
        return perm
    a=state('W1',30)
    b=state('E2',35)
    inv=sorted(range(83),key=b.__getitem__)
    mapping=[inv[x] for x in a]
    links=[(c,d,mapping) for c,d in zip(data['W1'][30:57],data['E2'][35:62])]
    groups=components(dom,links)
    assert all(any(all(root[c]==v for c,v in p.items()) for _,p in g) for g in groups)
    other=[k for k in data if k not in ends]
    def run(target):
        results=[]
        for width in range(1,31):
            seqs=[tuple(target[k][:width]) for k in other]
            status,nodes,r=solve(groups,seqs,rows,cls,50000)
            results.append(dict(width=width,status=status,nodes=nodes,root=r))
            if r is None:break
            for seq in seqs:
                assert base.encrypt(base.replay(seq,r,rows,cls),r,rows,cls)==list(seq)
            recovered={k:base.replay(data[k][1:end],r,rows,cls) for k,end in ends.items()}
            assert all([cls[h] for h in recovered[k]]==[cls[h] for h in reads[k]] for k in ends)
            assert recovered['W1'][29:56]==recovered['E2'][34:61]
        return results
    # Positive control with identical cross-panel prefix sharing and a known valid deck.
    pr=random.Random(2043)
    cache={}
    planted={}
    for k in other:
        heads=[]
        for i in range(1,31):
            prefix=tuple(data[k][1:i+1])
            if prefix not in cache:cache[prefix]=pr.choice([h for h in range(83) if cls[h]>=0])
            heads.append(cache[prefix])
        planted[k]=base.encrypt(heads,root,rows,cls)
    result={k:run(t) for k,t in [('plant',planted),('target',{k:data[k][1:] for k in other})]}
    for k,rs in result.items():print(k,[(r['width'],r['status'],r['nodes']) for r in rs[-2:]],flush=True)
    result['coordinates']='Raw zero-based including header, start=1. All panels exposed. Fixed N1394 training classes and H5 head equalities.'
    result['hashes']={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in (base.SRC,base.SYNC,base.H5,Path(base.__file__),Path(__file__),base.HERE/'pair_seed_calendar.py')}
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
if __name__=='__main__':main()

