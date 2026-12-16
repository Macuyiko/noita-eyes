"""N52 equality closure only: no language, fitted crib, or parameter search."""
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(role, i):
    return int.from_bytes(hashlib.sha256(f'N52|2026102952|{role}|{i}'.encode()).digest()[:4], 'big') & 0x7fffffff


def prefix(raw):
    return {name: row[:2 * len(row) // 3] for name, row in raw.items()}


def infer(raw, k):
    labels = sorted({c for row in raw.values() for c in row})
    nodes = [(c, j) for c in labels for j in range(k)]
    parent = {v: v for v in nodes}

    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    forest, edges = [], 0
    for name, row in raw.items():
        for t, (x, y) in enumerate(zip(row, row[1:])):
            for j in range(k - 1):
                edges += 1
                a, b = root((x, j + 1)), root((y, j))
                if a != b:
                    parent[max(a, b)] = min(a, b)
                    forest.append({'panel': name, 'interval': [t, t + 2], 'slot': j, 'values': [x, y]})
    representatives = sorted({root(v) for v in nodes})
    ids = {v: i for i, v in enumerate(representatives)}
    blocks = {str(c): [ids[root((c, j))] for j in range(k)] for c in labels}
    return {'k': k, 'raw_sha256': digest(raw), 'labels': labels, 'nodes': len(nodes),
            'constraints_processed': edges, 'components': len(ids), 'blocks': blocks,
            'injective_possible': len({tuple(v) for v in blocks.values()}) == len(labels),
            'constant_only': len(ids) == 1, 'forest': forest}


def plant(i):
    k, alphabet = (2, 9) if i < 4 else ((3, 4) if i < 8 else (4, 3))
    rng = random.Random(seed('plant', i))
    words = list(itertools.product(range(alphabet), repeat=k))
    permutation = rng.sample(range(len(words)), len(words))
    encoder = dict(zip(words, permutation))
    plain, raw = {}, {}
    for name, n in zip(NAMES, LENGTHS):
        text = [rng.randrange(alphabet) for _ in range(n + k - 1)]
        plain[name] = text
        raw[name] = [encoder[tuple(text[t:t + k])] for t in range(n)]
    true = {str(permutation[i]): list(word) for i, word in enumerate(words)}
    return {'index': i, 'k': k, 'alphabet': alphabet, 'raw': raw, 'plain': plain,
            'permutation': permutation, 'dictionary': true, 'key_sha256': digest(permutation),
            'raw_sha256': digest(raw), 'plain_sha256': digest(plain)}


def evaluate(p, model):
    # Truth is used only here, never by infer(). A missing prefix label remains unknown.
    truth = p['dictionary']
    mapping, reverse, exact = {}, {}, True
    for c, word in model['blocks'].items():
        for j, component in enumerate(word):
            char = truth[c][j]
            if component in mapping and mapping[component] != char:
                exact = False
            if char in reverse and reverse[char] != component:
                exact = False
            mapping[component] = char
            reverse[char] = component
    training_nodes = sum(len(v) for v in model['blocks'].values())
    correct, total, unknown, overlap_errors = 0, 0, 0, 0
    for name, row in p['raw'].items():
        blocks = [model['blocks'].get(str(c), [None] * p['k']) for c in row]
        decoded = blocks[0][:]
        for left, right in zip(blocks, blocks[1:]):
            overlap_errors += sum(a != b for a, b in zip(left[1:], right[:-1]) if a is not None and b is not None)
            decoded.append(right[-1])
        cut = 2 * len(row) // 3 + p['k'] - 1
        for component, expected in zip(decoded[cut:], p['plain'][name][cut:]):
            total += 1
            unknown += component is None
            correct += component is not None and mapping.get(component) == expected
    return {'exact_prefix_partition': exact, 'training_nodes': training_nodes,
            'suffix_latent_correct': correct, 'suffix_latent_total': total,
            'unknown_suffix_latent': unknown, 'full_overlap_errors': overlap_errors,
            'gate_passed': exact and correct == total and unknown == overlap_errors == 0}


def target_case(raw):
    training = prefix(raw)
    model = infer(training, 2)
    frozen, entailed, outside = model['blocks'], 0, 0
    for name, row in raw.items():
        cut = len(training[name])
        for t in range(max(0, cut - 1), len(row) - 1):
            outside += 1
            a, b = frozen.get(str(row[t])), frozen.get(str(row[t + 1]))
            entailed += a is not None and b is not None and a[1] == b[0]
    status = 'CONSTANT_ONLY_ALL_K_GE_2' if model['constant_only'] else 'UNKNOWN_ALL_K'
    return {'raw_sha256': digest(raw), 'training_sha256': digest(training), 'model': model,
            'training_cells': sum(map(len, training.values())),
            'outside_training_edges': outside, 'frozen_partition_entailed_edges': entailed,
            'status': status, 'independent_suffix_predictions': 0}


def controls(raw):
    # Exact N44 raw-control construction, reproduced locally without old imports.
    path = ROOT / 'results/conditional_gap.json'
    assert sha(path) == '45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'
    pinned = json.loads(path.read_text(encoding='utf-8'))['mask_fixed_indices']
    output = []
    for i in range(16):
        number = int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{i}|None'.encode()).digest()[:4], 'big') & 0x7fffffff
        rng = random.Random(number)
        generated, permutations = {}, {}
        for name, row in raw.items():
            cut = 2 * len(row) // 3
            a, b = Counter(row[:cut]), Counter(row[cut:])
            frozen = {row[t] for t in pinned[name]}
            groups = defaultdict(list)
            for c in range(83):
                if c not in frozen:
                    groups[a[c], b[c]].append(c)
            perm = list(range(83))
            for _, members in sorted(groups.items()):
                for c, image in zip(members, rng.sample(members, len(members))):
                    perm[c] = image
            generated[name] = [perm[c] for c in row]
            permutations[name] = perm
        output.append({'index': i, 'raw': generated, 'permutations': permutations,
                       'raw_sha256': digest(generated), 'permutations_sha256': digest(permutations)})
    return output
