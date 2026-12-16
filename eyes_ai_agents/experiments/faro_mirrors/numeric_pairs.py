"""Two mirror charts on the 83 labels, tested without choosing a slot order."""
import hashlib
import json
import random
from pathlib import Path

from one_break import CORPUS, HERE, WINDOWS, tokens, test, physical


def charts():
    for top in range(83):
        yield 'sum',top,top,{c:(2*top-c)%83 for c in range(83) if c!=top}
    squares={i*i%83 for i in range(1,83)}
    for k in sorted(set(range(1,83))-squares):
        yield 'product',k,0,{c:k*pow(c,-1,83)%83 for c in range(1,83)}


def ordered(top,mate):
    p=[-1]*83
    p[0]=top
    for i,(a,b) in enumerate((c,mate[c]) for c in sorted(mate) if c<mate[c]):
        p[1+i],p[82-i]=a,b
    assert sorted(p)==list(range(83)) and all(mate[p[j]]==p[83-j] for j in range(1,83))
    return p


def scan(rows,skip):
    records=[]
    for family,k,top,m in charts():
        if any(r[0]==top for r in rows):
            continue
        p=ordered(top,m)
        q=[tokens(row,p) for row in rows]
        cuts=[test(list(zip(q[a][l-skip:u-skip],q[b][l+d-skip:u+d-skip])))
              for a,b,l,u,d in WINDOWS]
        records.append(dict(family=family,k=k,top=top,
                            exact=sum(c==['exact-compatible'] for c in cuts),
                            weak=sum(bool(c) for c in cuts),cuts=cuts))
    return records


def main():
    d=json.loads(CORPUS.read_bytes())
    raw=[d['full'][n] for n in d['names']]
    result=[]
    for skip in (0,1):
        rows=[r[skip:] for r in raw]
        for name in ('eyes','rename','plant'):
            rng=random.Random(1363017)
            p=rng.sample(range(83),83)
            sample=rows
            if name=='rename':
                sample=[[p[c] for c in r] for r in rows]
            if name=='plant':
                # Reuse the four known one-error rank words with a numeric deck.
                from one_break import make_plant,deck,BASE
                rule=[h%3==1 for h in range(82)]
                ranks=physical(make_plant(raw,skip,True),deck(BASE+179),rule,False)
                family,k,top,m=next(c for c in charts() if c[:2]==('sum',13))
                sample=physical(ranks,ordered(top,m),rule,True)
            records=scan(sample,skip)
            if name=='plant':
                assert next(x for x in records if (x['family'],x['k'])==('sum',13))['weak']==4
            print(skip,name,{f:(max(x['weak'] for x in records if x['family']==f),
                                max(x['exact'] for x in records if x['family']==f))
                                for f in set(x['family'] for x in records)},flush=True)
            result.append(dict(skip=skip,name=name,records=records))
    paths=[CORPUS,Path(__file__),HERE/'one_break.py']
    (HERE/'numeric_pairs.json').write_text(json.dumps(dict(results=result,windows=WINDOWS,
        coordinates='zero-based raw half-open; chart labels modulo 83',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in paths}),indent=2)+'\n')


if __name__=='__main__':
    main()
