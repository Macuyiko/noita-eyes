"""Embed two partial bijections in an alternating union of prescribed cycles."""
from collections import Counter
import hashlib,itertools,json,random
from pathlib import Path
import four_copy_bridge_distance as bridge
import seeded_passage_free_completion as base

def shape(perm):
    seen=set()
    ls=[]
    for i in range(len(perm)):
        if i not in seen:
            j=i
            n=0
            while j not in seen:
                seen.add(j)
                n+=1
                j=perm[j]
            ls.append(n)
    return tuple(sorted(ls))

def paths(n,maps):
    adj={}
    for j,m in enumerate(maps):
        for x,y in m.items():
            a,b=(0,x),(1,y)
            adj.setdefault(a,[]).append((j,b))
            adj.setdefault(b,[]).append((j,a))
    todo=set(adj)
    groups=[]
    while todo:
        head=min(todo,key=lambda x:(len(adj[x]),x))
        seq=[head]
        colors=[]
        while True:
            todo.discard(seq[-1])
            opts=[(j,v) for j,v in adj[seq[-1]] if not colors or colors[-1]!=j]
            if not opts:break
            j,v=opts[0]
            colors.append(j)
            if v==head:break
            seq.append(v)
        groups.append((seq,colors))
    return sorted(groups,key=lambda g:-len(g[1]))

def embed(n,groups,ls):
    # Ring coordinates: F links L_i to R_i, G links L_i to R_next(i).
    perm=[]
    for length in ls:
        start=len(perm)
        perm.extend(start+(i+1)%length for i in range(length))
    inv=sorted(range(n),key=perm.__getitem__)
    heavy=[g for g in groups if len(g[1])>1]
    light=[g for g in groups if len(g[1])==1]
    # When true, ANY heavy placement can be greedily completed: each occupied
    # vertex forbids at most one edge of either color.
    easy=n-sum(len(v) for v,_ in heavy)-2*len(light)>=0
    work=heavy if easy else groups
    def opts(g):
        seq,colors=g
        out=[]
        for i in range(n):
            pos=[i]
            for t,j in enumerate(colors):
                nxt=(perm if seq[t][0]==0 else inv)[pos[-1]] if j else pos[-1]
                pos.append(nxt)
            if len(colors)==len(seq):
                if pos.pop()!=i:continue
            bits=[1<<(v[0]*n+x) for v,x in zip(seq,pos)]
            if len(set(bits))==len(bits):out.append((sum(bits),pos))
        return out
    # Deduplicate choices with equivalent occupied coordinates.
    options=[list({m:(m,p) for m,p in opts(g)}.values()) for g in work]
    dead=set()
    def place(i,used):
        if i==len(work):return []
        if (i,used) in dead:return None
        for mask,pos in options[i]:
            if mask&used:continue
            tail=place(i+1,used|mask)
            if tail is not None:return [pos]+tail
        dead.add((i,used))
        return None
    positions=place(0,0)
    if positions is None:return None
    chart=[{},{}]
    used=0
    for (seq,_),pos in zip(work,positions):
        for (s,k),v in zip(seq,pos):
            chart[s][k]=v
            used|=1<<(s*n+v)
    if easy:
        for g in light:
            mask,pos=next(pair for pair in opts(g) if not pair[0]&used)
            used|=mask
            for (s,k),v in zip(g[0],pos):chart[s][k]=v
    for m in chart:
        unused=iter(sorted(set(range(n))-set(m.values())))
        for i in range(n):
            if i not in m:m[i]=next(unused)
    rev={v:k for k,v in chart[1].items()}
    result=[{i:rev[q[chart[0][i]]] for i in range(n)} for q in (list(range(n)),perm)]
    for seq,colors in groups:
        for j,c in enumerate(colors):
            a,b=seq[j],seq[(j+1)%len(seq)]
            if a[0]:a,b=b,a
            assert result[c][a[1]]==b[1]
    assert tuple(sorted(map(len,bridge.distance(*result)[2])))==tuple(sorted(ls))
    return [list(m.values()) for m in result]

def parts(s,lo=2):
    if s==0:yield ()
    for i in range(lo,s+1):
        for tail in parts(s-i,i):yield (i,)+tail

def main():
    rp=random.Random(2052)
    for it in range(24):
        n=5
        maps=[]
        for j in range(2):
            p=rp.sample(range(n),n)
            maps.append({i:p[i] for i in rp.sample(range(n),rp.randrange(n+1))})
        perms=[[dict(enumerate(p)) for p in itertools.permutations(range(n)) if all(p[i]==v for i,v in m.items())] for m in maps]
        seen={tuple(sorted(map(len,bridge.distance(f,g)[2]))) for f,g in itertools.product(*perms)}
        gs=paths(n,maps)
        for t in range(n+1):
            for part in parts(t):
                ls=(1,)*(n-t)+part
                assert (embed(n,gs,ls) is not None)==(ls in seen)
    data=json.loads(base.SRC.read_bytes())['full']
    maps=[dict(zip(data['W1'][a:a+25],data['E2'][b:b+25])) for a,b in [(32,37),(62,72)]]
    gs=paths(83,maps)
    assert Counter(len(colors) for _,colors in gs)=={1:25,2:6,3:1}
    assert all(len(seq)==len(colors)+1 for seq,colors in gs)
    high_support_proof=(
        'A relative cycle of length l>=2 is a ring of 2l alternating vertices. '
        'It supplies floor(l/2) disjoint four-vertex arcs. Their total is at least '
        'ceil(support/3), hence >=7 for support>=19. Give one arc to each of the '
        'seven paths longer than one edge. Set the phase of the first ring so the '
        'unique three-edge path fits its arc (start side determines edge color '
        'when traversed in the appropriate direction). Each other arc contains '
        'both choices of middle side for a two-edge path. The longer paths occupy '
        '22 vertices. Add the 25 one-edge paths greedily: at step k=0..24 at most '
        '22+2k of the 83 edges of the requested color are blocked. Complete the '
        'two unused vertex labelings independently. Thus every such type fits.')
    cache={}
    def test(ls):
        if ls not in cache:cache[ls]=embed(83,gs,ls)
        return cache[ls] is not None
    low={}
    for t in range(19):
        low[t]={str(p):test((1,)*(83-t)+p) for p in parts(t)}
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    def word(n):
        q=list(range(83))
        for _ in range(n):
            p=rp.choice(rows)
            q=[p[x] for x in q]
        return q
    def relative():
        a,b=word(5),word(10)
        inv=sorted(range(83),key=a.__getitem__)
        return shape([b[inv[x]] for x in range(83)])
    stats={}
    for name in ('bridges','random'):
        counts=Counter(relative() if name=='bridges' else shape(rp.sample(range(83),83)) for _ in range(512))
        stats[name]=dict(distinct=len(counts),passing=sum(v for k,v in counts.items() if test(k)))
    print('failures by support',{s:sum(not v for v in m.values()) for s,m in low.items()})
    print(stats)
    print({t:[p for p,v in opts.items() if v] for t,opts in low.items() if 10<=t<=12})
    print('involutions',[s for s in range(0,17,2) if low[s].get(str((2,)*(s//2)))])
    print('single',[s for s in range(2,17) if low[s].get(str((s,)))])
    files=[base.SRC,base.SYNC,Path(__file__),Path(bridge.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(low_support=low,samples=stats,high_support_proof=high_support_proof,
      examples={str(s):cache[(1,)*(83-sum(s))+s] for s in [(11,),(2,)*7] if (1,)*(83-sum(s))+s in cache},
      scope='N2051 full 25-cell relative maps only, raw W1/E2 coordinates; cycle types 0..18 moved positions exhaustive; independent random class-word draws not pinned to ciphertext. Previously exposed.',
      hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()


