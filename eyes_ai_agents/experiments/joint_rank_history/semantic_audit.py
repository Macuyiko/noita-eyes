from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import rotation_audit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def flat(state):
    return [3*c+(o+k)%3 for c,o in state for k in range(3)]+[81,82]


def encode(word,initial,chart):
    a = flat(initial); out = []
    for selector in word:
        head = selector+3
        out.append(chart[a[head]])
        if head < 81:
            start = head-head%3
            packet,pivot = a[start:start+3],a[:3]
            a[:3],a[start:start+3] = packet[1:]+packet[:1],pivot
    return out,a


def legal(panels,blocks):
    classes = {x:j for j,b in enumerate(blocks) for x in b}
    for row in panels.values():
        normal = [classes[x] for x in row[1:] if classes[x] != len(blocks)-1]
        if any(x == y for x,y in zip(normal,normal[1:])):
            return False
    return True


def fit_check(name,panels,maps,fit,k):
    assert fit['seed'] == 708 and fit['hints'] == 0 and fit['workers'] == (1 if k == 2 else 16)
    assert sha(HERE/f'{name}.log') == fit['log_sha256']
    # Enumerate all intervals, rather than producer's early-stopping loop.
    guards = set()
    for row in panels.values():
        for p in range(1,len(row)-1):
            for q in range(p+1,len(row)):
                interior = set(row[p+1:q])
                if len(interior) <= 2:
                    a,b = sorted((row[p],row[q]))
                    guards.add((a,b,tuple(sorted(interior))))
    guards = sorted(guards)
    assert len(guards) == fit['temporal_guards']
    assert hashlib.sha256(json.dumps(guards,separators=(',',':')).encode()).hexdigest() == fit['guards_sha256']
    entries = []
    for j,(name,start,end,other,offset) in enumerate(fit['windows']):
        for p in range(1,start):
            for q in range(1,offset):
                gap = sorted(set(panels[name][p+1:start])|set(panels[other][q+1:offset]))
                if len(gap) <= 2:
                    entries.append([j,p,q,panels[name][p],panels[other][q],gap])
    assert sorted(entries) == sorted(fit['entry_guards'])
    if fit['status'] not in ('OPTIMAL','FEASIBLE'):
        return False
    blocks = fit['blocks']
    assert list(map(len,blocks)) == [3]*k+[2]
    classes = {int(x):v for x,v in fit['classes'].items()}
    assert sorted(x for block in blocks for x in block) == list(range(3*k+2))
    assert all(classes[x] == b for b,block in enumerate(blocks) for x in block)
    assert legal(panels,blocks)
    entry_check(panels,blocks,fit['block_actions'],fit['windows'])
    rank_check(panels,blocks,maps,fit['rank_histories'])
    assert all(classes[a] != classes[b] or classes[a] == k or any(classes[x] != k for x in interior) for a,b,interior in guards)
    for m,q,p in zip(maps,fit['block_actions'],fit['permutations'],strict=True):
        assert sorted(q[:-1]) == list(range(k)) and q[-1] == k
        assert sorted(p) == list(range(3*k+2))
        assert all(p[x] == y and classes[y] == q[classes[x]] for x,y in m.items())
        assert all(p[x] == x for x in blocks[-1])
        for b,block in enumerate(blocks):
            assert {p[x] for x in block} == set(blocks[q[b]])
    key = {key:fit[key] for key in ('blocks','block_actions','permutations')}
    assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest() == fit['witness_sha256']
    return True


def entry_check(panels,blocks,actions,windows):
    classes = {x:j for j,block in enumerate(blocks) for x in block}
    n = len(blocks)-1
    records = []
    for j,(a,s,e,b,t) in enumerate(windows):
        first = [(p,classes[x]) for p,x in enumerate(panels[a][:s]) if p >= 1 and classes[x] != n]
        second = [(p,classes[x]) for p,x in enumerate(panels[b][:t]) if p >= 1 and classes[x] != n]
        assert first and second
        p,x = first[-1]; q,y = second[-1]
        assert actions[j][x] == y
        records.append([j,a,p,b,q,x,y])
    return records


def rank_check(panels,blocks,maps,histories):
    n = len(blocks)-1
    classes = {x:j for j,block in enumerate(blocks) for x in block}
    forced = {x for m in maps for a,b in m.items() if a != b for x in (a,b)}
    for h in histories:
        row = panels[h['name']]
        assert h['name'] == 'E2'
        assert h['ties'] == [[40+k,75+k] for k in range(31)]
        anchor = max(p for p in range(1,40) if row[p] in forced)
        assert h['anchor'] == anchor
        root = classes[row[anchor]]
        assert root < n
        initial = [root]+[c for c in range(n) if c != root]
        deck = initial[:]; trace = {}
        for t in range(anchor+1,106):
            c = classes[row[t]]
            if c == n:
                trace[t] = n
            else:
                slot = deck.index(c)
                assert slot > 0
                trace[t] = initial[slot]
                deck[0],deck[slot] = deck[slot],deck[0]
        assert trace == {int(t):v for t,v in h['trace'].items()}
        assert all(trace[a] == trace[b] for a,b in h['ties'])


