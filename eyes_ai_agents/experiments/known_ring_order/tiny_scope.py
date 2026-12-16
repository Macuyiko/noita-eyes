"""Disclose which generated tiny examples satisfy the strict move bound."""
import random
from common import *
rng=random.Random(seed('tiny-oracles'));p=read(HERE/'preflight.json');within=[];outside=[]
for i in range(32):
    ring=[rng.randrange(2) for _ in range(5)];order=rng.sample(range(3),3)
    if i%2==0:
        texts=[[rng.choice(ring) for _ in range(4)] for _ in range(2)];rows,traces=encode(ring,order,texts)
        (within if all(t[1]<3 for trace in traces for t in trace) else outside).append(i)
    else:rows=[[rng.randrange(3) for _ in range(4)] for _ in range(2)]
    assert rows==p['oracles'][i]['rows']
result=dict(physical_generated_tiny_examples=16,within_strict_move_model=within,outside_strict_move_model=outside,oracle_SAT=sum(x['status']!='INFEASIBLE' for x in p['oracles']),oracle_UNSAT=sum(x['status']=='INFEASIBLE' for x in p['oracles']),scope='The outside cases are not positive soundness plants for the restricted CP model. All32 remain exhaustive-q status oracles. The separate9316valid physical-word cases and full114-ring sources satisfy their move bounds.',preflight_sha256=sha(HERE/'preflight.json'),code_sha256=sha(__file__))
save(HERE/'tiny_scope.json',result);print(json.dumps(result,indent=2))
