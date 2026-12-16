import gzip
import hashlib
import itertools
import json
import random
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIM = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
Q = 83
PAIRS = list(itertools.combinations(range(Q), 2))
SPANS = (
    ("E2", 39, "E2", 74, 32),
    ("E4", 68, "W4", 71, 34),
    ("W1", 29, "E2", 34, 28),
    ("W1", 33, "W1", 63, 30),
    ("E1", 34, "W1", 34, 16),
    ("E4", 68, "E5", 69, 30),
    ("W4", 34, "E5", 33, 33),
    ("W4", 68, "E5", 66, 33),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def capacities(axis):
    buckets = Counter(
        tuple(d for i, d in enumerate((c // 25, (c // 5) % 5, c % 5)) if i != axis)
        for c in range(Q))
    return Counter(buckets.values())


def actions(rows, trim):
    result = []
    for p, i, q, j, n in SPANS:
        a, b = rows[p][i + trim:i + n], rows[q][j + trim:j + n]
        table = dict(zip(a, b))
        assert len(table) == len(set(b)) and all(table[x] == y for x, y in zip(a, b))
        result.append(table)
    return result


def pair_orbits(maps):
    parent = {edge: edge for edge in PAIRS}

    def find(e):
        while e != parent[e]:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e

    for table in maps:
        for x, y in itertools.combinations(sorted(table), 2):
            edge = tuple(sorted((table[x], table[y])))
            parent[find((x, y))] = find(edge)
    orbits = defaultdict(list)
    for edge in PAIRS:
        orbits[find(edge)].append(edge)
    return list(orbits.values())


def merge_sizes(edges):
    groups = [{u, v} for u, v in edges]
    while True:
        result = []
        for group in groups:
            colliding = [prior for prior in result if group & prior]
            for prior in colliding:
                result.remove(prior)
                group |= prior
            result.append(group)
        if len(result) == len(groups):
            return [len(group) for group in result]
        groups = result


def formula(maps, inventory):
    ids = IDPool()
    cnf = CNF()
    orbits = pair_orbits(maps)
    placement = {}
    forbidden = 0
    for i, edges in enumerate(orbits):
        zero = max(merge_sizes(edges)) > max(inventory)
        var = None if zero else ids.id(("class_orbit", i))
        placement.update((edge, var) for edge in edges)
        if zero:
            forbidden += len(edges)
    for x, y, z in itertools.combinations(range(Q), 3):
        vals = [placement[x, y], placement[x, z], placement[y, z]]
        for first, second, third in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
            a, b, c = (vals[i] for i in (first, second, third))
            if a is None or b is None or c in (a, b):
                continue
            clause = [-a] if a == b else [-a, -b]
            cnf.append(clause if c is None else [*clause, c])
    for c in range(Q):
        selected = [ids.id(("size", c, size)) for size in sorted(inventory)]
        cnf.append(selected)
        cnf.extend(CardEnc.atmost(selected, 1, vpool=ids, encoding=EncType.seqcounter))
        neighbors = [placement[min(c, x), max(c, x)] for x in range(Q) if x != c]
        neighbors = [v for v in neighbors if v is not None]
        for size, flag in zip(sorted(inventory), selected):
            if size - 1 > len(neighbors):
                cnf.append([-flag])
                continue
            required = CardEnc.equals(neighbors, size - 1, vpool=ids, encoding=EncType.seqcounter)
            cnf.extend([[-flag, *clause] for clause in required.clauses])
    for size, count in inventory.items():
        flags = [ids.id(("size", c, size)) for c in range(Q)]
        cnf.extend(CardEnc.equals(flags, size * count, vpool=ids, encoding=EncType.seqcounter))
    return cnf, placement, forbidden


def verify(maps, inventory, blocks):
    partition = {label: i for i, block in enumerate(blocks) for label in block}
    assert set(partition) == set(range(Q))
    assert sum(map(len, blocks)) == Q
    assert Counter(map(len, blocks)) == inventory
    for table in maps:
        for x, y in itertools.combinations(table, 2):
            assert (partition[x] == partition[y]) == (partition[table[x]] == partition[table[y]])


def solve(maps, inventory, name, conflicts=60000, known=None):
    cnf, labels, blocked = formula(maps, inventory)
    with Cadical195(bootstrap_with=cnf.clauses, with_proof=known is None) as solver:
        solver.conf_budget(conflicts)
        if known is None:
            status = solver.solve_limited()
        else:
            owner = {x: i for i, block in enumerate(known) for x in block}
            required = {}
            for (x, y), var in labels.items():
                same = owner[x] == owner[y]
                if var is None:
                    assert not same
                else:
                    assert required.setdefault(var, same) == same
            status = solver.solve_limited(assumptions=[v if same else -v for v, same in required.items()])
        model = solver.get_model() if status else None
        proof = solver.get_proof() if status is False and known is None else None
        stats = solver.accum_stats()
    result = {"status": status, "forbidden_pairs": blocked, "vars": cnf.nv, "clauses": len(cnf.clauses),
              "solver_stats": stats, "checked_proof": None, "blocks": None}
    if status:
        true_variables = set(v for v in model if v > 0)
        blocks = []
        pending = set(range(Q))
        while pending:
            x = min(pending)
            block = [x, *(y for y in sorted(pending - {x}) if labels[min(x, y), max(x, y)] in true_variables)]
            blocks.append(block)
            pending.difference_update(block)
        verify(maps, inventory, blocks)
        result["blocks"] = blocks
    elif proof:
        with TemporaryDirectory(dir=HERE) as directory:
            c, d = (Path(directory) / f"proof.{ext}" for ext in ("cnf", "drat"))
            cnf.to_file(str(c))
            d.write_text("\n".join(proof) + "\n", encoding="ascii")
            check = subprocess.run([str(TRIM), str(c), str(d)], capture_output=True, text=True, timeout=60)
            if "s VERIFIED" in check.stdout and "s NOT VERIFIED" not in check.stdout:
                artifacts = []
                for src in (c, d):
                    payload = src.read_bytes()
                    destination = HERE / f"{name}{src.suffix}.gz"
                    destination.write_bytes(gzip.compress(payload, compresslevel=3, mtime=0))
                    artifacts.append([destination.name, sha(payload)])
                result["checked_proof"] = artifacts
    return result


def plant(maps, inventory, seed):
    rng = random.Random(seed)
    permutation = rng.sample(range(Q), Q)
    groups = defaultdict(list)
    k = 0
    for size, copies in inventory.items():
        for _ in range(copies):
            groups[size].append(permutation[k:k + size])
            k += size
    result = []
    for src in maps:
        action = {}
        for blocks in groups.values():
            for old, new in zip(blocks, rng.sample(blocks, len(blocks))):
                action.update(zip(old, rng.sample(new, len(new))))
        result.append({c: action[c] for c in src})
    actual = [block for blocks in groups.values() for block in blocks]
    verify(result, inventory, actual)
    return result, actual


def launch(job):
    axis, trim, maps = job
    return [axis, trim, solve(maps, capacities(axis), f"eyes_{axis}_{trim}")]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    source = json.loads(raw)
    rows = source["full"]
    assert sum(map(len, rows.values())) == 1036
    known_controls = []
    for axis in range(3):
        inventory = capacities(axis)
        maps, known = plant(actions(rows, 0), inventory, 108300 + axis)
        check = solve(maps, inventory, f"plant{axis}", known=known)
        assert check["status"] is True
        known_controls.append([axis, maps, known, check["status"]])
    jobs = [(axis, trim, actions(rows, trim)) for axis in range(3) for trim in (0, 1)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        tests = list(pool.map(launch, jobs))
    for axis, trim, res in tests:
        print(axis, trim, res["status"], res["forbidden_pairs"], bool(res["checked_proof"]),
              res["solver_stats"], flush=True)
    result = {"corpus_sha256": sha(raw), "source_sha256": sha(Path(__file__).read_bytes()),
              "checker_sha256": sha(TRIM.read_bytes()), "spans": SPANS, "controls": known_controls,
              "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True, "tests": tests}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
