"""Collapse two readout charts to one cyclic deck, optionally with a phase."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from hashlib import sha256
import importlib.util
from itertools import combinations, permutations
import json
from math import gcd
from pathlib import Path
from random import Random
from time import monotonic

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/'relative_edit_paths'
OLD = HERE.parent/'independent_head_edits'/'run.py'
spec = importlib.util.spec_from_file_location('unbounded_clock_edits', OLD)
unbounded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(unbounded)

KINDS = ((1,1),(1,0),(0,1))
NODES, SECONDS, WORKERS = 500_000,65,6
CASES = [(pair, start, cost) for pair,costs in [
    (('E1','W1'),(7,8)),(('E4','W4'),(9,))] for start in (0,1) for cost in costs]


def supported_phases(readings, n):
    graph = defaultdict(set)
    phases = (1 << n)-1
    common = True
    for a,b,d in readings:
        graph[a].add((b,d,1))
        graph[b].add((a,-d,-1))
        if a==b:
            phases &= 1 << ((-d)%n)
        elif not d:
            common = False
    if not common and not phases:
        return common, phases
    unseen = set(graph)
    inverse = [0]+[pow(x,-1,n) for x in range(1,n)]
    while unseen:
        root = unseen.pop()
        pos, pending = {root:(0,0)},[root]
        divisor = 0
        while pending:
            a = pending.pop()
            x,y = pos[a]
            for b,d,k in graph[a]:
                move = x+d,y+k
                if b not in pos:
                    pos[b] = move
                    unseen.discard(b)
                    pending.append(b)
                    continue
                diff,coef = move[0]-pos[b][0], (move[1]-pos[b][1])%n
                divisor = gcd(divisor,abs(diff))
                if coef:
                    phases &= 1 << ((-diff*inverse[coef])%n)
                elif diff%n:
                    phases = 0
        if common:
            vals = [x for x,_ in pos.values()]
            common = len(set(vals))==len(vals) and any(
                divisor%k==0 and len({x%k for x in vals})==len(vals)
                for k in range(n,len(vals)-1,-1))
        if phases and not (phases & (phases-1)):
            shift = phases.bit_length()-1
            if len({(x+y*shift)%n for x,y in pos.values()})!=len(pos):
                phases = 0
        elif phases:
            for (a,b),(c,d) in combinations(pos.values(),2):
                coef = (b-d)%n
                if coef:
                    phases &= ~(1 << (((c-a)*inverse[coef])%n))
                elif (a-c)%n==0:
                    phases = 0
                    break
        if not common and not phases:
            break
    return common,phases


def tested_phases():
    rng = Random(1228002)
    vectors = 0
    for n in (3,5):
        keys = list(permutations(range(n)))
        for _ in range(130):
            readings = [(rng.randrange(n),rng.randrange(n),rng.randrange(-3,4))
                        for _ in range(rng.randrange(1,8))]
            common, observed = supported_phases(readings,n)
            exact = [d for d in range(n) if any(all((key[b]-key[a]-k-d)%n==0
                       for a,b,k in readings) for key in keys)]
            assert all(observed & (1<<d) for d in exact)
            graph = {x:set() for a,b,_ in readings for x in (a,b)}
            for a,b,_ in readings:
                graph[a].add(b)
                graph[b].add(a)
            closure = {next(iter(graph))}
            while True:
                extra = set.union(*(graph[x] for x in closure))-closure
                if not extra:
                    break
                closure.update(extra)
            if len(closure)==len(graph):
                assert observed==sum(1<<d for d in exact)
            if any(all(apply(p,a,k)==b for a,b,k in readings) for p in keys):
                assert common
            vectors += 1
    return vectors


def apply(p,a,k):
    seq = p if k>=0 else [p.index(x) for x in range(len(p))]
    for _ in range(abs(k)):
        a = seq[a]
    return a


def evaluate(a,b,cost,n=83):
    shape = unbounded.bounds(a,b)
    potential,length = shape['distance'],shape['lengths']
    N,M = len(a),len(b)

    @lru_cache(None)
    def branches(i,j,remaining):
        if remaining==0:
            return int(potential[i][j]==0),[]
        if remaining<potential[i][j] or N+M-i-j<remaining:
            return 0,[]
        result,total = [],0
        for width in range(length[i][j]+1):
            arcs = []
            for x,y in KINDS:
                I,J = i+width+x,j+width+y
                if I<=N and J<=M:
                    count = branches(I,J,remaining-1)[0]
                    if count:
                        arcs.append((I,J,count,x,y))
                        total += count
            if arcs:
                result.append((width,arcs))
        return total,result

    paths = branches(0,0,cost)[0]
    readings, edits, samples = [],[],{}
    tested = covered = common = same_cycle = phased = eliminated = 0
    total_phases = 0
    until = monotonic()+SECONDS

    def visit(i,j,remaining):
        nonlocal tested,covered,common,same_cycle,phased,eliminated,total_phases
        if tested>=NODES or (tested&255)==0 and monotonic()>=until:
            return True
        tested += 1
        if remaining==0:
            compare = readings+[(a[i+k],b[j+k],j-i) for k in range(N-i)]
            compatible, shifts = supported_phases(compare,n)
            covered += 1
            common += compatible
            same_cycle += bool(shifts&1)
            phased += bool(shifts)
            total_phases |= shifts
            for event,name in ((compatible,'common'),(shifts&1,'same_cycle'),(shifts,'phased')):
                if event and name not in samples:
                    samples[name] = dict(edits=edits.copy(),phase_candidates=[
                        k for k in range(n) if shifts & (1<<k)])
            return False
        anchor = len(readings)
        options = branches(i,j,remaining)[1]
        for idx,(width,arcs) in enumerate(options):
            readings.extend((a[i+k],b[j+k],j-i) for k in range(len(readings)-anchor,width))
            compatible,shifts = supported_phases(readings,n)
            if not compatible and not shifts:
                count = sum(c for _,later in options[idx:] for _,_,c,_,_ in later)
                eliminated += count
                covered += count
                break
            for I,J,_c,x,y in arcs:
                edits.append((I-x,J-y,x,y))
                if visit(I,J,remaining-1):
                    return True
                edits.pop()
        del readings[anchor:]
        return False

    capped = bool(paths) and visit(0,0,cost)
    assert covered<=paths and (capped or covered==paths)
    return dict(paths=paths,covered=covered,nodes=tested,pruned=eliminated,common=common,
                common_cycle=same_cycle,phased_cycle=phased,capped=capped,samples=samples,
                phase_union=[k for k in range(n) if total_phases&(1<<k)])


def control():
    rng = Random(1228004)
    original = rng.sample(range(83),83)
    codes = [rng.randrange(13) for _ in range(71)]
    b = codes.copy()
    insertions = (7,24,43)
    for at in insertions:
        b.insert(at,rng.randrange(13))
    matched = [t for t in range(len(b)) if t not in insertions]
    out = []
    for phase in (0,29):
        a1 = [original[(k+x)%83] for k,x in enumerate(codes)]
        b1 = [original[(k+x+phase)%83] for k,x in enumerate(b)]
        seen = [(a1[i],b1[j],j-i) for i,j in enumerate(matched)]
        common, ph = supported_phases(seen,83)
        assert bool(ph & (1<<phase))
        if phase==0:
            assert common
        check = evaluate(a1,b1,len(insertions))
        assert phase in check['phase_union'] and not check['capped']
        out.append(dict(phase=phase,result=check,
                        cipher_sha256=sha256(json.dumps((a1,b1)).encode()).hexdigest(),
                        key_sha256=sha256(bytes(original)).hexdigest()))
    return out


def task(args):
    pair,start,cost,rows = args
    result = evaluate(*rows,cost)
    return dict(pair=pair,offset=start,edits=cost,**result)


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full = json.loads(blob)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    previous = (PRIOR/'slack.json').read_bytes()
    assert json.loads(previous)['corpus_sha256']==sha256(blob).hexdigest()
    check = tested_phases()
    plants = control()
    print('controls',check,[p['phase'] for p in plants],flush=True)
    results = []
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        jobs = [pool.submit(task,(p,start,cost,[full[name][start:] for name in p]))
                for p,start,cost in CASES]
        for completed in as_completed(jobs):
            r = completed.result()
            results.append(r)
            print({k:v for k,v in r.items() if k!='samples'},flush=True)
    receipt = dict(corpus_sha256=sha256(blob).hexdigest(),
                   prior_sha256=sha256(previous).hexdigest(),
                   code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                   suffix_sha256=sha256(OLD.read_bytes()).hexdigest(),
                   config=dict(nodes=NODES,seconds=SECONDS,workers=WORKERS),
                   tiny=check,controls=plants,trials=sorted(results,key=lambda r:(r['pair'],r['offset'],r['edits'])))
    (HERE/'result.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
