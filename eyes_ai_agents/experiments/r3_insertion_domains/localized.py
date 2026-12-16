from inputs import HERE,ROOT,load_corpus
import hashlib,json,random
from functools import lru_cache
from collections import Counter

def repair(pairs):
    # Each violated equality or injectivity conflict requires discarding
    # at least one of its two cells. Branch on those two choices.
    @lru_cache(None)
    def search(todo):
        forward={};inverse={}
        for i in todo:
            a,b=pairs[i]
            j=forward.get(a,i);q=inverse.get(b,i)
            bad=j if pairs[j][1]!=b else q if pairs[q][0]!=a else i
            if bad!=i:
                return min((tuple(sorted(search(tuple(x for x in todo if x!=u))+(u,))) for u in (i,bad)),key=lambda v:(len(v),v))
            forward[a]=inverse[b]=i
        return ()
    return search(tuple(range(len(pairs))))

def scan(left,right,left_start,right_start):
    scores=[]
    for idx in range(len(left)):
        a=list(zip(left[:idx],right[:idx],strict=True))
        b=list(zip(left[idx+1:],right[idx:],strict=True))
        count=independently_count(a)+independently_count(b)
        bad_a,bad_b=(repair(a),repair(b)) if count<=3 else ((),())
        scores.append(dict(raw=left_start+idx,value=left[idx],score=count,rejections=[
            [left_start+t,right_start+t] for t in bad_a]+
            [[left_start+idx+1+t,right_start+idx+t] for t in bad_b]))
    return scores

def independently_count(pairs):
    # A weighted bipartite assignment can decompose into small connected
    # components. Maximize kept occurrences within each component.
    graph={}
    for a,b in pairs:graph.setdefault(a,Counter())[b]+=1
    seen=set();score=0
    for root in graph:
        if root in seen:continue
        labels=[root];seen.add(root);other=set()
        for a in labels:
            other.update(graph[a])
            for x,y in graph.items():
                if x not in seen and other.intersection(y):seen.add(x);labels.append(x)
        slot={b:1<<i for i,b in enumerate(sorted(other))}
        @lru_cache(None)
        def best(i,taken):
            if i==len(labels):return 0
            candidates=[best(i+1,taken)]
            for b,n in graph[labels[i]].items():
                p=slot[b]
                if not p&taken:candidates.append(n+best(i+1,taken|p))
            return max(candidates)
        score+=best(0,0)
    return len(pairs)-score

def main():
    raw=load_corpus();W=raw['W4'][34:101];E=raw['E5'][33:99]
    scores=scan(W,E,34,33)
    for j,r in enumerate(scores):
        n=independently_count(list(zip(W[:j],E[:j])))+independently_count(list(zip(W[j+1:],E[j:])))
        assert n==r['score'] and (n>3 or n==len(r['rejections']))
    assert [r['raw'] for r in scores if not r['score']]==[67]
    single=[independently_count(list(zip(W[:i]+W[i+1:],E))) for i in range(len(W))]
    assert min(single)==single[33]==12
    rng=random.Random(1069)
    controls=[]
    for i in range(32):
        left=[rng.randrange(83) for _ in W]
        per=[rng.sample(range(83),83) for _ in (0,1)]
        right=[per[0][v] for v in left[:33]]+[per[1][v] for v in left[34:]]
        marked=[j for j in range(67) if independently_count(list(zip(left[:j],right[:j])))+independently_count(list(zip(left[j+1:],right[j:])))==0]
        assert 33 in marked
        controls.append(marked)
    paths=[HERE/'localized.py',ROOT/'data/corpus.json']
    result=dict(scores=scores,controls=controls,single_map=single,coordinates='zero-based header-inclusive half-open',
                hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'localized.json').write_text(json.dumps(result,indent=2))
    print({n:[r['raw'] for r in scores if r['score']<=n] for n in range(4)},Counter(map(len,controls)))
if __name__=='__main__':main()



