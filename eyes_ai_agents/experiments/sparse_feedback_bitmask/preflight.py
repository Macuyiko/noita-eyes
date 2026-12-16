import itertools,json,random
from pathlib import Path
import z3
import worker
P=Path(__file__).resolve().parent
def canonical(q):
    n=len(q);a=pow((q[1]-q[0])%n,-1,n);return [((v-q[0])*a)%n for v in q]
def main():
    rng=random.Random(340000);cases=[]
    for i in range(16):
        n=5 if i<8 else 7;cap=1+i%3;q=canonical(rng.sample(range(n),n));support=rng.sample(range(1,n),cap);walk=[rng.randrange(n)]
        for t in range(16):walk.append(q.index((q[walk[-1]]+rng.choice(support))%n))
        edges=sorted(set(zip(walk,walk[1:])))
        if i%2:edges=sorted(set(edges+[(rng.randrange(n),rng.randrange(n))]))
        expected=[]
        for tail in itertools.permutations(range(2,n)):
            trial=[0,1]+list(tail);ds={(trial[b]-trial[a])%n for a,b in edges}
            if 0 not in ds and len(ds)<=cap:expected.append(trial)
        job={'n':n,'cap':cap,'edges':[list(e) for e in edges],'timeout_ms':5000};solver,variables,mask=worker.build(job);found=[]
        while True:
            ans=solver.check();assert ans!=z3.unknown
            if ans==z3.unsat:break
            got=[solver.model().eval(v).as_long() for v in variables];found.append(got);solver.add(z3.Or([v!=x for v,x in zip(variables,got)]))
        assert sorted(found)==expected;cases.append({'job':job,'keys':expected})
    job={'n':5,'cap':4,'edges':[[0,0]],'timeout_ms':5000};s,_,_=worker.build(job);assert s.check()==z3.unsat
    q=canonical(rng.sample(range(83),83));job83={'n':83,'cap':82,'edges':[[a,b] for a in range(83) for b in range(83) if a!=b],'timeout_ms':5000,'fixed_q':q}
    s,_,_=worker.build(job83);answer=s.check()
    r={'status':'PASS' if answer==z3.sat else 'FAILED_FIXED83_GATE','worker_sha256':worker.sha(P/'worker.py'),'cases':cases,'selfloop':job,'fixed83':{'job':job83,'status':str(answer),'reason':s.reason_unknown() if answer==z3.unknown else None}}
    (P/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);assert r['status']=='PASS'
if __name__=='__main__':main()
