"""Cycle constraints on the single W4 insertion from its two flanking partial maps."""
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent


def components(n,pre,post):
    edges={y:n+x for x,y in pre.items()} | {n+x:y for x,y in post.items()}
    assert len(set(edges.values()))==len(edges)
    unused=set(range(2*n))
    def walk(start):
        seq=[]
        x=start
        while x in unused:
            seq.append(x)
            unused.remove(x)
            if x not in edges:break
            x=edges[x]
        return seq
    paths=[walk(x) for x in sorted(unused-set(edges.values()))]
    cycles=[]
    while unused:cycles.append(walk(min(unused)))
    return paths,cycles


def check(n,pre,post,cycles):
    f,g={},{}
    for c in cycles:
        for x,y in zip(c,c[1:]+c[:1]):
            assert (x<n)!=(y<n)
            if x<n:f[y-n]=x
            else:g[x-n]=y
    assert len(f)==len(g)==len(set(f.values()))==len(set(g.values()))==n
    assert pre.items()<=f.items() and post.items()<=g.items()
    p={f[i]:g[i] for i in range(n)}
    moved=sum(x!=y for x,y in p.items())
    steps=n-len(cycles)
    return dict(pre=f,post=g,insertion=p,moved=moved,swaps=steps,cycle_lengths=sorted(len(c)//2 for c in cycles))


def minimum(n,pre,post):
    paths,closed=components(n,pre,post)
    even=[p for p in paths if len(p)%2==0]
    odd=[sorted((p for p in paths if len(p)%2 and (p[0]>=n)==side),key=len) for side in (False,True)]
    assert len(odd[0])==len(odd[1])
    # Each even path can close alone. Each odd path needs a partner from
    # the opposite side. Shortest-first pairs as many isolates as possible.
    return check(n,pre,post,closed+even+[a+b for a,b in zip(*odd)])


def controls():
    rng=random.Random(1615)
    receipts=[]
    for n in range(2,7):
        perms=list(permutations(range(n)))
        for _ in range(16):
            pre,post=[{i:v for i,v in enumerate(rng.choice(perms)) if rng.random()<0.65} for _ in range(2)]
            best=minimum(n,pre,post)
            # Enumerate candidate insertion permutations directly: the partial
            # pre-map and the inverse image of the post-map must join bijectively.
            scores=[]
            for p in perms:
                f=dict(pre)
                if any(f.setdefault(i,p.index(v))!=p.index(v) for i,v in post.items()):continue
                if len(f)!=len(set(f.values())):continue
                seen=set()
                cycles=0
                for x in range(n):
                    if x in seen:continue
                    cycles+=1
                    while x not in seen:
                        seen.add(x)
                        x=p[x]
                scores.append((sum(i!=v for i,v in enumerate(p)),n-cycles))
            assert best['moved']==min(a for a,b in scores) and best['swaps']==min(b for a,b in scores)
            receipts.append(hashlib.sha256(json.dumps([pre,post,scores]).encode()).hexdigest())
    return receipts


def order_three(n,pre,post):
    paths,closed=components(n,pre,post)
    assert not closed
    groups=[p for p in paths if len(p)>=4]
    threes=[[p for p in paths if len(p)==3 and (p[0]>=n)==side] for side in (False,True)]
    while all(threes):groups.append(threes[0].pop()+threes[1].pop())
    groups+=threes[0]+threes[1]
    singles=[[p for p in paths if len(p)==1 and (p[0]>=n)==side] for side in (False,True)]
    cycles=[p for p in paths if len(p)==2]
    for group in groups:
        seq=group.copy()
        while len(seq)<6:seq+=singles[int(seq[-1]<n)].pop()
        cycles.append(seq)
    assert len(singles[0])==len(singles[1])
    cycles += [a+b for a,b in zip(*singles)]
    return check(n,pre,post,cycles)


def main():
    audit=controls()
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    w,e=full['W4'],full['E5']
    pre=dict(zip(e[33:66],w[34:67]))
    post=dict(zip(e[66:99],w[68:101]))
    assert all(pre[x]==y for x,y in zip(e[33:66],w[34:67])) and all(post[x]==y for x,y in zip(e[66:99],w[68:101]))
    paths,closed=components(83,pre,post)
    low=minimum(83,pre,post)
    three=order_three(83,pre,post)
    forced=sorted(v for p in paths+closed if len(p)>2 for v in p if v<83)
    assert low['moved']==len(forced)==20 and three['moved']==27 and set(three['cycle_lengths'])=={1,3}
    out=dict(coordinates='zero-based header-inclusive W4[34:67), W4[68:101), E5[33:66), E5[66:99); insertion W4 raw67',paths=paths,closed=closed,forced_west_labels=forced,minimum=low,order_three=three,controls=audit,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(low['moved'],low['swaps'],Counter(low['cycle_lengths']),Counter(three['cycle_lengths']),forced)

if __name__=='__main__':
    main()
