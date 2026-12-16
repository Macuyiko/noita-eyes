import itertools
import json
from collections import Counter
from pathlib import Path

from run import CORPUS, HERE, sha


def near(x,n):
    return min(x%n,(-x)%n)


def formula(a,b,gap,n):
    return min(near(a*(gap-j)+b*j,n) for j in range(gap+1))


def tiny():
    cases = 0
    for n in (5,7,11):
        for a,b in itertools.combinations(range(1,n),2):
            for d in range(1,8):
                steps = itertools.product((a,b),repeat=d)
                assert formula(a,b,d,n)==min(near(sum(w),n) for w in steps)
                cases+=1
    return cases


def main():
    content = CORPUS.read_bytes()
    ct = json.loads(content)
    rows = [ct['full'][name] for name in ct['names']]
    assert sum(map(len,rows))==1036
    gaps = []
    for raw in (0,1):
        short = {}
        for n,row in enumerate(rows):
            for i in range(raw,len(row)):
                for j in range(i+1,min(i+82,len(row))):
                    if row[i]==row[j]:
                        short.setdefault(j-i,[ct['names'][n],i,j,row[i]])
        gaps.append(short)
    records = []
    counts = Counter()
    for a,b in itertools.combinations(range(1,83),2):
        max_width = min(a,b,83-a,83-b)
        need = set(gaps[0])|set(gaps[1])
        distances = {}
        q = {0}
        for lag in range(1,1+max(need)):
            q = {(r+step)%83 for r in q for step in (a,b)}
            if lag in need:
                d = formula(a,b,lag,83)
                assert d==min(near(r,83) for r in q)
                distances[lag] = d
        cases = []
        for raw in (0,1):
            d,neg_gap = max((distances[lag],-lag) for lag in gaps[raw])
            lag = -neg_gap
            cases.append(dict(raw=raw,min_width=d+1,limiting_gap=lag,witness=gaps[raw][lag]))
            for k in range(1,max_width+1):
                counts[(raw,k,k>d)] += 1
        records.append(dict(steps=[a,b],max_width=max_width,frames=cases))
    widths = {}
    for raw in (0,1):
        widths[str(raw)] = {str(k):{'excluded':counts[(raw,k,False)],'survive':counts[(raw,k,True)]}
                            for k in range(1,42)}
        assert all(counts[(raw,k,False)]+counts[(raw,k,True)]==(84-2*k)*(83-2*k)//2
                   for k in range(1,42))
    result = dict(corpus_sha256=sha(content),code_sha256=sha(Path(__file__).read_bytes()),
                  tiny_exhaustive=tiny(),records=records,widths=widths,
                  max_surviving_width={raw:max(int(k) for k,count in vals.items() if count['survive'])
                                       for raw,vals in widths.items()})
    assert len(records)==3321
    assert widths['0']['41']['survive']==widths['1']['41']['survive']==1
    (HERE/'two_step.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for raw,data in widths.items():
        print(raw,{k:data[k] for k in ('27','37','39','40','41')},flush=True)


if __name__=='__main__':
    main()
