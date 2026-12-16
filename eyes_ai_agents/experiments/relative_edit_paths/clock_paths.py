"""Check whether edit-optimal alignments are compatible with powers of a clock."""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations
from math import gcd
import json
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'independent_head_edits'))
from run import bounds

LIMIT = 200_000
KINDS = ((1,1),(1,0),(0,1))


def orders(observations, n):
    """Return possible cycle lengths per visible right-label component."""
    by_left = defaultdict(list)
    graph = defaultdict(list)
    for x,y,d in observations:
        by_left[x].append((y,d))
        graph[y]
    for known in by_left.values():
        y,d = known[0]
        for z,e in known[1:]:
            graph[y].append((z,e-d))
            graph[z].append((y,d-e))
    left_at_right = defaultdict(list)
    for x,known in by_left.items():
        y,d = known[0]
        left_at_right[y].append((x,d))
    unseen = set(graph)
    output = []
    while unseen:
        root = min(unseen)
        pos = {root:0}
        todo = [root]
        common = 0
        while todo:
            u = todo.pop()
            unseen.discard(u)
            for v,k in graph[u]:
                candidate = pos[u]+k
                if v in pos:
                    common = gcd(common,abs(pos[v]-candidate))
                else:
                    pos[v] = candidate
                    todo.append(v)
        base = [coord-d for y,coord in pos.items() for _,d in left_at_right[y]]
        output.append(tuple(length for length in range(max(len(pos),len(base)),n+1)
                            if common%length==0 and len({v%length for v in pos.values()})==len(pos)
                            and len({v%length for v in base})==len(base)))
    return output


def power(g,y,d):
    if d<0:
        g = [g.index(x) for x in range(len(g))]
        d = -d
    for _ in range(d):
        y = g[y]
    return y


def size_of_cycle(g,y):
    pos = g[y]
    size = 1
    while pos != y:
        pos = g[pos]
        size += 1
    return size


def test_controls():
    rng = Random(1227031)
    exact = pairs = 0
    keys = list(permutations(range(4)))
    for _ in range(180):
        obs = [(rng.randrange(4),rng.randrange(4),rng.randrange(-2,3))
               for _ in range(rng.randrange(2,9))]
        possible = orders(obs,4)
        compatible = any(all(power(g,f[x],d)==y for x,y,d in obs) for g in keys for f in keys)
        cycle = any(size_of_cycle(g,0)==4 and all(power(g,f[x],d)==y for x,y,d in obs)
                    for g in keys for f in keys)
        assert not compatible or all(possible)
        assert not cycle or all(4 in choices for choices in possible)
        exact += int(compatible)
        pairs += 1
    physical = []
    for fixed in ([*range(1,83),0], [1,0,*range(2,83)]):
        common = [rng.randrange(37) for _ in range(99)]
        other = common.copy()
        insertions = [4,30,42,88]
        for i in insertions:
            other.insert(i,rng.randrange(37))
        roots = [rng.sample(range(83),83) for _ in range(2)]
        heads = rng.sample(range(83),37)
        streams = []
        for init,word in zip(roots,(common,other)):
            deck = init
            stream = []
            for p in word:
                stream.append(deck[heads[p]])
                deck = [deck[x] for x in fixed]
            streams.append(stream)
        aligned = [i for i in range(len(other)) if i not in insertions]
        observation = [(streams[0][i],streams[1][j],j-i) for i,j in enumerate(aligned)]
        checks = orders(observation,83)
        assert all(checks)
        if fixed[0]==1 and fixed[1]==2:
            assert all(83 in allowed for allowed in checks)
        assert bounds(*streams)['minimum']==4
        physical.append(dict(input_sha256=sha256(json.dumps((common,other)).encode()).hexdigest(),
             key_sha256=sha256(json.dumps((fixed,heads,roots)).encode()).hexdigest(),
             cipher_sha256=sha256(json.dumps(streams).encode()).hexdigest()))
    return dict(tiny=pairs,compatible=exact,physical=physical)


def paths(a,b,limit=LIMIT):
    model = bounds(a,b)
    suffix, length = model['distance'],model['lengths']
    n,m = len(a),len(b)
    observed = []
    edits = []
    counts = dict(paths=0,unspecified=0,full_cycle=0)
    examples = {}
    checksum = sha256()

    def visit(i,j,remaining):
        if counts['paths']>=limit:
            return True
        if remaining==0:
            assert (n-i)==(m-j) and n-i<=length[i][j]
            tail = [(a[i+t],b[j+t],j-i) for t in range(n-i)]
            components = orders(observed+tail,83)
            good = all(components)
            full = all(83 in c for c in components)
            counts['paths'] += 1
            counts['unspecified'] += int(good)
            counts['full_cycle'] += int(full)
            checksum.update(json.dumps((edits,good,full)).encode())
            if good and 'any' not in examples:
                examples['any'] = edits.copy()
            if full and '83cycle' not in examples:
                examples['83cycle'] = edits.copy()
            return False
        for k in range(length[i][j]+1):
            x,y = i+k,j+k
            options = [(dx,dy) for dx,dy in KINDS if x+dx<=n and y+dy<=m
                       and suffix[x+dx][y+dy]==remaining-1]
            if not options:
                continue
            saved = len(observed)
            observed.extend((a[i+t],b[j+t],j-i) for t in range(k))
            for dx,dy in options:
                edits.append((x,y,dx,dy))
                capped = visit(x+dx,y+dy,remaining-1)
                edits.pop()
                if capped:
                    return True
            del observed[saved:]
        return False

    capped = visit(0,0,model['minimum'])
    return dict(minimum=model['minimum'],cap=capped,**counts,
                examples=examples,paths_sha256=checksum.hexdigest())


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full = json.loads(blob)['full']
    assert sum(map(len,full.values()))==1036
    calibration = test_controls()
    output = []
    for pair in (('E1','W1'),('E4','W4')):
        for offset in (0,1):
            a,b = [full[name][offset:] for name in pair]
            result = paths(a,b)
            assert result['paths']
            output.append(dict(pair=pair,offset=offset,**result))
            print(pair,offset,result,flush=True)
    rec = dict(corpus_sha256=sha256(blob).hexdigest(),controls=calibration,
               code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
               suffix_source_sha256=sha256((HERE.parent/'independent_head_edits'/'run.py').read_bytes()).hexdigest(),
               trials=output)
    (HERE/'clock.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
