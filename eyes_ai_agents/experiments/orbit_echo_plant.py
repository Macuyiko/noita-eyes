from orbit_joint import *
import orbit_joint as j
j.B-= {67,40,42,16,21,26}
p=Path(__file__)
result=solve()
if result:p.with_suffix('.json').write_text(json.dumps(dict(script=sha(p.read_bytes()),dependency=sha(raw),generator=sha(Path(j.__file__).read_bytes()),corpus=sha(C.read_bytes()),key=result,sha=sha(json.dumps(result,sort_keys=True).encode())),indent=2))
