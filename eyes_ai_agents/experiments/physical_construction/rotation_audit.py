from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def oriented(block,sign):
    a,b,c = sorted(block)
    return [a,c,b] if sign else [a,b,c]


def equation_rank(constraints):
    basis = {}
    for e in constraints:
        row = (1 << e['source']) ^ (1 << e['target'])
        rhs = e['parity']
        while row:
            pivot = row.bit_length()-1
            if pivot not in basis:
                basis[pivot] = row,rhs
                break
            old,value = basis[pivot]
            row ^= old; rhs ^= value
        if not row and rhs:
            return len(basis),False
    return len(basis),True


def all_orientations(blocks,maps,quotients):
    count = 0
    for choices in itertools.product((0,1),repeat=len(blocks)-1):
        orders = [oriented(block,sign) for block,sign in zip(blocks[:-1],choices)]
        valid = True
        for m,q in zip(maps,quotients,strict=True):
            for b,source in enumerate(orders):
                target = orders[q[b]]
                if not any(all(x not in m or m[x] == target[(j+d)%3] for j,x in enumerate(source)) for d in range(3)):
                    valid = False
                    break
            if not valid:
                break
        count += valid
    return count


def check(blocks,maps,q,fit):
    n = len(blocks)-1
    total = sum(map(len,blocks))
    assert sorted(x for b in blocks for x in b) == list(range(total))
    assert list(map(len,blocks)) == [3]*n+[2]
    expected = []
    for j,(m,p) in enumerate(zip(maps,q,strict=True)):
        assert len(set(m.values())) == len(m)
        assert sorted(p[:-1]) == list(range(n)) and p[-1] == n
        for b in range(n):
            source,target = sorted(blocks[b]),sorted(blocks[p[b]])
            known = {x:m[x] for x in source if x in m}
            assert set(known.values()) <= set(target)
            possible_parities = set()
            for image in itertools.permutations(target):
                d = dict(zip(source,image))
                if all(d[x] == y for x,y in known.items()):
                    indices = tuple(target.index(y) for y in image)
                    possible_parities.add(0 if indices in ((0,1,2),(1,2,0),(2,0,1)) else 1)
            if len(known) < 2:
                assert possible_parities == {0,1}
            else:
                assert len(possible_parities) == 1
                expected.append((j,b,p[b],next(iter(possible_parities))))
    actual = [(e['operator'],e['source'],e['target'],e['parity']) for e in fit['constraints']]
    assert expected == actual
    if fit['status'] == 'ORIENTATION_CONTRADICTION':
        degrees,parity = Counter(),0
        for index in fit['odd_xor_cycle']:
            e = fit['constraints'][index]
            degrees[e['source']] += 1; degrees[e['target']] += 1
            parity ^= e['parity']
        assert parity == 1 and all(value%2 == 0 for value in degrees.values())
        return 0
    assert fit['status'] == 'ROTATION_COMPATIBLE'
    signs = fit['signs']
    assert len(signs) == n and all(s in (0,1) for s in signs)
    assert all(signs[a]^signs[b] == e for _,a,b,e in expected)
    successor = fit['successor']
    assert sorted(successor) == list(range(total))
    assert [x for x in range(total) if successor[x] == x] == sorted(blocks[-1])
    assert all(successor[successor[successor[x]]] == x for x in range(total))
    for block,sign in zip(blocks[:-1],signs,strict=True):
        cycle = oriented(block,sign)
        assert all(successor[x] == cycle[(j+1)%3] for j,x in enumerate(cycle))
    for j,(m,p,perm) in enumerate(zip(maps,q,fit['permutations'],strict=True)):
        assert sorted(perm) == list(range(total))
        assert all(perm[x] == y for x,y in m.items())
        assert all(successor[perm[x]] == perm[successor[x]] for x in range(total))
        for b in range(n):
            a,c = oriented(blocks[b],signs[b]),oriented(blocks[p[b]],signs[p[b]])
            d = fit['rotations'][j][b]
            assert d in (0,1,2) and all(perm[x] == c[(i+d)%3] for i,x in enumerate(a))
    return len(fit['permutations'])


