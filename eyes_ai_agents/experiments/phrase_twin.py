import phrase_alt as a
import phrase_var as v
from pathlib import Path
import random,json,hashlib
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__);J=v.Q.with_suffix('.json')
R=json.loads(J.read_bytes())['results'][1]
rng=random.Random(2213)
for i in range(100):
    state=rng.getstate();key=v.gen(a.M,rng,a.L)
    if key and v.replay(key)==R['tape']:break
else:raise AssertionError
def gen(M,r,L):
    r.setstate(state);return v.gen(M,r,L)
def run(site):
    a.R=R;a.gen=gen;a.replay=v.replay
    return a.alt(site)
if __name__=='__main__':
    jobs=[(k,i)for k in R['tape']for i in range(1,len(a.D[k])) if str((k,i)) not in a.called]
    with ProcessPoolExecutor(8) as pool:out=list(pool.map(run,jobs))
    print(len(out),[e['site']for e in out if 'key' not in e])
    files=[a.C,P,a.P,v.Q,v.F,J,a.pr,a.A]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in files},coordinates='raw body 1..end, W1 E2 E1',results=out))+'\n')
