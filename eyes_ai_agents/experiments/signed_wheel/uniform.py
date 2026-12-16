import itertools
import json
import math
from pathlib import Path

from run import CORPUS, HERE, sha


def minimum_count(n,k,s):
    delta = min((2*s)%n,(-2*s)%n)
    return k*max(0,k-delta)


def tiny_oracle():
    settings = tables = 0
    for n in (5,7,11,13):
        for k in range(2,n//2+1):
            for s in range(k,n//2+1):
                smallest = k**3
                for bits in itertools.product((-1,1),repeat=k):
                    cnt = sum((h+s*(bits[h]+bits[m]))%n == last for h,m,last in itertools.product(range(k),repeat=3))
                    smallest=min(smallest,cnt)
                    tables+=1
                assert smallest==minimum_count(n,k,s)
                settings+=1
    return dict(settings=settings,tables=tables)


def lower_tail(n,d,p):
    return sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(d+1))


def main():
    data = CORPUS.read_bytes()
    rows = list(json.loads(data)['full'].values())
    assert sum(map(len,rows))==1036
    results = []
    for raw in (0,1):
        triples = [[(row[i],row[i+2]) for row in rows for i in range(raw,len(row)-2) if i%3==phase]
                   for phase in range(3)]
        bins = [(len(g),sum(a==b for a,b in g)) for g in triples]
        assert sum(v for _,v in bins)==5
        cases = []
        for k in (27,37):
            for s in range(k,42):
                if min((3*s)%83,(-3*s)%83)>=k:
                    continue
                count = minimum_count(83,k,s)
                tails = [lower_tail(n,v,count/k**3) for n,v in bins]
                cases.append(dict(width=k,stride=s,p_min=count/k**3,tails=tails,
                                  min_tail_adjusted=min(1,3*min(tails))))
        results.append(dict(raw=raw,bins=bins,cases=cases))
        print(raw,bins,[(c['stride'],round(c['min_tail_adjusted'],6)) for c in cases if c['width']==37])
    result = dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                  tiny=tiny_oracle(),results=results)
    (HERE/'uniform.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
