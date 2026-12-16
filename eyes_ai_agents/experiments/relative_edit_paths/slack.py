"""One additional edit for the fixed-clock model."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import monotonic

from clock_proof import clock_flags, unbounded

HERE = Path(__file__).resolve().parent
KINDS = ((1,1),(1,0),(0,1))
NODES, SECONDS = 300_000, 45


def analyze(a,b,edit_count, alphabet=83):
    model = unbounded.bounds(a,b)
    valid, lower = model['lengths'], model['distance']
    n,m = len(a),len(b)

    @lru_cache(None)
    def extensions(i,j,k):
        if k==0:
            return int(lower[i][j]==0)
        if k<lower[i][j] or (n-i)+(m-j)<k:
            return 0
        return sum(extensions(i+width+x,j+width+y,k-1)
            for width in range(valid[i][j]+1) for x,y in KINDS
            if i+width+x<=n and j+width+y<=m)

    @lru_cache(None)
    def branches(i,j,k):
        choices = []
        for width in range(valid[i][j]+1):
            edges = []
            for x,y in KINDS:
                I,J = i+width+x,j+width+y
                if I<=n and J<=m:
                    count = extensions(I,J,k-1)
                    if count:
                        edges.append((I,J,count,x,y))
            if edges:
                choices.append((width,edges))
        return choices

    whole = extensions(0,0,edit_count)
    prefix = []
    cuts = []
    examined = visited = possible = cycles = 0
    pruned = 0
    first = {}
    deadline = monotonic()+SECONDS

    def visit(i,j,left):
        nonlocal examined, visited, possible, cycles, pruned
        if visited >= NODES or (visited&255)==0 and monotonic()>=deadline:
            return True
        visited += 1
        if left == 0:
            assert lower[i][j]==0
            good, cycle = clock_flags(prefix+[(a[i+k],b[j+k],j-i) for k in range(n-i)],alphabet)
            examined += 1
            possible += good
            cycles += cycle
            if good and 'arbitrary' not in first:
                first['arbitrary'] = cuts.copy()
            if cycle and 'cycle' not in first:
                first['cycle'] = cuts.copy()
            return False
        origin = len(prefix)
        possibilities = branches(i,j,left)
        for index,(width,edges) in enumerate(possibilities):
            prefix.extend((a[i+k],b[j+k],j-i) for k in range(len(prefix)-origin,width))
            if not clock_flags(prefix,alphabet)[0]:
                dropped = sum(total for _,children in possibilities[index:]
                              for _,_,total,_,_ in children)
                examined += dropped
                pruned += dropped
                break
            for I,J,_count,x,y in edges:
                cuts.append((I-x,J-y,x,y))
                if visit(I,J,left-1):
                    return True
                cuts.pop()
        del prefix[origin:]
        return False

    capped = bool(whole) and visit(0,0,edit_count)
    assert examined<=whole and (capped or examined==whole)
    return dict(edit_budget=edit_count,paths=whole,covered=examined,nodes=visited,
                pruned=pruned,any_clock=possible,cycle=cycles,capped=capped,examples=first)


def control():
    random = Random(1227071)
    alphabet = 23
    root = random.sample(range(alphabet),alphabet)
    other = random.sample(range(alphabet),alphabet)
    base = [random.randrange(10) for _ in range(42)]
    longer = base.copy()
    for i in (3,8,21,38):
        longer.insert(i,random.randrange(10))
    a = [root[(i+c)%alphabet] for i,c in enumerate(base)]
    b = [other[(i+c)%alphabet] for i,c in enumerate(longer)]
    result = analyze(a,b,4,alphabet)
    assert result['cycle'] and not result['capped']
    return dict(input_sha256=sha256(json.dumps((a,b)).encode()).hexdigest(),
                key_sha256=sha256(json.dumps((root,other,alphabet)).encode()).hexdigest(),
                result=result)


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)['full']
    assert sum(map(len,corpus.values()))==1036
    previous_bytes = (HERE/'proof.json').read_bytes()
    previous = json.loads(previous_bytes)
    assert all(not r['capped'] and not r['arbitrary_survivors'] for r in previous['trials'])
    trials = []
    known = control()
    for r in previous['trials']:
        a,b = [corpus[k][r['offset']:] for k in r['pair']]
        result = analyze(a,b,r['minimum']+1)
        print(r['pair'],r['offset'],result,flush=True)
        trials.append(dict(pair=r['pair'],offset=r['offset'],**result))
    output = dict(corpus_sha256=sha256(blob).hexdigest(),
                  previous_sha256=sha256(previous_bytes).hexdigest(),
                  code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  controls=known,trials=trials)
    (HERE/'slack.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
