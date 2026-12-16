"""N67 exact bounded root-pinned biclique decision, only a clock necessity."""
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def bits(mask):
    result = []
    while mask:
        bit = mask & -mask
        result.append(bit.bit_length() - 1)
        mask ^= bit
    return result


def graph(raw, n):
    g = [0] * n
    for t in range(max(map(len, raw.values()))):
        column = {row[t] for row in raw.values() if t < len(row)}
        mask = sum(1 << v for v in column)
        for v in column:
            g[v] |= mask & ~(1 << v)
    h = [((1 << n) - 1) & ~(g[v] | (1 << v)) for v in range(n)]
    return g, h


def search(h, a, b, limit=1000000):
    n = len(h)
    counters = dict(nodes=0, branches=0, core_rounds=0, cardinality_prunes=0, core_prunes=0, solutions=0, limit_hits=0)
    transcript = hashlib.sha256()
    witness = None
    def event(value):
        transcript.update(json.dumps(value, separators=(',', ':')).encode() + b'\n')
    def visit(selected, candidates, common, need):
        nonlocal witness
        if counters['nodes'] >= limit:
            counters['limit_hits'] += 1
            event(['budget', selected, candidates, bits(common), need])
            return 'UNKNOWN_BUDGET'
        counters['nodes'] += 1
        event(['enter', selected, candidates, bits(common), need])
        if need == 0:
            if common.bit_count() >= b:
                counters['solutions'] += 1
                witness = {'A': selected, 'B': bits(common)[:b]}
                event(['sat', witness['A'], witness['B']])
                return 'SAT_NECESSARY_HOLE'
            counters['cardinality_prunes'] += 1
            event(['cardinality'])
            return 'UNSAT_PINNED_HOLE'
        if len(candidates) < need or common.bit_count() < b:
            counters['cardinality_prunes'] += 1
            event(['cardinality'])
            return 'UNSAT_PINNED_HOLE'
        while True:
            new_candidates = [v for v in candidates if (h[v] & common).bit_count() >= b]
            allowed = sum(1 << v for v in new_candidates)
            new_common = sum(1 << v for v in bits(common) if (h[v] & allowed).bit_count() >= need)
            counters['core_rounds'] += 1
            event(['reduce', new_candidates, bits(new_common)])
            if len(new_candidates) < need or new_common.bit_count() < b:
                counters['core_prunes'] += 1
                event(['core'])
                return 'UNSAT_PINNED_HOLE'
            if new_candidates == candidates and new_common == common:
                break
            candidates, common = new_candidates, new_common
        for i, vertex in enumerate(candidates):
            counters['branches'] += 1
            status = visit(selected + [vertex], candidates[i + 1:], common & h[vertex], need - 1)
            if status != 'UNSAT_PINNED_HOLE':
                return status
        event(['exhaust'])
        return 'UNSAT_PINNED_HOLE'
    status = visit([0], list(range(1, n)), h[0], a - 1)
    return {'n': n, 'a': a, 'b': b, 'root': 0, 'limit': limit, 'status': status,
            'witness': witness, 'counters': counters, 'transcript_sha256': transcript.hexdigest(),
            'complement_sha256': digest([bits(x) for x in h])}


def assess(raw, n=83, cap=30, limit=1000000):
    total = n - 2 * cap + 2
    a, b = total // 2, total - total // 2
    g, h = graph(raw, n)
    return {'n': n, 'cap': cap, 'a': a, 'b': b, 'root': 0, 'prefix_sha256': digest(raw),
            'graph_sha256': digest([bits(x) for x in g]), 'prefix_cells': sum(map(len, raw.values())),
            'decision': search(h, a, b, limit)}
