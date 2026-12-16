import itertools
import json
import subprocess
import time

from pysat.solvers import Solver

from run import CORPUS, HERE, ROOT, read, sha


CHECKER = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def graph(rows):
    return sorted({(min(a,c),max(a,c)) for row in rows.values()
                   for a,c in zip(row[1:-2],row[3:],strict=True) if a!=c})


def encode(k,edges,clique):
    def variable(a,color):
        return a*k+color+1

    clauses = []
    for a in range(83):
        colors = [variable(a,c) for c in range(k)]
        clauses.append(colors)
        clauses.extend([-x,-y] for x,y in itertools.combinations(colors,2))
    clauses.extend([-variable(a,c),-variable(b,c)] for a,b in edges for c in range(k))
    for i,a in enumerate(clique[:k]):
        clauses.append([variable(a,i)])
    return clauses


def solve(tag,k,edges,clique,known=None):
    clauses = encode(k,edges,clique)
    if known is not None:
        change = {known[a]:i for i,a in enumerate(clique)}
        model = {a*k+change[x]+1 for a,x in enumerate(known)}
        assert all(any(x in model if x>0 else -x not in model for x in clause) for clause in clauses)
    deadline = time.monotonic()+20
    with Solver(name="glucose4",bootstrap_with=clauses,with_proof=True) as sat:
        result = None
        while result is None and time.monotonic()<deadline:
            sat.conf_budget(5000)
            result = sat.solve_limited()
        if result is True:
            chosen = set(sat.get_model())
            assignment = []
            for a in range(83):
                c, = (i for i in range(k) if a*k+i+1 in chosen)
                assignment.append(c)
            assert all(assignment[a]!=assignment[b] for a,b in edges)
            return dict(k=k,status="SAT",assignment=assignment)
        if result is None:
            return dict(k=k,status="UNKNOWN")
        proof = sat.get_proof()
    dimacs = HERE/f"{tag}_{k}.cnf"
    drat = dimacs.with_suffix(".drat")
    log = dimacs.with_suffix(".verify.log")
    with dimacs.open("x",encoding="ascii",newline="\n") as output:
        output.write(f"p cnf {83*k} {len(clauses)}\n")
        output.writelines(" ".join(map(str,row))+" 0\n" for row in clauses)
    if not proof or proof[-1].strip()!="0":
        proof = [*(proof or []),"0"]
    with drat.open("x",encoding="ascii",newline="\n") as output:
        output.write("\n".join(proof)+"\n")
    check = subprocess.run([str(CHECKER),str(dimacs),str(drat),"-i","-U","-w","-t","20"],
                           capture_output=True,timeout=30)
    log.write_bytes(check.stdout+check.stderr)
    verdict = "VERIFIED_UNSAT" if b"s VERIFIED" in check.stdout and check.returncode==0 else "UNVERIFIED"
    return dict(k=k,status=verdict,files={x.name:sha(x.read_bytes()) for x in (dimacs,drat,log)})


def main():
    base = read(HERE/"result.json")["cases"]
    results = []
    for i,item in enumerate(base):
        source = item["source"]
        rows = source["rows"] if source else read(CORPUS)["full"]
        connections = graph(rows)
        clique = item["clique"]["labels"]
        assert all(pair in connections for pair in itertools.combinations(clique,2))
        trials = []
        for k in ((2,3) if source else range(6,11)):
            known = source["parts"] if source and k==3 else None
            outcome = solve(f"case{i}",k,connections,clique,known)
            print(i,k,outcome["status"],flush=True)
            trials.append(outcome)
            if outcome["status"]=="SAT":
                break
        results.append(dict(edges=len(connections),trials=trials))
    paths = (CORPUS, HERE/"result.json", HERE/"PARTITION_PLAN.md", Path(__file__), CHECKER)
    (HERE/"partition.json").write_text(json.dumps(dict(cases=results,
        hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths}),indent=2)+"\n",
        encoding="utf-8")


if __name__=="__main__":
    from pathlib import Path

    main()
