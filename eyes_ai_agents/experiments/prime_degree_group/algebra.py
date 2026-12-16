"""Finite permutation operations for the frozen N35 algebraic checks only."""
from collections import deque


def compose(a, b):
    return tuple(a[x] for x in b)


def inverse(p):
    result = [0] * len(p)
    for x, y in enumerate(p):
        result[y] = x
    return tuple(result)


def history(operations, word):
    p = tuple(range(len(operations[0])))
    for s in word:
        p = compose(p, operations[s])
    return p


def outputs(deck, operations, word):
    state = tuple(deck)
    result = []
    for s in word:
        state = compose(state, operations[s])
        result.append(state[0])
    return result


def close_group(generators, limit=5040):
    identity = tuple(range(len(generators[0])))
    seen, queue = {identity}, deque([identity])
    while queue:
        current = queue.popleft()
        for g in generators:
            p = compose(current, g)
            if p not in seen:
                seen.add(p)
                queue.append(p)
                assert len(seen) <= limit, 'UNKNOWN_GROUP_BUDGET'
    return sorted(seen)


def orbits(group):
    remaining = set(range(len(group[0])))
    result = []
    while remaining:
        point = min(remaining)
        orbit = sorted({p[point] for p in group})
        result.append(orbit)
        remaining -= set(orbit)
    return result


def factor_adjacent(target):
    state = list(range(len(target)))
    word = []
    for i, value in enumerate(target):
        at = state.index(value)
        while at > i:
            state[at - 1], state[at] = state[at], state[at - 1]
            word.append(at - 1)
            at -= 1
    assert state == list(target)
    return word
