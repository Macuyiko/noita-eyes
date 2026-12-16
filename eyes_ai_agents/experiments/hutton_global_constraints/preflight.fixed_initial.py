import itertools,json,random,time
from pathlib import Path
import z3
import worker
HERE=Path(__file__).resolve().parent
def transform(row,key,n,decrypt):
    positions=list(range(n));out=[]
    for t,c in enumerate(row):
        front=positions.index(0);i=positions[c];j=(i+(-1 if decrypt else 1)*(key[t%len(key)]+front+1))%n
        p=positions.index(j);out.append(p);positions[c],positions[p]=j,i
    return out
def main():
    rng=random.Random(333000);cases=[]
    for index in range(32):
        key=[rng.randrange(1,6) for _ in range(2)];support=sorted(rng.sample(range(5),rng.randrange(1,6)))
        plain=[[rng.choice(support) for _ in range(6)] for _ in range(2)]
        raw=[transform(row,key,5,False) for row in plain]
        if index%2:raw[0][-1]=rng.randrange(5)
        expected=[list(k) for k in itertools.product(range(1,6),repeat=2) if all(all(c in support for c in transform(row,k,5,True)) for row in raw)]
        job={'n':5,'period':2,'support':support,'prefixes':raw,'timeout_ms':5000}
        solver,ks,nodes=worker.build(job);answers=[]
        while True:
            answer=solver.check();assert answer!=z3.unknown
            if answer==z3.unsat:break
            got=[solver.model().eval(k).as_long() for k in ks];answers.append(got)
            solver.add(z3.Or([k!=v for k,v in zip(ks,got)]))
        assert sorted(answers)==expected
        cases.append({'job':job,'keys':expected,'nodes':len(nodes)})
    assert any(not c['keys'] for c in cases)
    key=[83,1,41,7,66,33,2];plain=[[0,78,35,1,2,3,78,26,13,22,9,0,35,78]]
    raw=[transform(p,key,83,False) for p in plain]
    job={'n':83,'period':7,'support':list(range(36))+[78],'prefixes':raw,'timeout_ms':5000,'fixed_key':key}
    solver,ks,_=worker.build(job);assert solver.check()==z3.sat
    report={'status':'PASS','worker_sha256':worker.digest((HERE/'worker.py').read_bytes()),'z3_version':z3.get_version_string(),'tiny_cases':cases,'fixed83':{'job':job,'plaintext':plain}}
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS 32 exhaustive tiny cases and fixed83 fixture',flush=True)
if __name__=='__main__':main()
