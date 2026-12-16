"""Sparse increment-support constraints; contains no plaintext language fit."""
import hashlib
import random
from collections import Counter, defaultdict

import numpy as np
import ortools
from ortools.sat.python import cp_model


def prefix_edges(raw, names):
    counts = Counter()
    for name in names:
        row = raw[name][:2 * len(raw[name]) // 3]
        previous = 0
        for value in row:
            counts[(previous, value)] += 1
            previous = value
    return [[a, b, count] for (a, b), count in sorted(counts.items())]


def spectral_hint(n, edges, seed):
    matrix = np.full((n, n), .5)
    for a, b, count in edges:
        matrix[a, b] += count
    matrix /= matrix.sum(axis=1)[:, None]
    values, vectors = np.linalg.eig(matrix)
    choices = [i for i, value in enumerate(values) if value.imag > 1.e-8]
    if choices:
        selected = max(choices, key=lambda i: (abs(values[i]), -i))
        vector = vectors[:, selected]
        order = sorted(range(n), key=lambda i: (float(np.angle(vector[i])), i))
        rank = [order.index(i) for i in range(n)]
        q = [(r - rank[0]) % n for r in rank]
        return {'kind': 'complex_eigenvector', 'q': q,
                'eigenvalue': [float(values[selected].real), float(values[selected].imag)],
                'eigenvector': [[float(x.real), float(x.imag)] for x in vector]}
    return {'kind': 'seed_random_fallback', 'q': [0] + random.Random(seed).sample(range(1, n), n - 1)}


def solve(n, edges, cap, seed):
    hint = spectral_hint(n, edges, seed)
    model = cp_model.CpModel()
    q = [model.NewIntVar(0, n - 1, f'q{i}') for i in range(n)]
    model.AddAllDifferent(q)
    model.Add(q[0] == 0)
    used = [model.NewBoolVar(f'use{d}') for d in range(1, n)]
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for a, b, _ in edges:
        difference = model.NewIntVar(1, n - 1, f'd{a}_{b}')
        wrap = model.NewBoolVar(f'w{a}_{b}')
        model.Add(difference == q[b] - q[a] + n * wrap)
        model.AddElement(difference, [0] + used, 1)
        outgoing[a].append(difference)
        incoming[b].append(difference)
    for group in list(outgoing.values()) + list(incoming.values()):
        if len(group) > 1:
            model.AddAllDifferent(group)
    model.Add(sum(used) <= cap)
    model.Minimize(sum(used))
    for variable, value in zip(q, hint['q']):
        model.AddHint(variable, value)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = seed
    solver.parameters.max_time_in_seconds = 120
    solver.parameters.max_deterministic_time = 30
    proto_text = str(model.Proto())
    status = solver.Solve(model)
    response = solver.ResponseProto()
    result = {'status': solver.StatusName(status), 'seed': seed, 'n': n, 'cap': cap,
              'solver_version': ortools.__version__, 'workers': 1,
              'max_wall_seconds': 120, 'max_deterministic_seconds': 30,
              'model_proto_text_sha256': hashlib.sha256(proto_text.encode()).hexdigest(),
              'hint': hint, 'wall_seconds': solver.WallTime(),
              'deterministic_seconds': response.deterministic_time,
              'branches': solver.NumBranches(), 'conflicts': solver.NumConflicts(),
              'best_bound': solver.BestObjectiveBound(), 'response_statistics': solver.ResponseStats()}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        key = [solver.Value(x) for x in q]
        support = sorted({(key[b] - key[a]) % n for a, b, _ in edges})
        assert 0 not in support and len(support) <= cap
        result.update(q=key, support=support, objective=solver.ObjectiveValue(),
                      declared_support=[i + 1 for i, bit in enumerate(used) if solver.Value(bit)])
    return result
