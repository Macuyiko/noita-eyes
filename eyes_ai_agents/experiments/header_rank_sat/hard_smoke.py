import itertools,json,time
from pysat.solvers import Minisat22
n=45;m=44;clauses=[[p*m+h+1 for h in range(m)] for p in range(n)]
for h in range(m):
    for p,q in itertools.combinations(range(n),2):clauses.append([-(p*m+h+1),-(q*m+h+1)])
with Minisat22(bootstrap_with=clauses,with_proof=False) as solver:
    print(json.dumps({'event':'SOLVE_ENTER','time':time.monotonic()}),flush=True);print(solver.solve(),flush=True)
