import os
os.environ["EYES_CLASS_MODE"]="free"
from joint_pattern_reclass import *
from pysat.formula import CNF as Formula
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import subprocess
from tempfile import gettempdir
checker=Path(gettempdir())/"eyes1465-drat.exe"
words=["0??11?0","0??1?10","0???110","??011?0","??01?10"]
def verify(word):
    clauses=m.cnf+[[v if b=="1" else -v] for v,b in zip(bits,word) if b!="?"]
    with Solver(name="glucose42",bootstrap_with=clauses,with_proof=True) as engine:
        assert engine.solve() is False
        proof=engine.get_proof()
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/"case.cnf";d=Path(tmp)/"case.drat"
        Formula(from_clauses=clauses).to_file(str(f))
        d.write_bytes(("\n".join(proof)+"\n").encode())
        proc=subprocess.run([str(checker),str(f),str(d)],capture_output=True,timeout=300)
        assert b"s VERIFIED" in proc.stdout
        return dict(word=word,cnf=hashlib.sha256(f.read_bytes()).hexdigest(),proof=hashlib.sha256(d.read_bytes()).hexdigest(),verified=True)
if __name__=="__main__":
    with ThreadPoolExecutor(5) as pool:records=list(pool.map(verify,words))
    (m.here/"joint_pattern_reclass_proofs.json").write_text(json.dumps(dict(records=records,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (checker,Path(__file__),m.here/"joint_pattern_reclass.py",Path(m.__file__),m.src,m.key)}),indent=2))
    print("verified",len(records))
