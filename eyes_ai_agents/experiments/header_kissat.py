import header_suffix as s
from header_suffix import Path,hashlib,json,C,ProcessPoolExecutor
from pysat.solvers import Kissat404
P=Path(__file__)
class OneShot:
    def __init__(self):self.cnf=[]
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def add_clause(self,cl):self.cnf.append(cl)
    def append_formula(self,clauses):self.cnf.extend(clauses)
    def conf_budget(self,n):self.n=n
    def solve_limited(self,assumptions):
        self.cnf.extend([x] for x in assumptions)
        with Kissat404(bootstrap_with=self.cnf) as k:
            k.conf_budget(self.n)
            ok=k.solve_limited()
            if ok:self.model=k.get_model()
            return ok
    def get_model(self):return self.model
    def accum_stats(self):return dict(conflicts='unavailable')
def task(job):
    s.Cadical195=OneShot
    j,r=job
    old=s.trial
    def trial(rows,g,H,pin=None):
        return old(rows,g,H,pin,150000)
    s.trial=trial
    try:return s.run(job)
    finally:s.trial=old
if __name__=='__main__':
    source=s.P.with_suffix('.json')
    old=json.loads(source.read_bytes())['records']
    jobs=[(i,r['job']) for i,r in enumerate(old) if r['actual']['status']=='None']
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(task,jobs))
    assert all(v['plant']==old[i]['plant'] for (i,r),v in zip(jobs,out))
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,solver='Kissat404',budget=150000,frame='all nine raw0 zero based header inclusive, exposed',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [C,P,source,s.P]})))

