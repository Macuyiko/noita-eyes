import json
import runpy
import threading
import time

from pysat.solvers import Solver

from prepare import HERE, LABELS, PREVIOUS, cases, components, conflicts, connection, hall_checks, sha


SIZE = len(LABELS)
mode_options = runpy.run_path(str(PREVIOUS/"run.py"))["modes"]


def index(a,b):
    return a*SIZE + b + 1


def premise(triples, support):
    return {index(a,c) if c in support[a] else -index(a,c) for a,b,c in triples}


def choices(support):
    return {index(a,b) for a in LABELS for b in support[a]}


def build(sat, classes, k):
    for a in LABELS:
        for line in ([index(a,b) for b in LABELS], [index(b,a) for b in LABELS]):
            sat.add_atmost(line,k)
            sat.add_atmost([-v for v in line],SIZE-k)
    top = SIZE*SIZE
    for group in classes:
        valid = []
        for p in mode_options(group):
            top += 1
            valid.append(top)
            for a,b in p.items():
                sat.add_clause([-top,index(a,b)])
                if a != b and b in p:
                    sat.add_clause([-top,-index(a,p[b])])
        sat.add_clause(valid)


def cuts(classes, support, seen):
    groups, identity = components(classes, support)
    emitted = {}
    count = 0
    for left,right,kind in conflicts(support):
        if identity[left] != identity[right]:
            continue
        count += 1
        path = connection(groups[identity[left]],left,right)
        conditions = set().union(*(premise(classes[g],support) for _,g,_ in path))
        if kind == "shortcut":
            conditions.add(index(left[0],right[1]))
        clause = tuple(sorted(-v for v in conditions))
        assert clause and all(-lit not in clause for lit in clause)
        if clause not in seen and clause not in emitted:
            emitted[clause] = dict(kind=kind, edges=[left,right], path=path)
    ordered = sorted(emitted, key=lambda clause: (len(clause), clause))[:128]
    return count, identity, [(clause,emitted[clause]) for clause in ordered]


def search(classes, k, true_table):
    start = time.monotonic()
    end = start + 30
    answer = dict(proposals=[], cuts=[])
    known = choices(true_table) if true_table else None
    seen = set()
    with Solver(name="minicard") as sat:
        build(sat, classes, k)
        for _ in range(128):
            remaining = end-time.monotonic()
            if remaining <= 0:
                status = "WALL_LIMIT"
                break
            timer = threading.Timer(remaining, sat.interrupt)
            timer.start()
            try:
                ok = sat.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            if ok is not True:
                status = "UNKNOWN" if ok is None else "UNSAT_UNVERIFIED"
                break
            variables = set(sat.get_model())
            support = [{b for b in LABELS if index(a,b) in variables} for a in LABELS]
            count, identity, fresh = cuts(classes,support,seen)
            answer["proposals"].append(dict(conflicts=count, cuts=len(fresh)))
            if count == 0:
                hall = hall_checks(support,identity)
                status = "HALL_FAILURE" if hall else "LOCAL_PASS"
                answer.update(table=list(map(sorted,support)),hall=hall)
                break
            assert fresh
            for clause, reason in fresh:
                assert not set(clause).intersection(variables)
                if known is not None:
                    assert any((lit in known) if lit>0 else (-lit not in known) for lit in clause)
                sat.add_clause(list(clause))
                seen.add(clause)
                answer["cuts"].append(dict(clause=clause,**reason))
        else:
            status = "PROPOSAL_LIMIT"
        answer.update(status=status,wall=time.monotonic()-start,k=k,stats=sat.accum_stats())
    return answer


def main():
    results = []
    for name, classes, table, source in cases():
        if name.endswith("_projected"):
            continue
        if source is None and not any(c["status"]=="LOCAL_PASS" for c in results[:2]):
            break
        result = search(classes,len(table[0]),table if source else None)
        result["name"] = name
        results.append(result)
        print(name,result["status"],len(result["proposals"]),len(result["cuts"]),
              round(result["wall"],3),flush=True)
        files = [HERE/"REFINE_PLAN.md", HERE/"prepare.py", HERE/"refine.py", HERE/"local.json",
                 PREVIOUS/"support.json", PREVIOUS/"result.json"]
        (HERE/"refine.json").write_text(json.dumps(dict(cases=results,
            hashes={p.name:sha(p) for p in files}),separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
