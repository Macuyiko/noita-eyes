"""Certified lower bounds from two aligned fixed-head emissions."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
CAPS = (2,3,4,8,83)


def distance(left, right):
    """Least moved sources among all bijective extensions of two partial maps."""
    a, ai = left
    b, bi = right
    forced = {x for x,y in a.items() if (x in b and b[x]!=y) or (y in bi and bi[y]!=x)}
    forced.update(x for x,y in b.items() if y in ai and ai[y]!=x)
    images = {table[x] for table in (a,b) for x in forced if x in table}
    return max(len(forced),len(images))


def collect(pairs):
    length = len(pairs)
    result = {}
    for begin in range(length):
        forward, backward = {}, {}
        for t in range(begin,length):
            a,b = pairs[t]
            if forward.get(a,b)!=b or backward.get(b,a)!=a:
                break
            forward[a], backward[b] = b,a
            result[begin,t] = forward.copy(),backward.copy()
    return result


def support_switches(pairs):
    last = [{},{}]
    changes = [[],[]]
    for t, pair in enumerate(pairs):
        for side in (0,1):
            a,b = pair[side],pair[1-side]
            if a in last[side] and last[side][a][0]!=b:
                prior_partner,prior_t = last[side][a]
                changes[side].append((a,prior_partner,b,prior_t,t))
            last[side][a] = b,t
    return changes


def analyze(pairs, offset=0):
    valid = collect(pairs)
    n = len(pairs)
    threshold = {}
    for i in range(n):
        for j in range(i+1,n):
            if (i,j) in valid:
                continue
            best = 84
            for k in range(i+1,j+1):
                if (i,k-1) not in valid:
                    break
                if (k,j) in valid:
                    best = min(best,distance(valid[i,k-1],valid[k,j]))
            threshold[i,j] = best
    switch = support_switches(pairs)
    evidence = {}
    for cap in CAPS:
        value = [0]*n
        proof = [[] for _ in pairs]
        for j in range(1,n):
            value[j], proof[j] = value[j-1],proof[j-1]
            for i in range(j):
                m = threshold.get((i,j),0)
                weight = 1+(m>cap) if m else 0
                if value[i]+weight > value[j]:
                    value[j] = value[i]+weight
                    proof[j] = proof[i]+[(i+offset,j+offset,weight,m)]
        num_switches = max(map(len,switch))
        total_bound = (num_switches+cap-1)//cap
        evidence[cap] = dict(packing=value[-1],switch_count_bound=total_bound,
                             combined=max(total_bound,value[-1]),intervals=proof[-1])
    return dict(partner_switches=list(map(len,switch)), caps=evidence)


def partial_maps(n):
    for k in range(n+1):
        for keys in combinations(range(n),k):
            for values in permutations(range(n),k):
                yield dict(zip(keys,values)),dict(zip(values,keys))


def tiny():
    random = Random(1226002)
    cases = []
    for n in (4,5):
        maps = list(partial_maps(n))
        full = list(permutations(range(n)))
        completions = [[m for m in full if all(m[x]==y for x,y in table.items())]
                       for table,_ in maps]
        probes = combinations(range(len(maps)),2) if n==4 else (
            tuple(random.sample(range(len(maps)),2)) for _ in range(3500))
        comparisons = 0
        for a,b in probes:
            truth = min(sum(u!=v for u,v in zip(x,y))
                        for x in completions[a] for y in completions[b])
            assert distance(maps[a],maps[b])==truth
            comparisons += 1
        cases.append((n,comparisons))
    return cases


def plants():
    rng = Random(1226003)
    rows = []
    for raw_cap,num_swaps in [(2,1),(3,1),(4,2),(8,4),(83,10)]:
        for _ in range(10):
            n = 83
            left,right = list(range(n)),list(range(n))
            rng.shuffle(left)
            rng.shuffle(right)
            trace = [left.copy(),right.copy()]
            pairs, true_changes = [],0
            for t in range(90):
                common = rng.sample(range(n),n)
                other = common.copy()
                if t and t%6==0:
                    moved = rng.sample(range(n),min(raw_cap,2*num_swaps + (raw_cap==3)))
                    for i,x in enumerate(moved):
                        other[x] = common[moved[i-1]]
                    true_changes += 1
                left = [left[x] for x in common]
                right = [right[x] for x in other]
                trace.append((common,other))
                pairs.append((left[0],right[0]))
            result = analyze(pairs)['caps'][raw_cap]
            assert result['combined']<=true_changes
            rows.append(dict(cap=raw_cap,true_changes=true_changes,bound=result['combined'],
                             pairs_sha256=sha256(json.dumps(pairs).encode()).hexdigest(),
                             deck_and_updates_sha256=sha256(json.dumps(trace).encode()).hexdigest()))
    return rows


def small_physical():
    fixtures = []
    for width in (2,3):
        left,right = list(range(5)),list(range(5))
        observations, moves = [], []
        for t,label in enumerate(list(range(width))*2):
            base = list(range(5))
            slot = left.index(label)
            base[0],base[slot] = base[slot],base[0]
            lookup = base.copy()
            if t == width:
                alias = {i:(i+1)%width for i in range(width)}
                lookup = [right.index(alias.get(right[i],right[i])) for i in base]
            left = [left[i] for i in base]
            right = [right[i] for i in lookup]
            observations.append((left[0],right[0]))
            moves.append(sum(a!=b for a,b in zip(base,lookup)))
        expected = 1 if width == 2 else 2
        bound = analyze(observations)['caps']
        assert moves.count(width)==1
        assert bound[2]['combined']==expected and bound[3]['combined']==1
        fixtures.append(dict(pairs=observations,support=moves,bound_under_two=expected))
    return fixtures


def main():
    source = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(source)
    rows = corpus['full']
    assert sum(map(len,rows.values()))==1036 and len(rows)==9
    tiny_cases, control, examples = tiny(),plants(),small_physical()
    rename = Random(1226004).sample(range(83),83)
    trials = []
    for left,right in combinations(corpus['names'],2):
        for offset in (0,1):
            pairs = list(zip(rows[left][offset:], rows[right][offset:]))
            measured = analyze(pairs,offset)
            assert measured==analyze([(rename[a],rename[b]) for a,b in pairs],offset)
            trials.append(dict(left=left,right=right,offset=offset,paired=len(pairs),
                        unpaired=[len(rows[r])-offset-len(pairs) for r in (left,right)],**measured))
    receipt = dict(corpus_sha256=sha256(source).hexdigest(),
                   code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                   tiny=tiny_cases,controls=control,examples=examples,trials=trials)
    (HERE/'result.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    for r in trials:
        if (r['left'],r['right']) in (('E1','W1'),('E4','W4'),('E4','E5'),('W1','E2')):
            print(r['left'],r['right'],r['offset'],[r['caps'][c]['combined'] for c in CAPS],
                  'switches',r['partner_switches'])
    for cap in CAPS[:-1]:
        enhanced = [r for r in trials if r['caps'][cap]['combined']>r['caps'][83]['combined']]
        print('cap',cap,'improved',len(enhanced),'delta',
              max((r['caps'][cap]['combined']-r['caps'][83]['combined'] for r in enhanced),default=0))


if __name__=='__main__':
    main()
