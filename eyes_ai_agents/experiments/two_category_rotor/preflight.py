import hashlib,itertools,json,random
from pathlib import Path
import z3
import worker
P=Path(__file__).resolve().parent
def decode(row,positions,n,heads):
    p=list(positions);out=[]
    for c in row:
        h=p[c]
        if h not in heads+[n-1]:return None
        out.append(heads.index(h) if h!=n-1 else len(heads))
        if h==n-1:p=[n-1 if x==n-2 else n-2 if x==n-1 else x for x in p]
        else:p=[(x-1)%n for x in p]
    return out
def encode(plain,deck,heads):
    d=deck[:];n=len(d);out=[]
    for p in plain:
        h=heads[p] if p<len(heads) else n-1;out.append(d[h])
        if h==n-1:d[-2],d[-1]=d[-1],d[-2]
        else:d=d[1:]+d[:1]
    return out
def main():
    rng=random.Random(336000);cases=[]
    for i in range(16):
        deck=list(range(5));rng.shuffle(deck);plain=[[rng.randrange(2) for _ in range(7)] for _ in range(2)]
        rows=[encode(p,deck,[1]) for p in plain]
        if i%2:rows[0][3]=rng.randrange(5)
        expected=[list(q) for q in itertools.permutations(range(5)) if all(decode(row,q,5,[1]) is not None for row in rows)]
        job={'n':5,'letter_heads':[1],'prefixes':rows,'timeout_ms':5000};s,q,stats=worker.build(job);found=[]
        while True:
            result=s.check();assert result!=z3.unknown
            if result==z3.unsat:break
            got=[s.model().eval(v).as_long() for v in q];found.append(got);s.add(z3.Or([v!=x for v,x in zip(q,got)]))
        assert sorted(found)==expected;cases.append({'job':job,'keys':expected})
    heads=list(range(1,72,2));allheads=heads+[82]
    assert all((h-1)%83 not in allheads for h in heads) and 81 not in allheads
    coverage=encode([0]*83,list(range(83)),heads);assert sorted(coverage)==list(range(83))
    for _ in range(16):
        d=list(range(83));rng.shuffle(d);plain=[rng.randrange(37) for _ in range(200)];raw=encode(plain,d,heads)
        assert decode(raw,[d.index(c) for c in range(83)],83,heads)==plain and all(a!=b for a,b in zip(raw,raw[1:]))
    r={'status':'PASS','worker_sha256':worker.sha(P/'worker.py'),'cases':cases,'coverage':coverage,'universal_inverse_heads':True}
    (P/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print('PASS16tinyall120keys plus83mechanics')
if __name__=='__main__':main()
