import itertools,math,random,time
import numpy as np
import kernel,optimizer
from common import *
def full(C,W,q):return sum(int(C[a,b])*float(W[(int(q[b])-int(q[a]))%len(q)]) for a,b in zip(*np.nonzero(C)))
def rngstep(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
def reference(C,W,initial,state,steps):
    q=initial.copy();total=full(C,W,q);best=total;key=q.copy();ti=[];td=[];acc=0;n=len(q)
    for step in range(steps):
        draws=[]
        for _ in range(4):state=rngstep(state);draws.append(state)
        r1,r2,r3,r4=draws;p1=r1%n;p2=(p1+(1 if r3&1 else -1))%n if r2%10<8 else (p1+1+r3%(n-1))%n;a=int(np.flatnonzero(q==p1)[0]);b=int(np.flatnonzero(q==p2)[0]);trial=q.copy();trial[a],trial[b]=trial[b],trial[a];value=full(C,W,trial);d=value-total;temp=5*math.exp(math.log(.05/5)*step/max(steps-1,1));take=d>=0 or (r4+.5)/4294967296<math.exp(d/temp)
        if take:
            q=trial;total=value;acc+=1
            if value>best:best=value;key=q.copy()
        ti.append([a,b,int(take),state]);td.append([d,total,best])
    return q,key,total,best,state,acc,np.array(ti),np.array(td)
def main():
    start=time.monotonic();r=ring();k=kernel.stationary(r);P,pi,H=k['P'],k['pi'],k['H'];assert np.max(abs(P.sum(axis=1)-1))<1e-14 and abs(sum(pi)-1)<1e-12 and abs(sum(H)-1)<1e-12
    # Independently enumerate next occurrences and the full joint-state flow.
    joint=np.zeros((114,83));pairs=np.zeros((83,83));alphabet=set(r)
    for ip in range(114):
        for char in alphabet:
            positions=[j for j,v in enumerate(r) if v==char];dest=min(j if j>ip else j+114 for j in positions);d=dest-ip
            assert d<=66 and P[ip,dest%114]==1/37
            for op in range(83):mass=pi[ip]/(37*83);joint[dest%114,(op+d)%83]+=mass;pairs[op,(op+d)%83]+=mass
    assert np.max(abs(joint-pi[:,None]/83))<1e-14 and np.max(abs(pairs-np.array([[H[(b-a)%83]/83 for b in range(83)] for a in range(83)])))<1e-14
    rng=np.random.default_rng(129001);delta_checks=0
    for _ in range(128):
        n=int(rng.integers(3,9));C=rng.integers(0,5,size=(n,n),dtype=np.int64);W=np.log(rng.uniform(.001,1,size=n));q=rng.permutation(n).astype(np.int64);base=full(C,W,q)
        for a in range(n):
            for b in range(a+1,n):
                trial=q.copy();trial[a],trial[b]=trial[b],trial[a];assert abs(optimizer.delta(C,W,q,a,b)-(full(C,W,trial)-base))<1e-9;delta_checks+=1
        shift=int(rng.integers(n));assert abs(full(C,W,(q+shift)%n)-base)<1e-9
        perm=rng.permutation(n);renamed=C[np.ix_(perm,perm)];assert abs(full(renamed,W,q[perm])-base)<1e-9
    maxerr=0.;ties=0
    for i in range(16):
        n=83 if i>=8 else 7;C=(rng.random((n,n))<.06)*rng.integers(0,5,size=(n,n));C=C.astype(np.int64);W=np.log(rng.uniform(.001,1,size=n));q=rng.permutation(n).astype(np.int64);state=int(rng.integers(1,2**32));compiled=optimizer.anneal(C,W,q,state,128,True);ref=reference(C,W,q,state,128)
        assert np.array_equal(compiled[0],ref[0]) and compiled[4:6]==ref[4:6] and np.array_equal(compiled[6],ref[6]);err=float(np.max(abs(compiled[7]-ref[7])));maxerr=max(maxerr,err);assert err<1e-7
        assert abs(full(C,W,compiled[1])-ref[3])<1e-7
        if not np.array_equal(compiled[1],ref[1]):ties+=1
    # Exact population circulant spectrum, using known order only as an oracle.
    pop=np.array([[H[(b-a)%83] for b in range(83)] for a in range(83)]);v=np.exp(2j*np.pi*np.arange(83)/83);lam=np.sum(H*v);assert np.max(abs(pop@v-lam*v))<1e-14
    save(HERE/'preflight.json',dict(status='PASS_STATIONARY_AND_ORDERING_MECHANICS',stationary_iterations=k['iterations'],stationary_residual=k['residual'],joint_max_error=float(np.max(abs(joint-pi[:,None]/83))),pair_max_error=float(np.max(abs(pairs-pop/83))),delta_checks=delta_checks,proposal_trace_steps=16*128,max_trace_error=maxerr,tied_best_map_differences=ties,population_lambda1=[float(lam.real),float(lam.imag)],code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','kernel.py','optimizer.py','preflight.py']},seconds=time.monotonic()-start))
    print(json.dumps(read(HERE/'preflight.json'),indent=2))
if __name__=='__main__':main()
