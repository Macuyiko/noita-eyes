"""Universal no doubles under arbitrary permutations of seen labels."""
from fresh_clock import *
from functools import lru_cache
from math import comb
A=Path(__file__)
def sha(b):return hashlib.sha256(b).hexdigest()
def screen(rows,h):
    n=max(map(len,rows.values()))-h
    first=[{} for _ in range(n)]
    for k,row in rows.items():
        seen=set()
        for i,x in enumerate(row[h:]):
            if x not in seen:first[i][x]=k
            seen.add(x)
    overlaps={}
    for i,j in itertools.combinations(range(n),2):
        for x in sorted(first[i].keys() & first[j].keys()):
            overlaps[i,j]=(first[i][x],i+h,first[j][x],j+h,x)
            break
    out={}
    for p in range(1,n):
        for t in range(1,n):
            witnesses=[]
            for u in range(t):
                w=next((overlaps[u+k,t+k] for k in range(0,n-t,p) if (u+k,t+k) in overlaps),None)
                if w is None:break
                witnesses.append(w)
            if len(witnesses)==t:
                out[p]=witnesses
                break
    return out
def independent(rows,h,result):
    # For each separation, collect all residues of the first date of an overlap.
    times=defaultdict(set)
    for x in set(itertools.chain.from_iterable(rows.values())):
        at=sorted({r.index(x,h)-h for r in rows.values() if x in r[h:]})
        for i,j in itertools.combinations(at,2):times[j-i].add(i)
    n=max(map(len,rows.values()))-h
    for p in range(1,n):
        bad=set()
        for t in range(1,n):
            if all(any(i>=u and (i-u)%p==0 for i in times[t-u]) for u in range(t)):bad.add(t)
        assert min(bad,default=0)==len(result.get(p,[]))
    for p,ls in result.items():
        for u,(a,i,b,j,x) in enumerate(ls):
            assert rows[a].index(x,h)==i and rows[b].index(x,h)==j
            assert j-i==len(ls)-u and i>=u+h and (i-u-h)%p==0
def guard(w):
    return all(any(w[t].isdisjoint(w[u]) for u in range(t)) for t in range(1,len(w)))
def game(w):
    # After each opponent input, try every legal reassignment of the displays.
    @lru_cache(None)
    def play(t,chart,used,last):
        if t==len(w):return True
        for r in w[t]:
            y=chart[r]
            if y==last:return False
            now=used|{y}
            def options():
                for perm in itertools.permutations(sorted(now)):
                    pi=dict(zip(sorted(now),perm))
                    yield play(t+1,tuple(pi.get(x,x) for x in chart),now,y)
            if not any(options()):return False
        return True
    return play(0,tuple(range(4)),frozenset(),-1)
def plant(rng,h,p,rows):
    # Disjoint successive palettes throughout, with occasional consecutive
    # identical palettes protected by an earlier disjoint anchor.
    root=rng.sample(range(83),83)
    swaps=[]
    for j in range(p):
        a,b=rng.sample(range(37),37),rng.sample(range(37,83),46)
        swaps.append((a+b if j and rng.randrange(3)==0 else b+a))
    windows=[];deck=root
    for t in range(max(map(len,rows.values()))-h):
        windows.append(deck[:37])
        deck=[deck[i] for i in swaps[t%p]]
    if not guard(list(map(set,windows))):return None
    fake={}
    for k,row in rows.items():
        chart=list(range(83));v=row[:h];seen=set()
        for i,w in enumerate(windows[:len(row)-h]):
            r=rng.choice(w);y=chart[r]
            assert not seen or y!=v[-1]
            v.append(y);seen.add(r)
            if i+1<len(windows):
                u=rng.choice(sorted(seen-set(windows[i+1])))
                chart[r],chart[u]=chart[u],chart[r]
        fake[k]=v
    assert p not in screen(fake,h)
    return sha(bytes(root+sum(swaps,[])))
def main():
    data=json.loads(C.read_bytes())['full']
    rng=random.Random(2133)
    keys=[];results={}
    for h in (0,1):
        res=screen(data,h);independent(data,h,res)
        results[h]=res
        print(h,len(res),res[5],res[16],flush=True)
        for p in range(1,18):
            key=None
            while key is None:key=plant(rng,h,p,data)
            keys.append((h,p,key))
        for _ in range(6):
            names=rng.sample(range(83),83)
            assert screen({k:[names[x] for x in v] for k,v in data.items()},h).keys()==res.keys()
    hist=Counter()
    for w in itertools.product([frozenset(s) for s in itertools.combinations(range(4),2)],repeat=5):
        a=guard(w);assert a==game(w)
        hist[str(a)]+=1
    print(hist)
    A.with_suffix('.json').write_text(json.dumps(dict(seed=2133,coordinates='raw[h,end), zero based header inclusive, all exposed, no PT ties',hashes={v.name:sha(v.read_bytes()) for v in [C,A,P]},keys=keys,tiny=hist,proofs=results),indent=1))
if __name__=='__main__':main()
