"""Bounds on assembling the panels as overlapping excerpts of one plaintext."""
import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).parent


def prefix(a,b):
    ab,ba={},{}
    for i,(x,y) in enumerate(zip(a,b)):
        if ab.setdefault(x,y)!=y or ba.setdefault(y,x)!=x:return i
    return min(len(a),len(b))


def supports(a,b):
    f=prefix(a,b)
    if f==len(a):return True,True
    return False,f+prefix(a[::-1],b[::-1])+1>=len(a)


def overlap(a,b):
    best=[0,0]
    for n in range(1,min(len(a),len(b))+1):
        x,y=supports(a[-n:],b[:n])
        if x:best[0]=n
        if y:best[1]=n
    return best


def order(w,ring):
    count=len(w)
    directions=len(w[0][0])
    @lru_cache(None)
    def path(rem,i,d,start,first):
        if not rem:return (w[i][start][d][first] if ring else 0,1,())
        best=-1;ways=0;example=()
        for j in range(count):
            if not (rem>>j)&1:continue
            for e in range(directions):
                tail,num,rest=path(rem^(1<<j),j,e,start,first)
                total=w[i][j][d][e]+tail
                if total>best:best=total;ways=num;example=((j,e),)+rest
                elif total==best:ways+=num
        return best,ways,example
    records=[]
    for i in (range(1) if ring else range(count)):
        for d in range(directions):
            val,n,rest=path(((1<<count)-1)^(1<<i),i,d,i if ring else 0,d if ring else 0)
            records.append((val,n,((i,d),)+rest))
    high=max(r[0] for r in records)
    return high,sum(r[1] for r in records if r[0]==high),next(r[2] for r in records if r[0]==high)


def evaluate(rows,flip,check_contain=True):
    seq=[[r,r[::-1]] if flip else [r] for r in rows]
    links=[[[[overlap(a,b) if i!=j else [0,0] for b in ss] for a in rs]
            for j,ss in enumerate(seq)] for i,rs in enumerate(seq)]
    if check_contain:
        for i,j in itertools.permutations(range(len(rows)),2):
            for a,b in itertools.product(seq[i],seq[j]):
                for off in range(len(b)-len(a)+1):
                    assert not supports(a,b[off:off+len(a)])[1]
    res=[]
    for cost in (0,1):
        w=[[[[v[cost] for v in ns] for ns in ms] for ms in line] for line in links]
        lengths=[(w[i][j][d][e],seq[j][e]) for i,j in itertools.permutations(range(len(seq)),2)
                 for d,e in itertools.product(range(len(seq[i])),range(len(seq[j])))]
        largest=max(k for k,_ in lengths)
        # No possible triple overlap when maximum joins on both sides fit.
        assert 2*largest<=min(map(len,rows))
        record=dict(maxPair=largest)
        if cost==0:
            record['joinsWithRepeat']=sum(len(set(s[:n]))<n for n,s in lengths)
        for ring,name in [(False,'line'),(True,'circle')]:
            gain,n,example=order(w,ring)
            record[name]=dict(span=sum(map(len,rows))-gain,optimalOrders=n,oneOrder=example)
        res.append(record)
    return res


def main():
    corpus=HERE.parent/'data/corpus.json'
    full=json.loads(corpus.read_bytes())['full']
    rng=random.Random(1724)
    # A true overlapping source exported with independent substitution keys.
    # The 24-symbol planted overlap contains repeats and survives relabeling.
    tape=[rng.randrange(13) for _ in range(111)]
    def encrypt(word):
        key=rng.sample(range(83),13)
        return [key[x] for x in word]
    a,b=encrypt(tape[:74]),encrypt(tape[50:])
    assert overlap(a,b)[0]>=24
    # Oracle: try every possible changed cell directly, including both ends.
    for _ in range(500):
        n=rng.randrange(1,20)
        a=[rng.randrange(8) for _ in range(n)]
        b=[rng.randrange(8) for _ in range(n)]
        assert supports(a,b)[1]==any(prefix(a[:i],b[:i])==i and prefix(a[i+1:],b[i+1:])==n-i-1 for i in range(n))
    for flip in (False,True):
        w=[[[[rng.randrange(20) for _ in range(1+flip)] for _ in range(1+flip)]
             for _ in range(4)] for _ in range(4)]
        for ring in (False,True):
            trials=[sum(w[i][j][ds[i]][ds[j]] for i,j in zip(p,p[1:]+(p[:1] if ring else ())))
                    for p in itertools.permutations(range(4)) if not ring or p[0]==0
                    for ds in itertools.product(range(1+flip),repeat=4)]
            assert order(w,ring)[:2]==(max(trials),trials.count(max(trials)))
    results={}
    for header in (0,1):
        rows=[r[header:] for r in full.values()]
        for flip in (False,True):
            for cut in (0,20,30,40,50,60,70):
                seq=[r[cut:]+r[:cut] for r in rows]
                result=evaluate(seq,flip)
                results[f'{header}_{int(flip)}_{cut}']=result
                if cut==0:print(header,flip,[(r['maxPair'],r.get('joinsWithRepeat'),r['line']['span'],r['circle']['span']) for r in result],flush=True)
    words=json.loads((HERE/'stutter_opening_sources.json').read_bytes())['records']['kalevala_literal']['E1/W1']['close']['example']['words']
    assert all(w[10:14]==w[41:45]=='Usin' for w in words)
    for p in ('E1','W1'):
        assert prefix(full[p][11:15],full[p][42:46])<4
    report=dict(results=results,names=list(full),plantTapeHash=hashlib.sha256(bytes(tape)).hexdigest(),
                coordinates='raw0 includes first cell; raw1 omits first before any reversal. Common cyclic left cuts are comparison data only.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,Path(__file__),HERE/'stutter_opening_sources.json']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report))


if __name__=='__main__':main()
