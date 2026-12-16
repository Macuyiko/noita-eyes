"""Exact independent-block proposals; strict ORIGINAL entropy-product ascent."""
import hashlib
import json
import math
import random
import time
from collections import Counter


def edges_from(raw):
    edges = Counter()
    for row in raw.values():
        previous = 0
        for card in row:
            edges[previous, card] += 1
            previous = card
    assert all(x != y for x, y in edges), 'nonzero increments cannot fit self-loops'
    return sorted((x, y, w) for (x, y), w in edges.items())


def histogram(edges, q):
    n = len(q)
    result = [0] * n
    for x, y, w in edges:
        result[(q[y] - q[x]) % n] += w
    assert result[0] == 0
    return result


def product(hist):
    return math.prod(c ** c for c in hist if c)


def adjacency(edges, n):
    graph = [set() for _ in range(n)]
    for x, y, _ in edges:
        graph[x].add(y)
        graph[y].add(x)
    return graph


def block_from(order, graph):
    block = []
    for b in order:
        if all(other not in graph[b] for other in block):
            block.append(b)
            if len(block) == 8:
                break
    return sorted(block)


def costs(edges, q, hist, block):
    n = len(q)
    assert len(block) == len(set(block)) and 0 < len(block) <= 8
    assert all(2 <= b < n for b in block)
    members = set(block)
    assert all(not (x in members and y in members) for x, y, _ in edges), 'internal edge'
    positions = sorted(q[b] for b in block)
    rows = []
    for b in block:
        incident = [(x, y, w) for x, y, w in edges if x == b or y == b]
        row = []
        for position in positions:
            value = 1
            for x, y, weight in incident:
                d = (q[y] - position) % n if x == b else (position - q[x]) % n
                value *= (hist[d] + 1) ** weight
            row.append(value)
        rows.append(row)
    return positions, rows


def assignment(matrix):
    """Forward subset DP with exact products and lexicographic column ties."""
    m = len(matrix)
    assert 0 < m <= 8 and all(len(row) == m and min(row) > 0 for row in matrix)
    size = 1 << m
    best, paths = [0] * size, [None] * size
    best[0], paths[0] = 1, ()
    transitions = 0
    for mask in range(size - 1):
        row = mask.bit_count()
        for column in range(m):
            if not (mask >> column & 1):
                transitions += 1
                target = mask | 1 << column
                score = best[mask] * matrix[row][column]
                path = paths[mask] + (column,)
                if score > best[target] or (score == best[target] and path < paths[target]):
                    best[target], paths[target] = score, path
    assert transitions == m * (1 << (m - 1))
    return paths[-1], best[-1], size, transitions


def fit(raw, seed, restarts=8, proposals=1000, n=83, safety_seconds=600):
    edges = edges_from(raw)
    graph = adjacency(edges, n)
    begun = time.monotonic()
    records = []
    for restart in range(restarts):
        if safety_seconds is not None and time.monotonic() - begun >= safety_seconds:
            break
        rng = random.Random(seed + 1000 * restart)
        q = [0, 1] + rng.sample(range(2, n), n - 2)
        counts = histogram(edges, q)
        current = product(counts)
        initial_q, initial_value = q.copy(), current
        checksum = hashlib.sha256()
        sizes, accepted_sizes, moved_sizes = Counter(), Counter(), Counter()
        dp_states = dp_transitions = 0
        for step in range(proposals):
            order = list(range(2, n))
            rng.shuffle(order)
            block = block_from(order, graph)
            positions, matrix = costs(edges, q, counts, block)
            columns, conditional, states, transitions = assignment(matrix)
            candidate = q.copy()
            for b, column in zip(block, columns):
                candidate[b] = positions[column]
            candidate_counts = histogram(edges, candidate)
            value = product(candidate_counts)
            accepted = value > current
            moved = sum(a != b for a, b in zip(q, candidate))
            event = [step, block, positions, list(columns), str(conditional), candidate_counts, str(value), accepted]
            checksum.update((json.dumps(event, separators=(',', ':')) + '\n').encode())
            sizes[len(block)] += 1
            dp_states += states
            dp_transitions += transitions
            if accepted:
                accepted_sizes[len(block)] += 1
                moved_sizes[moved] += 1
                q, counts, current = candidate, candidate_counts, value
        records.append({'restart': restart, 'seed': seed + 1000 * restart,
                        'initial_q': initial_q, 'initial_product': str(initial_value),
                        'q': q, 'histogram': counts, 'product': str(current),
                        'proposals': proposals, 'dp_states': dp_states, 'dp_transitions': dp_transitions,
                        'block_sizes': dict(sorted(sizes.items())),
                        'accepted_block_sizes': dict(sorted(accepted_sizes.items())),
                        'accepted_moved_labels': dict(sorted(moved_sizes.items())),
                        'proposal_stream_sha256': checksum.hexdigest()})
    # JSON round-trip fixes count-key representation for exact independent replay.
    records = json.loads(json.dumps(records))
    selected = max(range(len(records)), key=lambda r: int(records[r]['product'])) if records else None
    complete = len(records) == restarts
    return {'status': 'FINISHED' if complete else 'UNKNOWN_SAFETY_LIMIT', 'seed': seed,
            'requested_restarts': restarts, 'requested_proposals_per_restart': proposals,
            'restarts': records, 'selected_restart': selected,
            'q': records[selected]['q'] if selected is not None else None,
            'proposals': sum(r['proposals'] for r in records),
            'dp_states': sum(r['dp_states'] for r in records),
            'dp_transitions': sum(r['dp_transitions'] for r in records)}
