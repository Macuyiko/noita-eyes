import json
import threading

from pysat.solvers import Solver

from run import HERE, SIZE, SOURCES, modes, read, sha


def solve(classes, k, known=None):
    def variable(a, b):
        return SIZE*a + b + 1

    top = SIZE*SIZE
    numbered = []
    with Solver(name="minicard") as sat:
        for a in range(SIZE):
            for line in ([variable(a,b) for b in range(SIZE)],
                         [variable(b,a) for b in range(SIZE)]):
                sat.add_atmost(line, k)
                sat.add_atmost([-x for x in line], SIZE-k)
        for group in classes:
            ids = []
            for selected in modes(group):
                top += 1
                ids.append((top, selected))
                for a, b in selected.items():
                    sat.add_clause([-top, variable(a,b)])
                    if a != b and b in selected:
                        sat.add_clause([-top, -variable(a,selected[b])])
            sat.add_clause([i for i, _ in ids])
            numbered.append(ids)

        def check(support, selected):
            assert all(len(row) == k for row in support)
            assert all(sum(b in row for row in support) == k for b in range(SIZE))
            for group, mapping in zip(classes, selected, strict=True):
                for a, b, c in group:
                    assert (mapping.get(b) if mapping.get(a) == b else mapping.get(a)) == c
                for a, b in mapping.items():
                    assert b in support[a]
                    if a != b and b in mapping:
                        assert mapping[b] not in support[a]

        if known:
            ring, codes = known["ring"], known["codes"]
            permutations = [{a: ring[(i+u)%SIZE] for i,a in enumerate(ring)} for u in codes]
            support = [{p[a] for p in permutations} for a in range(SIZE)]
            selected = [next(m for _,m in ids if any(all(p[a] == b for a,b in m.items())
                                                    for p in permutations)) for ids in numbered]
            check(support, selected)
        timer = threading.Timer(30, sat.interrupt)
        timer.start()
        try:
            ok = sat.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        stats = sat.accum_stats()
        if ok is not True:
            return dict(k=k, verdict="UNKNOWN" if ok is None else "UNSAT_UNVERIFIED", stats=stats)
        model = set(sat.get_model())
        support = [{b for b in range(SIZE) if variable(a,b) in model} for a in range(SIZE)]
        selected = [next(m for n,m in ids if n in model) for ids in numbered]
        check(support, selected)
        return dict(k=k, verdict="SUPPORT_SAT", stats=stats, support=list(map(sorted, support)),
                    selected=selected)


def main():
    base = HERE / "result.json"
    prior = read(base)["cases"]
    results = []
    controls = read(SOURCES)
    for i, (k, source) in enumerate([*((len(s["codes"]),s) for s in controls),
                                    (17,None), (37,None)]):
        case = prior[min(i,2)]["cases"][1]
        outcome = solve(case["classes"], k, source)
        print(i, k, outcome["verdict"], outcome["stats"], flush=True)
        results.append(outcome)
        if source and outcome["verdict"] != "SUPPORT_SAT":
            break
    files = [base, SOURCES, HERE/"SUPPORT_PLAN.md", HERE/"support.py"]
    (HERE/"support.json").write_text(json.dumps(dict(cases=results,
        hashes={p.name: sha(p.read_bytes()) for p in files}), separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
