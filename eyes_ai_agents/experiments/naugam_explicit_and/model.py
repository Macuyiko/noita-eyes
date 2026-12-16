import hashlib
import importlib.util
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,vstack

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
dense=load('dense_base_N846',ROOT/'experiments/naugam_swap_flow/run.py')
oracle=load('independent_N846',ROOT/'experiments/naugam_swap_flow/check.py')
assert sha(ROOT/'experiments/naugam_swap_flow/run.py')=='2e29205a3ee6b751c652ae828a6fd8b8ae56db9f50d66d1b585928ec1613966c'

def model(rows,param):
    p,d,s,k=param; mod=dense.model(rows,param); rr=[]; cc=[]; vv=[]; rhs=[]
    for e,(v,c,w) in enumerate(mod['edges']):
        for h in range(k):
            head=v*p*p+c*p+h
            for a in range(p):
                if a==c:continue
                z=mod['xcount']+e*(p-1)*k+(a if a<c else a-1)*k+h
                partner=v*p*p+a*p+(h+d)%p
                r=len(rhs); rhs.append(0); rr.extend([r,r]); cc.extend([z,head]); vv.extend([1,-1])
                r=len(rhs); rhs.append(1); rr.extend([r,r,r]); cc.extend([head,partner,z]); vv.extend([1,1,-1])
    cuts=coo_matrix((vv,(rr,cc)),shape=(len(rhs),mod['variables'])).tocsr()
    mod['base_inequalities']=len(mod['bub']); mod['and_rows']=len(rhs)
    mod['ub']=vstack([mod['ub'],cuts],format='csr'); mod['bub']=np.r_[mod['bub'],rhs]
    return mod

def check_products(rows,param,value):
    p,d,s,k=param; _,edges=dense.graph(rows); xcount=(len(edges)+1)*p*p; maximum=0.0
    for e,(v,c,w) in enumerate(edges):
        for h in range(k):
            head=value[v*p*p+c*p+h]
            for a in range(p):
                if a==c:continue
                z=value[xcount+e*(p-1)*k+(a if a<c else a-1)*k+h]
                partner=value[v*p*p+a*p+(h+d)%p]
                maximum=max(maximum,float(z-head),float(head+partner-z-1))
    assert maximum<1e-6
    return maximum
