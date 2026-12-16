import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PARAM=(7,3,1,3)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def encrypt(words,key,param=PARAM):
    p,d,s,k=param; rows=[]
    for word in words:
        deck=list(key); row=[]
        for h in word:
            row.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
        rows.append(row)
    return rows

def decode(rows,key,param=PARAM):
    p,d,s,k=param
    for row in rows:
        deck=list(key)
        for c in row:
            h=deck.index(c)
            if h>=k: return False
            j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s] if s else deck
    return True

def brute(rows): return [list(key) for key in it.permutations(range(7)) if decode(rows,key)]

def graph(rows):
    children=[{}]; edges=[]
    for row in rows:
        node=0
        for c in row:
            if c not in children[node]:
                child=len(children); children[node][c]=child; children.append({}); edges.append((node,c,child))
            node=children[node][c]
    return children,edges

def model(rows,param=PARAM):
    p,d,s,k=param; children,edges=graph(rows); xcount=len(children)*p*p
    nvars=xcount+len(edges)*(p-1)*k
    low=np.zeros(nvars); high=np.ones(nvars)
    eqr=[]; eqc=[]; eqv=[]; rhs=[]; ur=[]; uc=[]; uv=[]; ub=[]
    def x(v,a,j): return v*p*p+a*p+j
    def z(e,c,a,i): return xcount+e*(p-1)*k+(a if a<c else a-1)*k+i
    def eq(terms,value=0):
        r=len(rhs); rhs.append(value)
        for col,val in terms: eqr.append(r); eqc.append(col); eqv.append(val)
    for node in range(len(children)):
        for a in range(p): eq([(x(node,a,j),1) for j in range(p)],1)
        for j in range(p): eq([(x(node,a,j),1) for a in range(p)],1)
    for e,(node,c,child) in enumerate(edges):
        for i in range(k,p): high[x(node,c,i)]=0
        for i in range(k):
            eq([(z(e,c,a,i),1) for a in range(p) if a!=c]+[(x(node,c,i),-1)])
            for a in range(p):
                if a==c: continue
                row=len(ub); ub.append(0)
                ur.extend([row,row]); uc.extend([z(e,c,a,i),x(node,a,(i+d)%p)]); uv.extend([1,-1])
        for a in range(p):
            for j in range(p):
                terms=[(x(child,a,(j+s)%p),1)]
                if a==c: terms.append((x(node,a,(j-d)%p),-1))
                else:
                    terms.append((x(node,a,j),-1))
                    if j<k: terms.append((z(e,c,a,j),-1))
                    h=(j-d)%p
                    if h<k: terms.append((z(e,c,a,h),1))
                eq(terms)
    aeq=coo_matrix((eqv,(eqr,eqc)),shape=(len(rhs),nvars)).tocsr()
    aub=coo_matrix((uv,(ur,uc)),shape=(len(ub),nvars)).tocsr()
    return dict(eq=aeq,b=np.array(rhs),ub=aub,bub=np.array(ub),bounds=np.column_stack([low,high]),
                edges=edges,nodes=len(children),variables=nvars,xcount=xcount)

def physical_vector(rows,key,mod,param=PARAM):
    p,d,s,k=param; values=np.zeros(mod['variables']); states=[None]*mod['nodes']; states[0]=list(key)
    for e,(node,c,child) in enumerate(mod['edges']):
        deck=states[node][:]; h=deck.index(c); assert h<k
        partner=deck[(h+d)%p]; index=mod['xcount']+e*(p-1)*k+(partner if partner<c else partner-1)*k+h
        values[index]=1; j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
        states[child]=deck[-s:]+deck[:-s] if s else deck
    for node,deck in enumerate(states):
        for j,a in enumerate(deck): values[node*p*p+a*p+j]=1
    return values

def fit(name,rows,case,archive):
    start=time.monotonic(); mod=model(rows); rng=np.random.default_rng(846100+case); calls=[]; accepted=None
    for trial in range(17):
        if time.monotonic()-start>120: break
        objective=np.zeros(mod['variables'])
        if trial: objective[:49]=rng.uniform(-1,1,49)
        result=linprog(objective,A_ub=mod['ub'],b_ub=mod['bub'],A_eq=mod['eq'],b_eq=mod['b'],
                       bounds=mod['bounds'],method='highs',options={'time_limit':10,'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
        rec=dict(trial=trial,status=int(result.status),message=result.message,iterations=int(result.nit))
        if result.x is not None:
            value=result.x; archive[f'{name}_{trial}']=value
            eqerr=float(np.max(np.abs(mod['eq']@value-mod['b']))); uberr=float(max(0,np.max(mod['ub']@value-mod['bub'])))
            bounderr=float(max(0,np.max(mod['bounds'][:,0]-value),np.max(value-mod['bounds'][:,1])))
            assert max(eqerr,uberr,bounderr)<1e-6
            root=value[:49].reshape(7,7); positions=np.argmax(root,axis=1); near=float(np.max(np.minimum(np.abs(root),np.abs(root-1))))
            rec.update(eq_error=eqerr,ub_error=uberr,bound_error=bounderr,root_fractionality=near,
                       root_fractional_cells=int(((root>1e-6)&(root<1-1e-6)).sum()),objective=float(objective@value))
            if near<1e-6 and len(set(map(int,positions)))==7:
                key=[None]*7
                for c,q in enumerate(positions): key[int(q)]=c
                assert decode(rows,key); accepted=key; rec['integral_key']=key
        calls.append(rec)
        if accepted is not None: break
    answer=dict(name=name,rows=rows,calls=calls,key=accepted,seconds=time.monotonic()-start,
                nodes=mod['nodes'],variables=mod['variables'],equalities=mod['eq'].shape[0],inequalities=mod['ub'].shape[0],objective_seed=846100+case)
    print(name,'KEY',accepted,'CALLS',len(calls),'FRACTIONAL',[c.get('root_fractional_cells') for c in calls],'SECONDS',answer['seconds'],flush=True)
    return answer

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    controls=[]; archive={}; jobs=[]; results=[]
    for case in range(2):
        rng=random.Random(846000+case); key=rng.sample(range(7),7); words=[[rng.randrange(3) for _ in range(24)] for _ in range(3)]
        full=encrypt(words,key); train=[r[:18] for r in full]; valid=brute(train); assert key in valid
        attempts=0; negative=None
        for panel,row in enumerate(train):
            if negative is not None: break
            for t,old in enumerate(row):
                if negative is not None: break
                for new in range(7):
                    if new==old or t and row[t-1]==new or t+1<len(row) and row[t+1]==new: continue
                    candidate=[r[:] for r in train]; candidate[panel][t]=new; attempts+=1
                    if not brute(candidate): negative=candidate; corruption=[panel,t,old,new]; break
        assert negative is not None
        mod=model(train); truth=physical_vector(train,key,mod)
        assert np.max(np.abs(mod['eq']@truth-mod['b']))==0 and np.max(mod['ub']@truth-mod['bub'])<=0
        archive[f'truth{case}']=truth
        controls.append(dict(seed=846000+case,key=key,words=words,full=full,train=train,valid_keys=valid,
                             negative=negative,corruption=corruption,negative_attempts=attempts))
        jobs.extend([(f'positive{case}',train,2*case),(f'negative{case}',negative,2*case+1)])
    for name,rows,seedcase in jobs: results.append(fit(name,rows,seedcase,archive))
    for i,source in enumerate(controls):
        found=results[2*i]['key']; forecast=None
        if found is not None: forecast=encrypt(source['words'],found)
        results[2*i]['reserve_matches']=None if forecast is None else sum(a==b for r,s in zip(forecast,source['full']) for a,b in zip(r[18:],s[18:]))
        results[2*i]['exact_source_key']=found==source['key']
    np.savez_compressed(HERE/'primal.npz',**archive); save('controls.json',controls)
    import scipy
    save('result.json',dict(parameter=PARAM,scipy=scipy.__version__,results=results,full83_unrun=True,
         hashes={str(p.relative_to(ROOT)):sha(p) for p in [cp,HERE/'PLAN.md',HERE/'run.py',HERE/'controls.json',HERE/'primal.npz']}))

if __name__=='__main__': main()
