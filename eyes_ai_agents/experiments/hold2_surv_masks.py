from hold2_surv import *
src=Path(__file__)
def cuts():
    return json.loads(src.with_name('hold2_surv.json').read_text())['cuts']
def make(mode):
    m=cp.CpModel()
    b={(k,t):m.new_bool_var('')for k,t,a,g in E}
    for edges,out in O:m.add_allowed_assignments([b[x]for x in edges],list(out))
    for z in cuts():m.add_bool_or([b[k,t]for k,l,r in z for t in range(l,r)])
    if mode:
        for i in [19,23]:m.add_bool_or([b['H3',t]for t in range(i,i+3)])
    return m,b
class Acc(cp.CpSolverSolutionCallback):
    def __init__(self,b):
        super().__init__();self.b=b;self.raw=0;self.masks=[]
    def on_solution_callback(self):
        self.raw+=1
        ed={k:[t for t in range(len(G[k])) if self.value(self.b[k,t])]for k in G}
        seg=list(split(ed,0))
        if all(ok(v)for v in itertools.chain(((x,)for x in seg),itertools.combinations(seg,2))):self.masks.append(ed)
        if self.raw>=10001:self.stop_search()
def ways():
    w=[1]+[0]*154
    for e,o in O:w=[sum(w[j-sum(p)]for p in o if sum(p)<=j)for j in range(len(w))]
    return w
if __name__=='__main__':
    m,b=make(True);m.minimize(sum(b.values()));s=cp.CpSolver();s.parameters.num_search_workers=6
    assert s.solve(m)==cp.OPTIMAL
    n=int(s.objective_value);print(n,ways()[n],flush=True)
    m.clear_objective();m.add(sum(b.values())==n)
    cb=Acc(b);s.parameters.enumerate_all_solutions=True;s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=25
    status=s.solve(m,cb)
    print(s.status_name(status),cb.raw,len(cb.masks),flush=True)
    src.with_suffix('.json').write_text(json.dumps(dict(n=n,ways=ways(),status=s.status_name(status),raw=cb.raw,masks=cb.masks)))
