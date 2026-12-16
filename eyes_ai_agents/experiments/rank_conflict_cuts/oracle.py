import itertools
import json
from pathlib import Path
import random


def classes_for(blocks):
    return {x:b for b,block in enumerate(blocks) for x in block}


def satisfies(cube,classes,n):
    return all((classes[c[1]] == n if c[0] == 'aux' else classes[c[1]] == classes[c[2]]) == c[-1] for c in cube)


def conflicts(row,blocks,anchor,pairs):
    n = len(blocks)-1; classes = classes_for(blocks)
    assert classes[row[anchor]] < n
    cache = {}
    def carrier(t):
        if t in cache:
            return cache[t]
        conditions = {('aux',row[anchor],False)}
        aux = classes[row[t]] == n
        conditions.add(('aux',row[t],aux))
        if aux:
            result = (None,frozenset(conditions))
        else:
            previous = None
            for s in range(t-1,anchor-1,-1):
                a,b = sorted((row[s],row[t]))
                equal = classes[a] == classes[b]
                if a != b:
                    conditions.add(('eq',a,b,equal))
                if equal:
                    previous = s; break
            if previous is None:
                result = (row[t],frozenset(conditions))
            else:
                u = previous+1
                while True:
                    is_aux = classes[row[u]] == n
                    conditions.add(('aux',row[u],is_aux))
                    if not is_aux:
                        break
                    u += 1
                assert u < t
                label,prior = carrier(u)
                assert label is not None
                result = (label,frozenset(conditions)|prior)
        cache[t] = result
        return result
    results = []
    for t,u in pairs:
        a,first = carrier(t); b,second = carrier(u)
        if a is None and b is None:
            continue
        if a is not None and b is not None and classes[a] == classes[b]:
            continue
        cube = first|second
        if a is not None and b is not None:
            x,y = sorted((a,b)); assert x != y
            cube = cube|{('eq',x,y,False)}
        cube = sorted(cube)
        assert satisfies(cube,classes,n)
        results.append({'anchor':anchor,'positions':[t,u],'terminal_labels':[a,b],'cube':cube})
    # Keep all conflict records, but fit only distinct non-subsumed clauses.
    selected = []
    for r in sorted(results,key=lambda r:(len(r['cube']),r['cube'],r['positions'])):
        tests = set(map(tuple,r['cube']))
        if not any(set(map(tuple,q['cube'])) <= tests for q in selected):
            selected.append(r)
    return {'status':'RANK_CONFLICT' if results else 'RANK_COMPATIBLE',
            'conflicts':results,'selected':selected}


def physical(row,blocks,anchor,pairs):
    n = len(blocks)-1; classes = classes_for(blocks)
    root = classes[row[anchor]]
    assert root < n
    initial = [root]+[b for b in range(n) if b != root]
    deck = initial[:]; ranks = {}
    for t in range(anchor+1,max(max(pair) for pair in pairs)+1):
        b = classes[row[t]]
        if b == n:
            ranks[t] = n
        else:
            slot = deck.index(b)
            if slot == 0:
                return None
            ranks[t] = initial[slot]
            deck[0],deck[slot] = deck[slot],deck[0]
    return {tuple(pair) for pair in pairs if ranks[pair[0]] != ranks[pair[1]]}


def tiny():
    partitions = []
    def match(rest):
        if not rest:
            yield []; return
        a = rest[0]
        for b in rest[1:]:
            for tail in match([x for x in rest if x not in (a,b)]):
                yield [[a,b]]+tail
    for aux in itertools.combinations(range(8),2):
        for normal in match(sorted(set(range(8))-set(aux))):
            partitions.append(normal+[list(aux)])
    assert len(partitions) == 420
    rng = random.Random(712); fixtures = []; validations = cubes_total = 0
    for j in range(8):
        deck = rng.sample(range(3),3)
        word = [1]+[rng.randrange(1,5) for _ in range(8)]
        row = [7]
        for p in word:
            if p >= 3:
                row.append(6+p-3)
            else:
                row.append(2*deck[p]+rng.randrange(2))
                deck[0],deck[p] = deck[p],deck[0]
        pairs = [(2,6),(3,7),(4,8)]
        legal = []
        for blocks in partitions:
            classes = classes_for(blocks)
            if classes[row[1]] == 3:
                continue
            bad = physical(row,blocks,1,pairs)
            if bad is not None:
                legal.append((blocks,bad))
        proofs = []
        for blocks,bad in legal:
            result = conflicts(row,blocks,1,pairs)
            assert {tuple(r['positions']) for r in result['conflicts']} == bad
            proofs.extend(result['selected'])
        unique = {json.dumps(r,sort_keys=True):r for r in proofs}
        for r in unique.values():
            cubes_total += 1
            for blocks,bad in legal:
                if satisfies(r['cube'],classes_for(blocks),3):
                    assert tuple(r['positions']) in bad
                validations += 1
        fixtures.append({'row':row,'pairs':pairs,'legal_partitions':len(legal),'proofs':list(unique.values())})
    return {'partition_universe':420,'fixtures':fixtures,'cube_count':cubes_total,'alternative_validations':validations}
