"""N50 fresh orbit-activated plants and fixed runtime/tiny fixtures."""
import hashlib
import random

from encoding import ROOT, base, digest, prefix, sha

NAMES, LENGTHS = base.NAMES, base.LENGTHS


def seed(role, i, H=None):
    return int.from_bytes(hashlib.sha256(f'N50|2026102850|{role}|{i}|{H}'.encode()).digest()[:4], 'big') & 2147483647


def boolean_cases():
    result = []
    for i in range(64):
        rng, cnf = random.Random(seed('boolean', i)), []
        for _ in range(12):
            variables = rng.sample(range(1, 7), 3)
            cnf.append([v * rng.choice((-1, 1)) for v in variables])
        result.append(cnf)
    return result


def tiny_inputs():
    rng, result = random.Random(seed('tiny', 0)), []
    for i in range(64):
        if i < 32:
            plant = base.sample('tiny', i, 5, 2, {str(j): 12 for j in range(3)}, rng)
            raw = plant['raw']
        else:
            plant, raw = None, {}
            for j in range(3):
                row = [rng.randrange(5)]
                for _ in range(11):
                    row.append(rng.choice([c for c in range(5) if c != row[-1]]))
                raw[str(j)] = row
        result.append({'index': i, 'raw': raw, 'truth': plant})
    return result


def plant(i):
    rng = random.Random(seed('plant', i))
    initial = rng.sample(range(83), 83)
    R = [0] + rng.sample(range(1, 83), 82)
    todo, cycles = set(range(1, 83)), []
    while todo:
        p, cycle = min(todo), []
        while p not in cycle:
            cycle.append(p)
            todo.remove(p)
            p = R[p]
        cycles.append(cycle)
    if len(cycles) > 26:
        return {'index': i, 'initial': initial, 'R': R, 'cycles': cycles, 'status': 'UNKNOWN_UNAVAILABLE_PLANT'}
    active = [rng.choice(cycle) for cycle in cycles]
    active += rng.sample(sorted(set(range(1, 83)) - set(active)), 26 - len(active))
    codes = {name: [rng.choice(active) for _ in range(n)] for name, n in zip(NAMES, LENGTHS)}
    raw = {name: base.encode(row, initial, R) for name, row in codes.items()}
    return {'index': i, 'initial': initial, 'R': R, 'cycles': cycles, 'selectors': active, 'codes': codes,
            'raw': raw, 'status': 'AVAILABLE'}
