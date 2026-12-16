import itertools,json
from run import HERE,CHART,model_solver,cp_model
def pack(z,limit):
    triples=[frozenset((2*u+1,2*u+2,s)) for u,s in enumerate(z)]
    single={(i,):s for i,s in enumerate(triples)};all_sets=dict(single);last=single
    for n in range(2,limit+1):
        new={}
        for us,g in last.items():
            for u,s in enumerate(triples):
                if u not in us and s&g:new[tuple(sorted((*us,u)))]=g|s
        all_sets.update(new);last=new
    m=cp_model.CpModel();opts=list(all_sets.items());vs=[m.new_bool_var('') for _ in opts]
    for q in range(83):m.add(sum(v for v,(_,s) in zip(vs,opts) if q in s)<=1)
    m.maximize(sum((100*len(s)-len(us)**2)*v for v,(us,s) in zip(vs,opts)))
    solver,status=model_solver('packing'+str(limit),m,20)
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    chosen=[us for v,(us,s) in zip(vs,opts) if solver.value(v)]
    return chosen

def local(z,us):
    pos={q:i for i,q in enumerate([q for u in us for q in (2*u+1,2*u+2)],1)}
    return [pos.get(z[u],0) for u in us]
if __name__=='__main__':
    z=json.loads(CHART.read_bytes())['recipe']
    for k in [3,4,5,6]:
        selected=pack(z,k)
        print(k,[(len(g),local(z,g)) for g in selected],sum(2*len(g)+1 for g in selected),flush=True)
        (HERE/('packing%d.json'%k)).write_text(json.dumps(selected))
