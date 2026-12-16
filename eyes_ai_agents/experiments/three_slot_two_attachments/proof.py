import hashlib
import json
import subprocess
import time
from collections import defaultdict
from pathlib import Path

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
CHECKER = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
RESULT = HERE/"result.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def next_uses(values):
    groups = defaultdict(list)
    n = len(values)
    for i,x in enumerate(values):
        groups[x].append(i)
    successors = [n]*n
    for locations in groups.values():
        for a,b in zip(locations,locations[1:]):
            successors[a] = b
    return successors


def operations(third):
    support = list(range(2*len(third)+1))
    permutations = []
    repeats = []
    for i,a in enumerate(third):
        h,t = 2*i+1,2*i+2
        p = support.copy()
        p[h],p[t],p[a] = a,h,t
        permutations.append(tuple(p))
        if a:
            parent = (a-1)//2
            repeats.append((i,i,parent) if a%2 else (parent,i,i))
    return permutations,repeats


def encode(body,third,cap,pins=None):
    n,m = len(body),len(third)
    slots = 2*m+1
    relations = next_uses(body)
    pool = IDPool()
    lines = []
    kinds = {(i,u):pool.id(("type",i,u)) for i in range(n) for u in range(m+1)}
    first = {(i,s):{j:pool.id(("first",i,s,j)) for j in range(i,n+1)}
             for i in range(n+1) for s in range(slots)}
    actual,returns = operations(third)
    incoming = [[] for _ in body]
    terminal = []
    outgoing = {}

    def at_most_one(values):
        if len(values)>1:
            lines.extend(CardEnc.atmost(values,1,vpool=pool).clauses)

    def exact(values):
        lines.append(values)
        at_most_one(values)

    for options in first.values():
        exact(list(options.values()))
    for i,wanted in enumerate(relations):
        exact([kinds[i,u] for u in range(m+1)])
        for u,p in enumerate(actual):
            choose = kinds[i,u]
            head,tail = 2*u+1,2*u+2
            lines.append([-choose,first[i,head][i]])
            for origin in range(slots):
                if origin==head:
                    continue
                for j,v in first[i+1,p.index(origin)].items():
                    lines.append([-choose,-v,first[i,origin][j]])
            lines.append([-choose,first[i+1,tail][wanted]])
        generic = kinds[i,m]
        for s in range(1,slots):
            for j,v in first[i+1,s].items():
                lines.append([-generic,-v,first[i,s][j]])
        possible = []
        for j in range(i+1,n+1):
            if wanted<n and (j==n or j+2>wanted):
                continue
            arc = pool.id(("arc",i,j))
            outgoing[i,j] = arc
            possible.append(arc)
            lines.append([-arc,generic])
            lines.append([-arc,first[i,0][j]])
            if j<n:
                incoming[j].append(arc)
                lines.append([-arc,kinds[j,m]])
                lines.append([-arc,first[j+1,0][wanted]])
            else:
                terminal.append(arc)
        lines.append([-generic,*possible])
        at_most_one(possible)
    for arcs in incoming:
        at_most_one(arcs)
    if cap:
        lines.extend(CardEnc.atmost(terminal,41-m,vpool=pool).clauses)
    for i in range(n-2):
        words = [[kinds[i+k,u] for k,u in enumerate(t)] for t in returns]
        if relations[i]!=i+2:
            lines.extend([-a for a in word] for word in words)
        else:
            which = [pool.id(("return",i,j)) for j in range(len(words))]
            lines.append(which)
            for selected,word in zip(which,words,strict=True):
                lines.extend([-selected,u] for u in word)
    if pins is not None:
        for i,(u,j) in enumerate(zip(pins,next_uses(pins),strict=True)):
            lines.append([kinds[i,min(m,u)]])
            if u>=m:
                lines.append([outgoing[i,j]])
    return pool.top,lines


def verify_archive(cnf,drat,log):
    run = subprocess.run([str(CHECKER),str(cnf),str(drat),"-I","-w","-t","30"],
                         capture_output=True,timeout=45)
    log.write_bytes(run.stdout+run.stderr)
    return run.returncode==0 and b"s VERIFIED" in run.stdout


def test(tag,body,third,cap,pins=None):
    start = time.monotonic()
    top,clauses = encode(body,third,cap,pins)
    with Solver(name="g4",bootstrap_with=clauses,with_proof=True) as solver:
        deadline = time.monotonic()+30
        status = None
        while status is None and time.monotonic()<deadline:
            solver.conf_budget(5000)
            status = solver.solve_limited()
        summary = dict(status="SAT" if status is True else "UNKNOWN",
                       vars=top,clauses=len(clauses),wall=time.monotonic()-start)
        if status is True:
            literal = set(solver.get_model())
            assert all(literal.intersection(row) for row in clauses)
        if status is not False:
            return summary
        proof = solver.get_proof() or []
    formula,certificate,log = (HERE/(tag+s) for s in (".cnf",".drat",".verify.log"))
    with formula.open("x",encoding="ascii",newline="\n") as out:
        out.write(f"p cnf {top} {len(clauses)}\n")
        out.writelines(" ".join(map(str,c))+" 0\n" for c in clauses)
    if not proof or proof[-1].strip()!="0":
        proof.append("0")
    certificate.write_text("\n".join(proof)+"\n",encoding="ascii",newline="\n")
    valid = verify_archive(formula,certificate,log)
    return dict(summary,status="VERIFIED_UNSAT" if valid else "UNVERIFIED",
                files={x.name:sha(x) for x in (formula,certificate,log)})


def main():
    original = read(RESULT)["cases"]
    body = read(CORPUS)["full"]["W3"]
    assert len(original)==10
    verified = []
    for row in original:
        name,third = row["name"],row["third"]
        if row.get("eyes",{}).get("status")!="INFEASIBLE":
            continue
        source = row["source"]
        positive = test(name+"_bool_control",source["body"],third,True,source["word"])
        assert positive["status"]=="SAT"
        tests = []
        for a,b,cap in [(8,79,False),(3,len(body),False),(8,79,True),(3,len(body),True)]:
            tag = f"{name}_{a}_{b}_{int(cap)}"
            result = test(tag,body[a:b],third,cap)
            print(tag,result["status"],round(result["wall"],2),flush=True)
            tests.append(dict(tag=tag,interval=(a,b),cap=cap,**result))
            if result["status"]=="VERIFIED_UNSAT":
                break
        verified.append(dict(name=name,positive=positive,tests=tests))
        refs = (CORPUS,CHECKER,RESULT,HERE/"PROOF_PLAN.md",Path(__file__))
        (HERE/"proofs.json").write_text(json.dumps(dict(cases=verified,
              hashes={p.relative_to(ROOT).as_posix():sha(p) for p in refs}),
              separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
