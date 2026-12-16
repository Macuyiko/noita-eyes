import itertools,json,hashlib,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory,gettempdir
from pysat.solvers import Solver
from pysat.formula import CNF
from guard_layout_core import here,build,panels,coverage,back,arc
from guard_layout_short import prior

def audit():
    short=here/"guard_layout_short.json";data=json.loads(short.read_bytes())
    original=json.loads(prior.read_bytes())
    clauses,h=build(panels)
    assert h==list(range(1,84))
    checker=Path(gettempdir())/"eyes1465-drat.exe"
    reports=[]
    for core in data["cores"]:
        ls=core["lits"];cnf=clauses+[[l] for l in ls]
        with Solver(name="glucose42",bootstrap_with=cnf,with_proof=True) as s:
            assert not s.solve()
            proof=s.get_proof()
        with TemporaryDirectory() as tmp:
            f=Path(tmp)/"case.cnf";d=Path(tmp)/"proof.drat"
            CNF(from_clauses=cnf).to_file(str(f));d.write_bytes(("\n".join(proof)+"\n").encode())
            run=subprocess.run([str(checker),str(f),str(d)],capture_output=True,timeout=300)
            assert b"s VERIFIED" in run.stdout
            reports.append(dict(lits=ls,lines=len(proof),cnf_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),proof_sha256=hashlib.sha256(d.read_bytes()).hexdigest()))
            print("verified",len(ls),len(proof),flush=True)
    total=original["total"];union=data["union"]
    (here/"guard_layout_short_audit.json").write_text(json.dumps(dict(proofs=reports,total37=total[37],excluded37=union[37],total_all=sum(total),excluded_all=sum(union),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (short,prior,checker,Path(__file__),here/"guard_layout_core.py",Path(back.__file__),Path(arc.__file__),back.src)}),indent=2))
if __name__=="__main__":audit()
