import atexit,itertools,json,sys,threading,time
from pysat.solvers import Glucose3
atexit.register(lambda:print('PYTHON_ATEXIT_REACHED',flush=True))
n=18;m=n-1;clauses=[[p*m+h+1 for h in range(m)] for p in range(n)]
for h in range(m):
    for p,q in itertools.combinations(range(n),2):clauses.append([-(p*m+h+1),-(q*m+h+1)])
with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
    tick=time.monotonic();timer=threading.Timer(.03,solver.interrupt);timer.start()
    try:answer=solver.solve_limited(expect_interrupt=True)
    finally:timer.cancel();timer.join()
    print(json.dumps({'answer':answer,'elapsed':time.monotonic()-tick,'stats':solver.accum_stats()}),flush=True)
print('NORMAL_MAIN_END',flush=True)
