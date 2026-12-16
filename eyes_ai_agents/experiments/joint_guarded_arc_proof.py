import joint_guarded_arc as arc
import hashlib,json,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory,gettempdir
from pysat.solvers import Solver
from pysat.formula import CNF
cnf,_=arc.build()
with Solver(name="glucose42",bootstrap_with=cnf,with_proof=True) as s:
    assert not s.solve()
    proof=s.get_proof()
checker=Path(gettempdir())/"eyes1465-drat.exe"
with TemporaryDirectory() as tmp:
    f=Path(tmp)/"x.cnf";d=Path(tmp)/"x.drat"
    CNF(from_clauses=cnf).to_file(str(f));d.write_bytes(("\n".join(proof)+"\n").encode())
    run=subprocess.run([str(checker),str(f),str(d)],capture_output=True,timeout=300)
    assert b"s VERIFIED" in run.stdout
    print("verified",len(proof),flush=True)
    (arc.m.here/"joint_guarded_arc_proof.json").write_text(json.dumps(dict(verified=True,lines=len(proof),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (f,d,checker,Path(__file__),Path(arc.__file__),Path(arc.fit.__file__),Path(arc.fit.j.__file__),Path(arc.m.__file__),arc.m.src,arc.m.key)})))
