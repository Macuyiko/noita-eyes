import json
import subprocess
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
CHECKER = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def last_occurrences(body):
    rows = {}
    for i,label in enumerate(body):
        rows.setdefault(label,[]).append(i)
    out = [len(body)]*len(body)
    for group in rows.values():
        for a,b in zip(group,group[1:]):
            out[a] = b
    return out


def cnf(body,side,cap=False,pin=None):
    n = len(body)
    relations = last_occurrences(body)
    names = IDPool()
    clauses = []
    points = [{i:names.id(("step",j,i)) for i in range(3)} for j in range(n)]
    times = [[{t:names.id(("card",i,s,t)) for t in range(i,n+1)} for s in range(5)]
             for i in range(n+1)]
    generic = []
    predecessors = [[] for _ in body]
    closures = []
    raw_maps = []
    for j,s in enumerate((3 if side=="head" else 4,0)):
        h,t = 2*j+1,2*j+2
        raw = list(range(5))
        raw[h],raw[s],raw[t] = s,t,h
        raw_maps.append([raw.index(v) for v in range(5)])

    def max_one(lits):
        if len(lits)>1:
            clauses.extend(CardEnc.atmost(lits,1,vpool=names,encoding=EncType.seqcounter).clauses)

    def only_if(var,line):
        clauses.append([-var,*line])

    for a in times:
        for possible in a:
            choices = list(possible.values())
            clauses.append(choices)
            max_one(choices)
    for i,out in enumerate(points):
        clauses.append(list(out.values()))
        max_one(list(out.values()))
        request = relations[i]
        for c in (0,1):
            h,t = 2*c+1,2*c+2
            for s in range(5):
                if s==h:
                    only_if(out[c],[times[i][s][i]])
                else:
                    for eventual,condition in times[i+1][raw_maps[c][s]].items():
                        only_if(out[c],[-condition,times[i][s][eventual]])
            only_if(out[c],[times[i+1][t][request]] if request in times[i+1][t] else [])
        for s in range(1,5):
            for eventual,condition in times[i+1][s].items():
                only_if(out[2],[-condition,times[i][s][eventual]])
        reach = {}
        for j in range(i+1,n+1):
            if j==n:
                if request!=n:
                    continue
                a = names.id(("after",i,j))
                closures.append(a)
            else:
                if request<n and request<j+2:
                    continue
                a = names.id(("after",i,j))
                predecessors[j].append(a)
                only_if(a,[points[j][2]])
                only_if(a,[times[j+1][0][request]])
            only_if(a,[out[2]])
            only_if(a,[times[i][0][j]])
            reach[j] = a
        only_if(out[2],list(reach.values()))
        max_one(list(reach.values()))
        generic.append(reach)
    for incoming in predecessors:
        max_one(incoming)
    if cap:
        clauses.extend(CardEnc.atmost(closures,39,vpool=names,encoding=EncType.seqcounter).clauses)
    word = (0,0,1) if side=="head" else (1,0,0)
    for i in range(n-2):
        local = [points[i+k][u] for k,u in enumerate(word)]
        if relations[i]==i+2:
            clauses.extend([x] for x in local)
        else:
            clauses.append([-x for x in local])
    if pin is not None:
        following = last_occurrences(pin)
        for i,u in enumerate(pin):
            clauses.append([points[i][min(u,2)]])
            if u>1:
                clauses.append([generic[i][following[i]]])
    return names.top,clauses


def test(tag,body,side,cap=False,pin=None):
    started = time.monotonic()
    top,clauses = cnf(body,side,cap,pin)
    deadline = time.monotonic()+30
    with Solver(name="glucose4",bootstrap_with=clauses,with_proof=True) as solver:
        status = None
        while status is None and time.monotonic()<deadline:
            solver.conf_budget(5000)
            status = solver.solve_limited()
        if status:
            one = set(solver.get_model())
            assert all(one.intersection(clause) for clause in clauses)
            return dict(status="SAT",vars=top,clauses=len(clauses),wall=time.monotonic()-started)
        if status is not False:
            return dict(status="UNKNOWN",vars=top,clauses=len(clauses),wall=time.monotonic()-started)
        proof = solver.get_proof() or []
    dimacs = HERE/(tag+".cnf")
    drat = HERE/(tag+".drat")
    log = HERE/(tag+".verify.log")
    with dimacs.open("x",encoding="ascii",newline="\n") as handle:
        handle.write(f"p cnf {top} {len(clauses)}\n")
        handle.writelines(" ".join(map(str,row))+" 0\n" for row in clauses)
    if not proof or proof[-1].strip()!="0":
        proof.append("0")
    drat.write_text("\n".join(proof)+"\n",encoding="ascii",newline="\n")
    verify = subprocess.run([str(CHECKER),str(dimacs),str(drat),"-I","-w","-t","30"],
                            capture_output=True,timeout=45)
    log.write_bytes(verify.stdout+verify.stderr)
    return dict(status="VERIFIED_UNSAT" if verify.returncode==0 and b"s VERIFIED" in verify.stdout
                else "UNVERIFIED",vars=top,clauses=len(clauses),wall=time.monotonic()-started,
                files={p.name:sha(p) for p in (dimacs,drat,log)})


def main():
    full_file,small_file = HERE/"result.json",HERE/"shrink.json"
    pos = read(full_file)["cases"]
    drawn = read(small_file)["cases"]
    rows = read(CORPUS)["full"]
    proof = []
    for p,q in zip(pos,drawn,strict=True):
        side = p["side"]
        assert side==q["side"]
        source = p["source"]
        pinned = test(f"{side}_positive",source["body"],side,True,source["word"])
        assert pinned["status"]=="SAT"
        start,end = q["interval"]
        attempts = []
        for a,b,capped in ((start,end,False),(start,end,True),(3,len(rows["W3"]),False),
                           (3,len(rows["W3"]),True)):
            tag = f"{side}_{a}_{b}_{int(capped)}"
            attempt = test(tag,rows["W3"][a:b],side,capped)
            attempts.append(dict(case=tag,interval=(a,b),cap=capped,**attempt))
            print(side,a,b,capped,attempt["status"],attempt["vars"],attempt["clauses"],
                  round(attempt["wall"],3),flush=True)
            if attempt["status"]=="VERIFIED_UNSAT":
                break
        proof.append(dict(side=side,pinned=pinned,attempts=attempts))
    paths = (CORPUS,full_file,small_file,HERE/"PROOF_PLAN.md",Path(__file__),CHECKER)
    (HERE/"proofs.json").write_text(json.dumps(dict(cases=proof,
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
