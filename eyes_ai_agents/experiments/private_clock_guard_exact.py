"""Finite projective elimination of structurally guarded private-phase clocks."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
from numba import njit
from private_phase_joint import group_at,basis
from private_period_clock import edges,P
from private_clock_guard import returns

HERE=Path(__file__).resolve().parent

@njit
def pass_panel(steps,walk,bad,phase,ts):
    for t,s in ts:
        diff=(walk[phase+s]-walk[phase+t])%83
        if bad[diff]:
            return False
    return True

@njit
def filter_space(b,neq,phases,ts):
    # First nonzero coefficient can be made 1 by common slot rescaling.
    n,dim=b.shape;total=0;injective=0;guarded=0
    survivors=[]
    for lead in range(dim):
        for index in range(83**(dim-1-lead)):
            c=np.zeros(dim,np.int64);c[lead]=1
            rest=index
            for j in range(lead+1,dim):
                c[j]=rest%83;rest//=83
            total+=1
            valid=True
            for i in range(len(neq)):
                val=0
                for j in range(dim):val+=neq[i,j]*c[j]
                if val%83==0:
                    valid=False;break
            if not valid:continue
            injective+=1
            steps=np.empty(n,np.int64)
            for i in range(n):
                v=0
                for j in range(dim):v+=b[i,j]*c[j]
                steps[i]=v%83
            bad=np.zeros(83,np.uint8)
            for step in steps:
                bad[step]=1;bad[(-step)%83]=1
            if bad[0]:continue
            walk=np.zeros(138+n,np.int64)
            for t in range(1,len(walk)):walk[t]=walk[t-1]+steps[(t-1)%n]
            for k,phase in enumerate(phases):
                if phase>=0:
                    if not pass_panel(steps,walk,bad,phase,ts[k]):
                        valid=False;break
                else:
                    anyphase=False
                    for p in range(n):
                        if pass_panel(steps,walk,bad,p,ts[k]):
                            anyphase=True;break
                    if not anyphase:
                        valid=False;break
            if valid:
                guarded+=1
                if len(survivors)<3:survivors.append(steps)
    return total,injective,guarded,survivors

@njit
def cover_node(depth,chosen,nonzero,forms,starts,b,phases,ts,state,answer):
    # Return 0 after covering every ray, 1 for a witness, 2 at the cap.
    state[0]+=1
    if state[0]>16000000:return 2
    dim=len(chosen)
    if depth==dim:
        if not nonzero:return 0
        steps=np.zeros(len(b),np.int64)
        for k in range(len(b)):
            for j in range(dim):steps[k]+=b[k,j]*chosen[j]
            steps[k]%=83
        walk=np.zeros(138+len(steps),np.int64)
        bad=np.zeros(83,np.uint8)
        for step in steps:
            bad[step]=1;bad[(-step)%83]=1
        for t in range(1,len(walk)):walk[t]=walk[t-1]+steps[(t-1)%len(steps)]
        for k,phase in enumerate(phases):
            ok=False
            for z in range(len(steps)) if phase<0 else range(phase,phase+1):
                if pass_panel(steps,walk,bad,z,ts[k]):
                    ok=True;break
            if not ok:return 0
        answer[:]=steps
        return 1
    possible=np.ones(83,np.uint8)
    for i in range(starts[depth],starts[depth+1]):
        val=0
        for j in range(depth):val+=forms[i,j]*chosen[j]
        possible[(-val)%83]=0
    for v in range(83 if nonzero else 2):
        if possible[v]:
            chosen[depth]=v
            status=cover_node(depth+1,chosen,nonzero or v!=0,forms,starts,b,phases,ts,state,answer)
            if status:return status
    return 0

def cover_space(b,neq,phases,ts):
    rows=[neq,b]
    for k,o in enumerate(phases):
        if o<0:continue
        pos=np.vstack((np.zeros((1,b.shape[1]),np.int64),np.cumsum(b[(np.arange(138)+o)%len(b)],axis=0)))%P
        pairs=ts[k]
        differences=pos[pairs[:,1]]-pos[pairs[:,0]]
        for sign in (-1,1):
            rows.append((differences[:,None,:]+sign*b[None,:,:]).reshape(-1,b.shape[1]))
    m=np.vstack(rows)%P
    if np.any(~np.any(m,axis=1)):return 0,0,[]
    dim=b.shape[1]
    # Choose the coordinate order to maximize early pruning.
    missing=list(range(dim));order=[]
    while missing:
        j=max(missing,key=lambda j: np.count_nonzero(~np.any(m[:,[c for c in missing if c!=j]],axis=1)))
        order.append(j);missing.remove(j)
    m=m[:,order]
    last=dim-1-np.argmax(m[:,::-1]!=0,axis=1)
    blocks=[]
    for j in range(dim):
        active=m[last==j]
        inverses=np.array([0]+[pow(i,-1,P) for i in range(1,P)])
        blocks.append(np.unique(active*inverses[active[:,j],None]%P,axis=0))
    starts=np.array([0]+list(np.cumsum([len(x) for x in blocks])))
    state=np.zeros(1,np.int64);answer=np.zeros(len(b),np.int64)
    status=cover_node(0,np.zeros(dim,np.int64),False,np.vstack(blocks),starts,np.ascontiguousarray(b[:,order]),phases,ts,state,answer)
    return status,int(state[0]),answer.tolist()

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    pairfile=HERE/'private_phase_pairs.json'
    pre=json.loads(pairfile.read_bytes())['records']
    d=json.loads(source.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    w=json.loads(prior.read_bytes())['registered']
    seq=('W1','E2','E1','W4','E5','E4','E3','W3','W2')
    ts=tuple(np.array([(t,s) for t,s in combinations(range(len(d[p])),2) if d[p][t]==d[p][s]],np.int64).reshape(-1,2) for p in seq)
    rng=np.random.default_rng(1677)
    # Independently generate full physical keys whose head sets are disjoint
    # after either move; test the finite-field normalization and all-phase gate.
    for _ in range(8):
        true=np.array([17,22,17,22,22],dtype=np.int64)
        ph=rng.integers(0,5,len(seq)); samples=[]
        for i,p in enumerate(seq):
            deck=rng.permutation(P);walk=0;row=[]
            for t in range(len(d[p])):
                row.append(deck[(walk+rng.integers(16))%P]);walk+=true[(t+ph[i])%5]
            samples.append(np.array([(t,s) for t,s in combinations(range(len(row)),2) if row[t]==row[s]],np.int64).reshape(-1,2))
        ph[-3:]=-1
        assert filter_space(true.reshape(-1,1),np.ones((1,1),np.int64),ph,tuple(samples))[2]==1
        status,_,_=cover_space(true.reshape(-1,1),np.ones((1,1),np.int64),ph,tuple(samples))
        assert status==1
    # Cross-check projective enumeration and hyperplane covering, including
    # positive and negative cases, on independent short traces.
    for i in range(16):
        bb=rng.integers(P,size=(4,2))
        tmp=tuple(np.array([[0,1],[2,4]],np.int64) if i%2 else np.array([[0,3]],np.int64) for p in seq)
        aa=np.array([0,1,2,3,0,1,-1,-1,-1],np.int64)
        qq=np.eye(2,dtype=np.int64)
        ref=filter_space(bb,qq,aa,tmp)[2]>0
        assert (cover_space(bb,qq,aa,tmp)[0]==1)==ref
    groups=[('west',seq[:3],(0,2,6,7,8)),('east',seq[3:6],(1,3,4,5))]
    out={}
    for n in range(25,30):
        feasible=[]
        for name,(anchor,second,third),ids in groups:
            links=edges({p:d[p] for p in (anchor,second,third)},[w[i] for i in ids])
            rows=[]
            for rec in pre[name][str(n)]:
                for z in range(n):
                    ph=[0,rec['offset'],z]
                    obj=group_at(links,dict(zip((anchor,second,third),ph)),n)
                    if obj:rows.append((ph,*obj))
            feasible.append(rows)
        counts=Counter();examples=[]
        for wp,_,wn,wb in feasible[0]:
            for ep,ee,en,_ in feasible[1]:
                for off in range(n):
                    counts['tried']+=1
                    eb=np.roll(wb,-off,axis=0)
                    c=basis(ee@eb%P,wb.shape[1])
                    b=wb@c%P
                    ws=wn@b%P
                    if not np.all(np.any(ws,axis=1)):continue
                    es=en@(eb@c%P)%P
                    if not np.all(np.any(es,axis=1)):continue
                    counts['linear']+=1
                    phases=np.array(wp+[(a+off)%n for a in ep]+[-1]*3)
                    neq=np.unique(np.vstack((ws,es)),axis=0)
                    if b.shape[1]>3:
                        status,nodes,answer=cover_space(b,neq,phases,ts)
                        counts['cover_'+str(status)]+=1
                        counts['cover_nodes']+=nodes
                        if status==1 and len(examples)<3:examples.append([phases.tolist(),[answer]])
                        continue
                    total,inj,guard,ss=filter_space(b,neq,phases,ts)
                    counts['directions']+=total;counts['card_injective_within_components']+=inj
                    counts['guard_pass']+=guard
                    if guard and len(examples)<3:examples.append([phases.tolist(),[v.tolist() for v in ss]])
        out[n]=dict(counts=dict(counts),examples=examples)
        print(n,out[n],flush=True)
    pk=HERE/'private_phase_replay.json'
    f=json.loads(pk.read_bytes())['fits'][0]['key']
    cert=[]
    for p,row in d.items():
        diff,pairs=returns(row,f['phases'][p],np.array(f['steps']).reshape(-1,1))
        for x,(t,s) in zip(diff.ravel(),pairs):
            for k,step in enumerate(f['steps']):
                if int(x)%P in (step,(-step)%P):cert.append([s-t,p,t,s,row[t],int(x),k,step])
    result=dict(records=out,shortest_published_key_failure=min(cert),scope='All 1036 cells; nine N1674 equality hypotheses and intra-trio openings; private starting decks and phases, universal no doubles. Necessary guard only. No holdout.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,pairfile,pk,Path(__file__),HERE/'private_phase_joint.py',HERE/'private_clock_guard.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
    print('shortest',min(cert))
if __name__=='__main__':main()

