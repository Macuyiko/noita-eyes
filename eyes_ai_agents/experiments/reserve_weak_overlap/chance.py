"""Uniform starting-deck probabilities for one fixed full-cycle lower rotation."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import comb, perm
from run import A, B, CORPUS, HERE, hashlib, json, token_stream
from rotations import inventory


def compatible(edges):
    succ = dict(edges)
    if len(succ) != len(edges) or len(set(succ.values())) != len(edges):
        return False
    for start in succ:
        cur = start
        visited = set()
        while cur in succ:
            if cur in visited:
                return False
            visited.add(cur)
            cur = succ[cur]
    return True


def exact(n, edges):
    return Fraction(1, perm(n-1,len(edges))) if compatible(edges) else Fraction()


def upper(n, edges, target):
    # Count minimal threshold-crossing subsets by size, score and smallest weight.
    states = {(0,0,0):1}
    for weight, count in sorted(Counter(edges.values()).items(),reverse=True):
        new = defaultdict(int, states)
        for (k,s,small),mult in states.items():
            for j in range(1,count+1):
                size, total = k+j,s+weight*j
                if total-weight >= target:
                    break
                new[size,total,weight] += mult*comb(count,j)
        states = new
    return min(Fraction(1),sum((Fraction(mult,perm(n-1,k))
               for (k,s,small),mult in states.items() if s>=target and s-small<target),
               Fraction()))


def main():
    # Tiny uniform-cycle census with repeated, conflicting and cyclic edges.
    counts=Counter({(0,1):3,(1,2):2,(0,3):1,(2,1):2,(4,4):2})
    cycles=[p for p in permutations(range(6)) if inventory(p)==[6]]
    for t in range(1,11):
        frequency=Fraction(sum(sum(w for (a,b),w in counts.items() if p[a]==b)>=t
                               for p in cycles),len(cycles))
        assert frequency<=upper(6,counts,t)
    support = set(counts)
    for e in list(support):
        pair = {e,(1,2)}
        assert exact(6,pair)==Fraction(sum(all(p[a]==b for a,b in pair) for p in cycles),len(cycles))
    source = HERE/'result.json'
    prior=json.loads(source.read_text())
    data=json.loads(CORPUS.read_bytes())
    frames=[]
    for skip in [0,1]:
        rows={n:data['full'][n][skip:] for n in data['names']}
        sets=prior['frames'][skip]['target']['union']['optimal_omissions']
        totals=Counter()
        thresholds=[6,8,10,12,16,20]
        for top in set(range(83))-{r[0] for r in rows.values()}:
            x,y=[token_stream(rows[n],top) for n in ('E4','E5')]
            pairs={i:(y[i+1-skip],x[i-skip]) for i in A|B}
            for omissions in sets:
                totals['exact37'] += exact(82,{e for i,e in pairs.items() if i not in omissions})/83
            counts=Counter(pairs.values())
            for t in thresholds:
                totals[str(t)] += upper(82,counts,t)/83
        frames.append({k:str(v) for k,v in totals.items()})
        print(skip,{k:format(float(v),'.4g') for k,v in totals.items()},flush=True)
    (HERE/'chance.json').write_text(json.dumps(dict(frames=frames,
        rule='unconditional joint probability of legal opening and agreement; exact37, other entries upper bounds',
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                [CORPUS,source,HERE/'chance.py',HERE/'rotations.py',HERE/'run.py']}),indent=2)+'\n')


if __name__=='__main__':
    main()
