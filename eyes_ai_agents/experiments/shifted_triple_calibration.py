"""Calibration of shifted 3-eye collisions; no plaintext or cipher family assumed."""
import json,random
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

def measure(rows):
    by=defaultdict(set)
    for row in rows:
        for i in range(len(row)-2):by[tuple(row[i:i+3])].add(i)
    return sum(len(x)*(len(x)-1)//2 for x in by.values())

def block(rows,rng):
    # Independently rename labels in successive blocks common to all panels.
    # Reject new doubles at each join. Randomize origin so the joins vary.
    out=[[] for _ in rows];start=0;width=12;first=rng.randrange(1,width+1)
    while start<max(map(len,rows)):
        stop=start+(first if not start else width)
        while True:
            p=list(range(83));rng.shuffle(p)
            if not start or all(start>=len(row) or out[i][-1]!=p[row[start]] for i,row in enumerate(rows)):break
        for i,row in enumerate(rows):out[i].extend(p[x] for x in row[start:stop])
        start=stop
    return out

def euler(word,rng):
    # Wilson directed random tree toward the terminal vertex; choose edges by occurrence.
    if len(word)<2:return word.copy()
    outs=defaultdict(list)
    for a,b in zip(word,word[1:]):outs[a].append(b)
    tree={word[-1]};last={}
    for v in outs:
        if v in tree:continue
        x=v
        while x not in tree:
            last[x]=rng.choice(outs[x]);x=last[x]
        x=v
        while x not in tree:
            tree.add(x);x=last[x]
    for v,neighbors in outs.items():
        if v in last:neighbors.remove(last[v])
        rng.shuffle(neighbors)
        if v in last:neighbors.insert(0,last[v])
    seq=[word[0]]
    while outs[seq[-1]]:seq.append(outs[seq[-1]].pop())
    assert len(seq)==len(word) and seq[-1]==word[-1]
    return seq

def edge_bag(row):return Counter(zip(row,row[1:]))

def summary(hist):
    total=sum(hist.values())
    return dict(trials=total,zero=hist[0],mean=sum(k*v for k,v in hist.items())/total,hist=dict(sorted(hist.items())))

if __name__=="__main__":
    here=Path(__file__).parent;src=here.parent/'data/corpus.json'
    rows=[r[1:] for r in json.loads(src.read_bytes())['full'].values()]
    # Lock entire historically studied stutters in both principal pairs; other panels
    # retain all cells up to their last shared literal opening with any panel.
    locks=[]
    for i,r in enumerate(rows):
        lcp=max(next((j for j,(a,b) in enumerate(zip(r,s)) if a!=b),min(len(r),len(s))) for k,s in enumerate(rows) if k!=i)
        locks.append(max(lcp,{0:49,1:49,6:42,8:42}.get(i,0)))
    rng=random.Random(2018)
    tiny=Counter(tuple(euler([0,1,0,2,0,1,2],rng)) for _ in range(5000))
    def enum(x,left):
        if not sum(left.values()):return {(x,)}
        out=set()
        for (u,v),cnt in list(left.items()):
            if u!=x or cnt<=0:continue
            left[u,v]-=1;out.update((x,)+s for s in enum(v,left));left[u,v]+=1
        return out
    assert set(tiny)==enum(0,edge_bag([0,1,0,2,0,1,2]))
    assert measure(rows)==0
    results={}
    for mode in ('aligned_blocks','panel_bigrams'):
        hist=Counter();motion=[]
        for t in range(3000):
            if mode=='aligned_blocks':out=block(rows,rng)
            else:out=[r[:k-1]+euler(r[k-1:],rng) for r,k in zip(rows,locks)]
            if t<50:
                assert all(len(a)==len(b) and all(x!=y for x,y in zip(b,b[1:])) for a,b in zip(rows,out))
                if mode=='panel_bigrams':assert all(edge_bag(a)==edge_bag(b) and a[:k]==b[:k] for a,b,k in zip(rows,out,locks))
                else:
                    for col in range(max(map(len,rows))):
                        pairs=[(a[col],b[col]) for a,b in zip(rows,out) if col<len(a)]
                        assert len(set(pairs))==len({a for a,b in pairs})==len({b for a,b in pairs})
            hist[measure(out)]+=1
            motion.append(sum(a!=b for r,s in zip(rows,out) for a,b in zip(r,s)))
        results[mode]=dict(**summary(hist),median_changed=median(motion))
        print(mode,results[mode],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,locked_body_lengths=locks,coords='All nine raw1 bodies, count unordered distinct raw-offset pairs per triple; equal-offset duplicates collapsed. Previously observed zero. 3000 fixed-seed draws per control. Block width12 with random origin, retain equality within blocks and at aligned columns; collision-free joins. Independent directed Euler trails over per-panel suffixes retain endpoints and every ordered bigram. No source or mechanism likelihood claim.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))}),indent=1))
