import hashlib
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIM = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
Q = 83
ALL = frozenset(range(Q))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def match(domains):
    owner = {}
    def assign(label, seen):
        for c in domains[label] - seen:
            seen.add(c)
            if c not in owner or assign(owner[c], seen):
                owner[c] = label
                return True
        return False
    if not all(assign(i, set()) for i in sorted(range(Q), key=lambda i: len(domains[i]))):
        return None
    # Independently traverse the alternating graph from each label.
    arcs = [{owner[x] for x in sites} for sites in domains]
    transitive = []
    for start in range(Q):
        visited = {start}
        work = [start]
        while work:
            new = arcs[work.pop()] - visited
            visited |= new
            work.extend(new)
        transitive.append(visited)
    return [{x for x in sites if i in transitive[owner[x]]} for i, sites in enumerate(domains)]


def audit_one(job):
    framing, panels, pair, width = job
    trie = {}
    for row in panels:
        node = trie
        for label in row:
            node = node.setdefault(label, {})
    chart = [set(ALL) for _ in range(Q)]
    for _ in range(20):
        # The exact candidate anchors of the relaxed tree for a fixed
        # set of chart memberships. For each round use ordinary sets.
        reading = [{(x - j) % Q for x in sites for j in range(width)} for sites in chart]
        after = {}

        def walk(children):
            common = set(ALL)
            for label, branch in children.items():
                nxt = walk(branch) if branch else ALL
                after[id(branch)] = nxt
                if nxt is ALL:
                    entry = reading[label]
                else:
                    entry = reading[label] & {(x - s) % Q for x in nxt for s in pair}
                common &= entry
                if not common:
                    break
            return common

        if 0 not in walk(trie):
            return [framing, pair]
        projected = [set(c) for c in chart]
        arcs = [{(x + j) % Q for j in range(width)} for x in range(Q)]
        cache = {}
        stack = [(trie, frozenset({0}))]
        while stack:
            parent, anchors = stack.pop()
            if anchors not in cache:
                cache[anchors] = set().union(*(arcs[x] for x in anchors))
            qspace = cache[anchors]
            nxt = {(x + s) % Q for x in anchors for s in pair}
            for label, child in parent.items():
                projected[label] &= qspace
                if not projected[label]:
                    return [framing, pair]
                if child:
                    stack.append((child, frozenset(after[id(child)] & nxt)))
        new_chart = match(projected)
        if new_chart is None:
            return [framing, pair]
        assert chart != new_chart
        chart = new_chart
    raise AssertionError(job)


def replay(panels, witness):
    q = witness["chart"]
    assert sorted(q) == list(range(Q))
    states = {}
    checked = 0
    for cells, inputs, steps in zip(panels, witness["inputs"], witness["steps"], strict=True):
        x = 0
        prefix = ()
        assert len(steps) + 1 == len(cells) == len(inputs)
        for i, (c, p) in enumerate(zip(cells, inputs, strict=True)):
            assert 0 <= p < 41 and (q[c] - x) % Q == p
            prefix += (c,)
            step = steps[i] if i < len(steps) else 41
            if i < len(steps):
                assert step in (41, 42) and states.setdefault(prefix, (x, p, step)) == (x, p, step)
            x = (x + step) % Q
            checked += 1
    return checked


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)
    files = {name: (HERE / name).read_bytes() for name in ("result.json", "solve_pair.json", "proofs.json")}
    prop, exact, proof = (json.loads(payload) for payload in files.values())
    assert all(p["corpus_sha256"] == sha(raw) for p in (prop, exact, proof))
    assert exact["propagation_sha256"] == proof["inputs_sha256"] == sha(files["result.json"])
    assert prop["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert exact["source_sha256"] == sha((HERE / "solve_pair.py").read_bytes())
    assert proof["source_sha256"] == sha((HERE / "prove.py").read_bytes())
    assert proof["checker_sha256"] == sha(TRIM.read_bytes())
    tasks = []
    controls = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        panels = [full["full"][name][skip:] for name in full["names"]]
        results = prop["cases"][framing]["outcomes"]
        tasks.extend((framing, panels, row[1], row[2]) for row in results if row[3] not in ("stable", "capped"))
        trial = exact["trials"][framing]
        control = next(p for p in prop["controls"] if p[0] == framing and p[2] == [41, 42])
        controls[framing] = replay(control[4], trial["control"]["witness"])
        assert trial["target"]["status"] == "INFEASIBLE"
        cnf = HERE / f"{framing}.cnf"
        drat = HERE / f"{framing}.drat"
        saved = proof["cases"][framing]
        assert saved["checked"] and saved["cnf_sha256"] == sha(cnf.read_bytes())
        assert saved["proof_sha256"] == sha(drat.read_bytes())
        check = subprocess.run([str(TRIM), str(cnf), str(drat)], capture_output=True, encoding="utf-8", timeout=90)
        assert "s VERIFIED" in check.stdout and "s NOT VERIFIED" not in check.stdout
        print(framing, "DRAT verified", flush=True)
    with ProcessPoolExecutor(max_workers=8) as pool:
        certified = list(pool.map(audit_one, tasks, chunksize=3))
    assert len(certified) == 342
    result = {"corpus_sha256": sha(raw), "audit_source_sha256": sha(Path(__file__).read_bytes()),
              "inputs_sha256": {f: sha(r) for f, r in files.items()}, "relaxation_exclusions": certified,
              "verified_41_42_both": True, "control_replay_cells": controls,
              "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS, rechecked 342 filter exclusions and both DRAT proofs.")


if __name__ == "__main__":
    main()
