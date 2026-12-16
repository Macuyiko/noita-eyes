import importlib.util
import itertools
import json
import random
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('entry_model',HERE/'run.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
rng=random.Random(749000);counts=dict(SAT=0,UNSAT=0);fixtures=[]
for n in range(3,7):
    for j in range(64):
        truth=rng.sample(range(n),n)
        d=[sorted({truth[a]}|{b for b in range(n) if rng.random()<0.3}) for a in range(n)]
        conditions=[]
        for _ in range(4):
            left=rng.sample(range(n),rng.choice((1,2)))
            right=set(rng.sample(range(n),rng.choice((1,2))))
            conditions.append((left,right))
        if j%3==0:
            for left,right in conditions:right.add(truth[left[0]])
        expected=[p for p in itertools.permutations(range(n))
                  if all(p[a] in d[a] for a in range(n))
                  and all(any(p[a] in right for a in left) for left,right in conditions)]
        answer=M.solve(d,conditions)
        assert answer['status']==('SAT' if expected else 'UNSAT')
        if answer['permutation']:assert tuple(answer['permutation']) in expected
        counts[answer['status']]+=1
        fixtures.append(dict(n=n,domains=d,conditions=[[left,sorted(right)] for left,right in conditions],
                             oracle_count=len(expected),answer=answer))
out=dict(status='PASS',counts=counts,fixtures=fixtures,
         solver_sha256=sha256((HERE/'run.py').read_bytes()).hexdigest(),
         preflight_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'preflight.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',counts=counts)))
