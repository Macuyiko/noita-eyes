from prepare import HERE,ROOT,load_corpus
from itertools import permutations,combinations
from collections import Counter
import json,hashlib
def run():
    raw=load_corpus();names=list(raw)
    data=[line.split() for line in (HERE/'frozen.out').read_text().splitlines()]
    S={int(x):a.index('1') for _,j,x,_,w,k,a in data if j=='1' and a.count('1')==1}
    assert len(S)==83
    old=set(zip(raw['E1'][34:50],raw['W1'][34:50]))
    moving=set(x for x in S if S[x]!=x)
    anchors={x for pair in old for x in pair}
    extra=sorted(moving-anchors)
    # Exclude every fitted cell in both passages, and both directions of any reused cell.
    banned={p:set() for p in names}
    for p,i,j in [('W1',30,57),('E2',35,62),('E1',34,50),('W1',34,50)]:banned[p].update(range(i,j))
    points={v:[] for v in range(83)}
    for p in names:
        for i,x in enumerate(raw[p]):
            if i not in banned[p]:points[x].append((p,i))
    def allowed(p,i):return 0<=i<len(raw[p]) and i not in banned[p]
    results=[]
    for u,v,w in permutations(extra):
        f=dict(enumerate(range(83)))
        for group in [(51,26,20,u),(65,54,v,w)]:
            for k,x in enumerate(group):f[x]=group[(k+1)%4]
        runs=set()
        for x,y in f.items():
            if x==y or (x,y) in old:continue
            for p,i in points[x]:
                for q,j in points[y]:
                    a=b=0
                    while allowed(p,i-a-1) and allowed(q,j-a-1) and f[raw[p][i-a-1]]==raw[q][j-a-1]:a+=1
                    while allowed(p,i+b+1) and allowed(q,j+b+1) and f[raw[p][i+b+1]]==raw[q][j+b+1]:b+=1
                    if p==q and abs(j-i)<a+b+1:continue
                    runs.add((p,i-a,q,j-a,a+b+1))
        maximum=max(r[-1] for r in runs)
        results.append(dict(fill=[u,v,w],selected=f==S,longest=maximum,counts=sorted(Counter(r[-1] for r in runs).items()),best=sorted(r for r in runs if r[-1]==maximum)))
    print([(r['fill'],r['selected'],r['longest'],r['counts'][-1]) for r in results])
    (HERE/'outside.json').write_text(json.dumps(results))
if __name__=='__main__':run()
