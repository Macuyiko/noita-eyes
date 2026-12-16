import swap_wire_verify as audit
from swap_wire import edges,windows,src
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import json
p=Path(__file__)
def core(weak):
    out=[]
    fixed=edges(True)
    for k,(a,i,b,j,n) in windows.items():
        seq=[((a,i+t),(b,j+t)) for t in range(n)]
        cuts=[t for t,x in enumerate(seq) if x in fixed]
        out.extend(seq[min(cuts):max(cuts)+1])
    assert len(out)==123 and set(fixed)<=set(out)
    return out
def run(d):
    audit.edges=core
    return audit.certify((d,False))
if __name__=='__main__':
    assert sha256(audit.tool.read_bytes()).hexdigest()=='6345fcfd6477063d742c2d5998f556856ffb5a28a3370446872ff86a16f67918'
    with ProcessPoolExecutor(6) as ex:out=list(ex.map(run,range(1,42)))
    files=[src,p,p.with_name('swap_wire_verify.py'),p.with_name('swap_wire.py')]
    p.with_suffix('.json').write_text(json.dumps(dict(ties=core(False),results=out,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
