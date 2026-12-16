import json
import random
import time
import numpy as np
from scipy.optimize import linprog
from run import HERE,ROOT,sha,save,encrypt,decode,model,physical_vector

PARAM=(13,5,1,6)

def main():
    controls=[]; results=[]; archive={}
    for case in range(2):
        begin=time.monotonic(); rng=random.Random(846200+case); key=rng.sample(range(13),13)
        words=[[rng.randrange(6) for _ in range(52)] for _ in range(3)]
        full=encrypt(words,key,PARAM); train=[r[:39] for r in full]; mod=model(train,PARAM)
        truth=physical_vector(train,key,mod,PARAM)
        assert np.max(np.abs(mod['eq']@truth-mod['b']))==0 and np.max(mod['ub']@truth-mod['bub'])<=0
        archive[f'truth{case}']=truth
        controls.append(dict(seed=846200+case,key=key,words=words,full=full,train=train))
        draws=np.random.default_rng(846300+case); calls=[]; found=None
        for trial in range(17):
            if time.monotonic()-begin>120: break
            objective=np.zeros(mod['variables'])
            if trial: objective[:169]=draws.uniform(-1,1,169)
            started=time.monotonic()
            solved=linprog(objective,A_ub=mod['ub'],b_ub=mod['bub'],A_eq=mod['eq'],b_eq=mod['b'],
                           bounds=mod['bounds'],method='highs',options={'time_limit':10,'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
            call=dict(trial=trial,status=int(solved.status),message=solved.message,iterations=int(solved.nit),seconds=time.monotonic()-started)
            if solved.x is not None:
                value=solved.x; archive[f'case{case}_{trial}']=value
                errors=[float(np.abs(mod['eq']@value-mod['b']).max()),float(max(0,np.max(mod['ub']@value-mod['bub']))),
                        float(max(0,np.max(mod['bounds'][:,0]-value),np.max(value-mod['bounds'][:,1])))]
                assert max(errors)<1e-6
                root=value[:169].reshape(13,13); near=float(np.minimum(abs(root),abs(root-1)).max())
                call.update(errors=errors,root_fractional_cells=int(((root>1e-6)&(root<1-1e-6)).sum()),root_fractionality=near)
                if near<1e-6:
                    positions=np.argmax(root,axis=1); assert len(set(map(int,positions)))==13; found=[None]*13
                    for c,q in enumerate(positions): found[int(q)]=c
                    assert decode(train,found,PARAM); call['integral_key']=found
            calls.append(call)
            print('CASE',case,'TRIAL',trial,'STATUS',call['status'],'FRACTIONAL',call.get('root_fractional_cells'),'SECONDS',call['seconds'],flush=True)
            if found is not None or solved.status!=0: break
        prediction=None if found is None else encrypt(words,found,PARAM)
        result=dict(case=case,calls=calls,key=found,exact_source_key=found==key,
                    reserve_matches=None if prediction is None else sum(a==b for r,s in zip(prediction,full) for a,b in zip(r[39:],s[39:])),
                    seconds=time.monotonic()-begin,nodes=mod['nodes'],variables=mod['variables'],equalities=mod['eq'].shape[0],inequalities=mod['ub'].shape[0])
        results.append(result)
        # Persist each completed case; no restart if a later case is interrupted.
        np.savez_compressed(HERE/'ramp13_primal.npz',**archive); save('ramp13_controls.json',controls)
        save('ramp13.json',dict(parameter=PARAM,results=results,hashes={str(p.relative_to(ROOT)):sha(p) for p in
            [HERE/'RAMP13_PLAN.md',HERE/'ramp13.py',HERE/'run.py',HERE/'ramp13_controls.json',HERE/'ramp13_primal.npz',ROOT/'data/corpus.json']}))
        if found is None: break

if __name__=='__main__': main()
