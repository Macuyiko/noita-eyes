from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

from probe import CASES, HERE, OLD, PRIOR, supported_phases
from next_budget import CASES as FURTHER

sys.path.insert(0,str(PRIOR))
from audit import all_path_counts


def digest(blob):
    return sha256(blob).hexdigest()


def reference_phase(observations, phase):
    graph = defaultdict(list)
    for a,b,d in observations:
        val = (d+phase)%83
        graph[a].append((b,val))
        graph[b].append((a,-val))
    used = set()
    for start in graph:
        if start in used:
            continue
        positions = {start:0}
        pending = [start]
        while pending:
            a = pending.pop()
            for b,step in graph[a]:
                want = (positions[a]+step)%83
                if b in positions and positions[b]!=want:
                    return False
                if b not in positions:
                    positions[b] = want
                    pending.append(b)
        if len(set(positions.values()))!=len(positions):
            return False
        used.update(positions)
    return True


def crosscheck():
    rng = Random(1228016)
    num_tests = 0
    for case in range(240):
        order = rng.sample(range(83),83)
        phase = rng.randrange(83)
        if case%2:
            obs = [(x:=rng.randrange(83),order[(order.index(x)+(d:=rng.randrange(-10,11))+phase)%83],d)
                   for _ in range(rng.randrange(1,50))]
        else:
            obs = [(rng.randrange(15),rng.randrange(15),rng.randrange(-25,26))
                   for _ in range(rng.randrange(1,20))]
        _, observed = supported_phases(obs,83)
        direct = sum(1<<d for d in range(83) if reference_phase(obs,d))
        assert observed==direct
        num_tests += 83
    return num_tests


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)['full']
    assert sum(map(len,corpus.values()))==1036
    blobs = [(HERE/f'{name}.json').read_bytes() for name in ('result','next','reverse')]
    first, next_, reverse = map(json.loads,blobs)
    assert first['corpus_sha256']==reverse['corpus_sha256']==digest(blob)
    assert first['prior_sha256']==digest((PRIOR/'slack.json').read_bytes())
    assert first['suffix_sha256']==digest(OLD.read_bytes())
    assert first['code_sha256']==digest((HERE/'probe.py').read_bytes())
    assert next_['code_sha256']==digest((HERE/'next_budget.py').read_bytes())
    assert reverse['source_sha256']==digest((HERE/'reverse.py').read_bytes())
    assert next_['prior_sha256']==digest(blobs[0]) and reverse['prior_sha256']==digest(blobs[1])

    def key(r):
        return tuple(r['pair']),r['offset'],r['edits']

    assert set(map(key,first['trials']))==set(CASES)
    assert set(map(key,next_['trials']))==set(FURTHER)
    fwd = {key(r):r for r in next_['trials'] if r['capped']}
    assert set(map(key,reverse['trials']))==set(fwd)
    totals, outcomes = {},{}
    for r in first['trials']+next_['trials']+reverse['trials']:
        pair,offset,k = key(r)
        group = pair,offset
        if group not in totals:
            rows = [corpus[p][offset:] for p in pair]
            maxima = [limit for p,s,limit in CASES+FURTHER if (p,s)==group]
            totals[group] = all_path_counts(*rows,max(maxima))
        assert r['paths']==totals[group][k]
        assert r['covered']<=r['paths']
        assert r['covered']==r['paths'] or r['capped']
        if not r['capped']:
            outcomes[key(r)] = dict(status='NO' if not (r['common'] or r['phased_cycle']) else 'FIT',
                                    paths=r['paths'])
        elif key(r) not in outcomes:
            outcomes[key(r)] = dict(status='CAP',paths=r['paths'])
    report = dict(receipts=list(map(digest,blobs)),phase_oracle_checks=crosscheck(),
                  outcomes=[dict(pair=k[0],offset=k[1],edits=k[2],**row)
                            for k,row in sorted(outcomes.items())])
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
