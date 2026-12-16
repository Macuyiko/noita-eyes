from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import monotonic

from probe import HERE, KINDS, NODES, SECONDS, supported_phases, unbounded


def backward(a,b,cost,alphabet=83):
    a,b = a[::-1],b[::-1]
    n,m = len(a),len(b)
    orig_offset = m-n
    bounds = unbounded.bounds(a,b)
    usable,best = bounds['lengths'],bounds['distance']

    @lru_cache(None)
    def routes(i,j,k):
        if k==0:
            return int(best[i][j]==0),()
        if k<best[i][j] or n-i+m-j<k:
            return 0,()
        children, count = [],0
        for width in range(usable[i][j]+1):
            here = []
            for x,y in KINDS:
                I,J = i+width+x,j+width+y
                if I<=n and J<=m:
                    value = routes(I,J,k-1)[0]
                    if value:
                        here.append((I,J,value,x,y))
                        count += value
            if here:
                children.append((width,here))
        return count,children

    data, steps = [],[]
    tested = covered = pruned = common_total = phase_total = 0
    mask_union = 0
    witnesses = {}
    all_paths = routes(0,0,cost)[0]
    deadline = monotonic()+SECONDS

    def act(i,j,remaining):
        nonlocal tested,covered,pruned,common_total,phase_total,mask_union
        if tested>=NODES or (tested&255)==0 and monotonic()>=deadline:
            return True
        tested += 1
        offset = orig_offset-j+i
        if not remaining:
            assert n-i==m-j
            tail = [(a[i+k],b[j+k],offset) for k in range(n-i)]
            common, phases = supported_phases(data+tail,alphabet)
            covered += 1
            common_total += common
            phase_total += bool(phases)
            mask_union |= phases
            for name,valid in (('common',common),('phased',phases)):
                if valid and name not in witnesses:
                    witnesses[name] = list(reversed(steps))
            return False
        restore = len(data)
        children = routes(i,j,remaining)[1]
        for ix,(width,options) in enumerate(children):
            for t in range(len(data)-restore,width):
                data.append((a[i+t],b[j+t],offset))
            common, phases = supported_phases(data,alphabet)
            if not common and not phases:
                pruned_now = sum(count for _,choices in children[ix:] for _,_,count,_,_ in choices)
                covered += pruned_now
                pruned += pruned_now
                break
            for I,J,_,x,y in options:
                steps.append((n-I,m-J,x,y))
                if act(I,J,remaining-1):
                    return True
                steps.pop()
        del data[restore:]
        return False

    capped = bool(all_paths) and act(0,0,cost)
    assert covered<=all_paths and (capped or covered==all_paths)
    return dict(paths=all_paths,covered=covered,nodes=tested,pruned=pruned,
                common=common_total,phased_cycle=phase_total,capped=capped,
                phase_union=[i for i in range(alphabet) if mask_union&(1<<i)],witnesses=witnesses)


def controls():
    rng = Random(1228007)
    deck = rng.sample(range(37),37)
    w = [rng.randrange(9) for _ in range(48)]
    z = w[:12]+[3]+w[12:20]+[5]+w[20:]
    output = []
    for phase in (0,9):
        first = [deck[(i+c)%37] for i,c in enumerate(w)]
        second = [deck[(i+c+phase)%37] for i,c in enumerate(z)]
        check = backward(first,second,2,37)
        assert not check['capped'] and phase in check['phase_union']
        if phase==0:
            assert check['common']
        output.append(dict(phase=phase,paths=check['paths'],covered=check['covered'],
                      ciphertext_sha256=sha256(json.dumps((first,second)).encode()).hexdigest(),
                      key_sha256=sha256(bytes(deck)).hexdigest()))
    return output


def task(args):
    record,a,b = args
    result = backward(a,b,record['edits'])
    assert result['paths']==record['paths']
    return dict(pair=record['pair'],offset=record['offset'],edits=record['edits'],**result)


def main():
    raw = (HERE/'next.json').read_bytes()
    forward = json.loads(raw)
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)['full']
    assert sum(map(len,corpus.values()))==1036
    checked = controls()
    cases = [r for r in forward['trials'] if r['capped']]
    assert len(cases)==2
    jobs = [(r,*(corpus[n][r['offset']:] for n in r['pair'])) for r in cases]
    results = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for pending in as_completed([pool.submit(task,t) for t in jobs]):
            result = pending.result()
            results.append(result)
            print(result,flush=True)
    report = dict(corpus_sha256=sha256(blob).hexdigest(),
                  prior_sha256=sha256(raw).hexdigest(),
                  source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  controls=checked,trials=sorted(results,key=lambda r:r['pair']))
    (HERE/'reverse.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
