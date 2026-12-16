import itertools,json,time
from pysat.solvers import Glucose3
pigeons=45;holes=44;clauses=[[p*holes+h+1 for h in range(holes)] for p in range(pigeons)]
for h in range(holes):
    for p,q in itertools.combinations(range(pigeons),2):clauses.append([-(p*holes+h+1),-(q*holes+h+1)])
with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
    print(json.dumps({'event':'SOLVE_ENTER','time':time.monotonic()}),flush=True)
    print(solver.solve(),flush=True)
