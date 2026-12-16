import gzip
import hashlib
import itertools
import json
import runpy
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/keyed_digit_quotient/run.py"
BASE = runpy.run_path(str(PRIOR))
Q = 83
FULL = (1 << Q) - 1


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def members(mask):
    while mask:
        selected = mask & -mask
        yield selected.bit_length() - 1
        mask ^= selected


def list_blocks(allowed, sizes):
    def visit(prefix, eligible, target):
        if len(prefix) == target:
            yield prefix
            return
        while eligible.bit_count() >= target - len(prefix):
            i = eligible & -eligible
            eligible ^= i
            c = i.bit_length() - 1
            yield from visit((*prefix, c), eligible & allowed[c], target)
    return [tuple(block) for k in sizes for block in visit((), FULL, k)]


def initial_graph(maps, forbidden=None):
    orbits = BASE["pair_orbits"](maps)
    if forbidden is None:
        forbidden = [i for i, orbit in enumerate(orbits) if max(BASE["merge_sizes"](orbit)) > 4]
    blocked = {pair for i in forbidden for pair in orbits[i]}
    return [sum(1 << d for d in range(Q) if d != c and (min(c, d), max(c, d)) not in blocked)
            for c in range(Q)]


def signatures(blocks, maps):
    # A key is the source-side projection of a block through map i.
    transformations = [[(sum(1 << x for x in table), table) for table in (f, {v: k for k, v in f.items()})]
                       for f in maps]

    def mask(subset):
        return sum(1 << c for c in subset)

    output = []
    for block in blocks:
        absolute = mask(block)
        pairings = []
        for i, ((domain, forward), (image, inverse)) in enumerate(transformations):
            a = absolute & domain
            b = absolute & image
            if a:
                pairings.append((i, a, 0))
            if b:
                pairings.append((i, mask(inverse[x] for x in members(b)), 1))
        output.append(tuple(pairings))
    return output


def strip_candidates(blocks, props):
    directions = [(+1 if s == 0 else -1) for s in (0, 1)]
    counts = [len(blocks)]
    while True:
        supported = set(itertools.chain.from_iterable(props))
        joined = {p for p in supported if (p[0], p[1], p[2] + directions[p[2]]) in supported}
        retained = [(block, ps) for block, ps in zip(blocks, props) if all(p in joined for p in ps)]
        if len(retained) == len(blocks):
            return blocks, props, counts
        counts.append(len(retained))
        blocks = [block for block, _ in retained]
        props = [ps for _, ps in retained]


def formulate(blocks, signature_rows):
    ids = IDPool()
    cnf = CNF()
    choices_by_label = [[] for _ in range(Q)]
    four = [ids.id(("four", c)) for c in range(Q)]
    sig = {}
    for i, (block, signatures_) in enumerate(zip(blocks, signature_rows)):
        chosen = ids.id(("choose", i))
        for c in block:
            choices_by_label[c].append(chosen)
            cnf.append([-chosen, four[c] if len(block) == 4 else -four[c]])
        for action, intersection, side in signatures_:
            key = (action, intersection)
            if key not in sig:
                sig[key] = (ids.id(("signature", key)), [], [])
            flag, source, dest = sig[key]
            cnf.append([-chosen, flag])
            (source, dest)[side].append(chosen)
    for candidates in choices_by_label:
        cnf.append(candidates)
        cnf.extend(CardEnc.atmost(candidates, 1, vpool=ids, encoding=EncType.seqcounter))
    cnf.extend(CardEnc.equals(four, 32, vpool=ids, encoding=EncType.seqcounter))
    for flag, before, after in sig.values():
        cnf.append([-flag, *before])
        cnf.append([-flag, *after])
    return cnf, ids


def solve(maps, forbidden, label, known=None):
    inventory = BASE["capacities"](0)
    initial = list_blocks(initial_graph(maps, forbidden), (3, 4))
    blocks, signatures_, counts = strip_candidates(initial, signatures(initial, maps))
    before = {"counts": counts, "possible_by_label": [sum(c in block for block in blocks) for c in range(Q)]}
    if known is not None:
        assert {tuple(sorted(b)) for b in known} <= set(blocks)
    cnf, ids = formulate(blocks, signatures_)
    with Cadical195(bootstrap_with=cnf.clauses, with_proof=known is None) as solver:
        solver.conf_budget(80000)
        if known is None:
            status = solver.solve_limited()
        else:
            required = {tuple(sorted(b)) for b in known}
            status = solver.solve_limited(assumptions=[
                ids.id(("choose", i)) for i, block in enumerate(blocks) if block in required
            ])
            assert status is True
        model = solver.get_model() if status else None
        proof = solver.get_proof() if status is False and known is None else None
        stats = solver.accum_stats()
    parts = None
    if model:
        positives = {v for v in model if v > 0}
        parts = [block for i, block in enumerate(blocks) if ids.id(("choose", i)) in positives]
        BASE["verify"](maps, inventory, parts)
    proof_receipt = None
    if proof:
        with TemporaryDirectory(dir=HERE) as directory:
            a, b = (Path(directory) / f"bucket.{s}" for s in ("cnf", "drat"))
            cnf.to_file(str(a))
            b.write_text("\n".join(proof) + "\n", encoding="ascii")
            verified = subprocess.run([str(BASE["TRIM"]), str(a), str(b)], capture_output=True, text=True, timeout=60)
            if "s VERIFIED" in verified.stdout and "s NOT VERIFIED" not in verified.stdout:
                proof_receipt = []
                for file in (a, b):
                    path = HERE / f"{label}{file.suffix}.gz"
                    data = file.read_bytes()
                    path.write_bytes(gzip.compress(data, compresslevel=3, mtime=0))
                    proof_receipt.append([path.name, sha(data)])
    return {**before, "vars": cnf.nv, "clauses": len(cnf.clauses), "status": status,
            "stats": stats, "buckets": parts, "proof": proof_receipt}


def solve_trim(job):
    trim, maps, forbidden = job
    sat = solve(maps, forbidden, f"eyes_{trim}")
    print("target", trim, sat["counts"], sat["status"], bool(sat["proof"]), flush=True)
    return [trim, sat]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    reductions = PRIOR.with_name("reduction.json").read_bytes()
    old = json.loads(reductions)
    maps = BASE["actions"](full, 0)
    mocked, expected = BASE["plant"](maps, BASE["capacities"](0), 108400)
    cal = solve(mocked, None, "control", known=expected)
    print("control", cal["counts"], cal["status"], flush=True)
    jobs = [(r["trim"], BASE["actions"](full, r["trim"]), r["excluded"])
            for r in old["results"] if r["axis"] == 0]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(solve_trim, jobs))
    receipt = {"corpus_sha256": sha(raw), "prior_source_sha256": sha(PRIOR.read_bytes()),
               "reduction_sha256": sha(reductions), "code_sha256": sha(Path(__file__).read_bytes()),
               "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True,
               "control": {"maps": mocked, "known": expected, "check": cal}, "results": results}
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
