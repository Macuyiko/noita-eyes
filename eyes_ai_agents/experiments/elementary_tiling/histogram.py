import hashlib
import itertools
import json
import runpy
import subprocess
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERIFIER = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
TIME = 22


def sha(data):
    return hashlib.sha256(data).hexdigest()


def solve(panels, rows, known, helper, tag):
    candidates = []
    chosen = set()
    old_hist = Counter()
    grid_cover = defaultdict(list)
    label_cover = defaultdict(list)
    streams = {}
    for panel in panels:
        grid = {(i,j): d for i,row in enumerate(rows[panel]) for j,d in enumerate(row)}
        canonical = set(helper["object_shapes"](rows[panel], len(known[panel])))
        values = lambda t: sum(d*grid[p] for d,p in zip((25,5,1),t,strict=True))
        cases = helper["clique_faces"](set(grid), 1) | helper["clique_faces"](set(grid), 2)
        observed_order = sorted((f for f in cases if values(f) < 83), key=helper["ord_key"])
        pos = {}
        for face in observed_order:
            var = len(candidates)+1
            digit = values(face)
            pos[var] = digit
            candidates.append((panel, face, digit))
            if face in canonical:
                chosen.add(var)
            label_cover[digit].append(var)
            for p in face:
                grid_cover[panel,p].append(var)
        streams[panel] = pos
        old_hist.update(known[panel])
    base = len(candidates)
    clauses = []
    for _, pool in grid_cover.items():
        clauses.append(pool)
        clauses.extend([-a,-b] for a,b in itertools.combinations(pool, 2))
    for v,(panel,face,_) in enumerate(candidates, start=1):
        if max(r for r,c in face) < 2 and v in chosen:
            clauses.append([v])
    for label, pool in label_cover.items():
        quota = old_hist[label]
        if quota == 0:
            clauses.extend([-v] for v in pool)
        else:
            formula = CardEnc.equals(pool, quota, top_id=base, encoding=EncType.seqcounter)
            base = max(base, formula.nv)
            clauses.extend(formula.clauses)
    for stream in streams.values():
        by_symbol = defaultdict(list)
        for i,x in stream.items():
            by_symbol[x].append(i)
        for options in by_symbol.values():
            for a,b in itertools.combinations(options,2):
                if not set(candidates[a-1][1]) & set(candidates[b-1][1]):
                    clauses.append([-a,-b,*range(a+1,b)])
    with Solver(name="g4", bootstrap_with=clauses) as positive:
        assert positive.solve(assumptions=[i if i in chosen else -i
                                             for i in range(1,len(candidates)+1)])
    clauses.append([i for i in range(1,len(candidates)+1) if i not in chosen])
    clock = time.monotonic()
    with Solver(name="g4", bootstrap_with=clauses, with_proof=True) as native:
        timer = threading.Timer(TIME, native.interrupt)
        timer.start()
        try:
            state = native.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        summary = dict(panels=panels, status=state, canonical_positive=True, seconds=time.monotonic()-clock,
                       stats=native.accum_stats(), variables=base, clauses=len(clauses))
        if state is True:
            assignment = set(native.get_model())
            stable = [c for i,c in enumerate(candidates, start=1) if i in assignment]
            hist = Counter(v for p,t,v in stable)
            assert hist == old_hist
            for p in panels:
                geom = {(i,j) for i,r in enumerate(rows[p]) for j,d in enumerate(r)}
                tiles = [(tile,v) for q,tile,v in stable if p == q]
                assert Counter(k for t,v in tiles for k in t) == Counter(geom)
                v = [v for t,v in tiles]
                assert all(a != b for a,b in zip(v,v[1:]))
                assert v[:26] == known[p][:26]
            summary.update(witness=stable, new_triangles=sum(i in assignment and i not in chosen
                           for i in range(1,len(candidates)+1)))
        elif state is False:
            dimacs = HERE / (tag+".cnf")
            prf = HERE / (tag+".drup")
            dimacs.write_text(f"p cnf {base} {len(clauses)}\n" +
                              "".join(" ".join(map(str, c)) + " 0\n" for c in clauses), encoding="ascii")
            prf.write_text("\n".join(native.get_proof()) + "\n", encoding="ascii")
            try:
                verification = subprocess.run([str(VERIFIER), str(dimacs), str(prf)], text=True,
                                              capture_output=True, timeout=60)
                summary["verified"] = verification.returncode == 0 and "s VERIFIED" in verification.stdout
                log = verification.stdout + verification.stderr
            except subprocess.TimeoutExpired:
                summary["verified"] = False
                log = "Proof verification reached its 60-second cap."
            out = HERE / (tag+".proof.log")
            out.write_text(log, encoding="utf-8")
            summary["proof_hashes"] = {path.name:sha(path.read_bytes()) for path in (dimacs,prf,out)}
    print(tag, state, summary.get("verified"), summary.get("new_triangles"), flush=True)
    return summary


def main():
    base = (HERE / "result.json").read_bytes()
    run = json.loads(base)
    audit = runpy.run_path(str(HERE / "audit.py"))
    original = (ROOT / "data/corpus.json").read_bytes()
    layout = (ROOT / "data/raw/messages.txt").read_bytes()
    assert run["geometry_sha256"] == sha(layout) and run["corpus_sha256"] == sha(original)
    rows = audit["transpile"](layout)
    known = json.loads(original)["full"]
    panels = ["W2", "E3", "W3"]
    cases = [solve([p], rows, known, audit, p+"_frequency") for p in panels]
    cases.append(solve(panels, rows, known, audit, "joint_frequency"))
    result = dict(corpus_sha256=sha(original), geometry_sha256=sha(layout),
                  source_sha256=sha(Path(__file__).read_bytes()), base_sha256=sha(base),
                  helper_sha256=sha((HERE / "audit.py").read_bytes()), verifier_sha256=sha(VERIFIER.read_bytes()),
                  cases=cases)
    (HERE / "histogram.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
