"""Sound shared-head pruning over an entire fork census, with unresolved slots relaxed."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit,prange,set_num_threads
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_card18_joint import NAMES
PRIOR=HERE/'stutter_all_start_census.json'


@njit
def insert(h,b,heads,blocked):
    dst=(A*h+b*DELTA)%83
    if blocked[h] or heads[dst]>=0 or dst==h or (heads[h]>=0 and heads[h]!=b):return -1
    if heads[h]==b:return 0
    heads[h]=b
    blocked[dst]+=1
    return 1


@njit
def prepare(start,word,base,domains,events,powers,main):
    # Each event constrains the one physical coordinate of its ciphertext card.
    ev=events.copy()
    phases=np.empty(25,np.int16);phases[0]=start
    for i in range(24):
        b=(word>>(23-i))&1
        ev[i]=np.array((main[i],powers[i+1],phases[i],b))
        phases[i+1]=(A*phases[i]+b*DELTA)%83
    assert phases[24]==END
    q=base.copy()
    heads=np.full(83,-1,np.int8);blocked=np.zeros(83,np.int8)
    occupied=np.zeros(83,np.int8)
    for z in q:
        if z>=0:occupied[z]=1
    for c,p,k,b in ev:
        if q[c]>=0 and insert((p*q[c]+k)%83,b,heads,blocked)<0:return False,q,heads,blocked,phases
    # Openings use fewer than 42 distinct labels. Only seek newly forced slots
    # for labels occurring in the physical history, keeping all other domains free.
    touched=np.zeros(83,np.int8)
    for c,p,k,b in ev:touched[c]=1
    while True:
        changed=False
        for c in range(83):
            if q[c]>=0 or not touched[c]:continue
            survivors=0;last=-1
            for z in domains[c]:
                if z<0:break
                if occupied[z]:continue
                h2=heads.copy();d2=blocked.copy()
                valid=True
                for cc,p,k,b in ev:
                    if cc==c and insert((p*z+k)%83,b,h2,d2)<0:
                        valid=False
                        break
                if valid:
                    survivors+=1;last=z
                    if survivors>=2:break
            if survivors==0:return False,q,heads,blocked,phases
            if survivors==1:
                q[c]=last;occupied[last]=1;changed=True
                for cc,p,k,b in ev:
                    if cc==c:assert insert((p*last+k)%83,b,heads,blocked)>=0
        if not changed:break
    return True,q,heads,blocked,phases


@njit
def tree(rows,parents,times,source,powers,q,heads,blocked,phase,limit):
    # Iterative backtracking. Entry phases of branches shared with main are
    # supplied directly. A negative source means use the stored parent state.
    n=len(rows);after=np.empty(n,np.int16)
    nextbit=np.zeros(n,np.int8);added=np.full(n,-1,np.int16)
    i=0;calls=0
    while i>=0:
        if i==n:return 1
        calls+=1
        if calls>limit:return 2
        if added[i]>=0:
            h=added[i];b=heads[h]
            heads[h]=-1;blocked[(A*h+b*DELTA)%83]-=1;added[i]=-1
        if nextbit[i]==2:
            nextbit[i]=0;i-=1
            continue
        b=nextbit[i];nextbit[i]+=1
        k=phase[source[i]] if source[i]>=0 else after[parents[i]]
        z=q[rows[i]]
        if z>=0:
            h=(powers[times[i]]*z+k)%83
            ok=insert(h,b,heads,blocked)
            if ok<0:continue
            if ok==1:added[i]=h
        after[i]=(A*k+b*DELTA)%83
        i+=1
    return 0


def plan(rows,caps):
    main=tuple(ROWS['W1'][1:25]);ids={};steps=[]
    for t in range(1,max(caps.values())+1):
        for n,cap in caps.items():
            if t>cap:continue
            path=tuple(rows[n][1:t+1])
            if path==main[:t] or path in ids:continue
            prev=path[:-1]
            ids[path]=len(steps)
            steps.append((path[-1],ids.get(prev,-1),t,t-1 if prev==main[:t-1] else -1))
    return np.array(steps,dtype=np.int16).T.copy()


@njit(parallel=True)
def scan(starts,words,base,domains,ev,powers,main,plans,limit):
    outcomes=np.empty((len(words),len(plans)),np.uint8)
    for j in prange(len(words)):
        valid,q,heads,blocked,phase=prepare(starts[j],words[j],base,domains,ev,powers,main)
        if not valid:
            outcomes[j,:]=0;continue
        for k in range(len(plans)):
            p=plans[k]
            outcomes[j,k]=tree(p[0],p[1],p[2],p[3],powers,q,heads.copy(),blocked.copy(),phase,limit)
    return outcomes


def inputs(slot=None):
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used={c for r in ROWS.values() for c in r[1:26]}|set(req)
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    _,cnf,_,dom,choices,_=build(parts,req,A,DELTA)
    if slot is not None:cnf.append([x for x,z in dom[18] if z==slot])
    live=supported(cnf,choices)
    domains=np.full((83,83),-1,np.int16)
    base=np.full(83,-1,np.int16)
    for c,ls in dom.items():
        zs=sorted({z for x,z in ls if x in live})
        domains[c,:len(zs)]=zs
        if len(zs)==1:base[c]=zs[0]
    ev=np.array([(0,0,0,0)]*24+[(c,p,k,b) for c,ls in req.items() for p,k,b in ls],dtype=np.int16)
    return base,domains,ev,np.array([pow(A,t-1,83) for t in range(26)],dtype=np.int16),np.array(ROWS['W1'][1:25],dtype=np.int16)


def main():
    set_num_threads(16)
    data=json.loads(PRIOR.read_bytes())
    starts=np.repeat(np.arange(83,dtype=np.int16),data['counts'])
    words=np.array([w for ls in data['words'] for w in ls],dtype=np.int32)
    ctrl=dict(ROWS)
    for i,n in enumerate(NAMES):ctrl[n]=ROWS[n][:25]+ROWS[NAMES[(i+1)%6]][25:]
    plans=(plan(ROWS,{'W2':13,'E3':24,'W3':25}),plan(ROWS,{n:25 for n in NAMES}),plan(ctrl,{n:25 for n in NAMES}))
    args=inputs()
    status=scan(starts,words,*args,plans,384)
    check=HERE/'stutter_word_refits.json'
    witnesses=json.loads(check.read_bytes())['cross']
    # The N1736 cross-check contains exactly the 392 physically realizable
    # reduced-test words at phase 1; relaxation may never reject one.
    assert len(witnesses)==392
    assert set(int(w,2) for w in witnesses)<=set(words[(starts==1)&(status[:,0]!=0)].tolist())
    # The known all-panel key fits through raw24, with the same fork.
    from stutter_word_census import KEY
    known=int(json.loads((HERE/'stutter_word_census.json').read_bytes())['known'],2)
    assert scan(np.array([1]),np.array([known]),*args,(plan(ROWS,{n:24 for n in NAMES}),),384)[0,0]!=0
    # Disjunction of exact failures: the short projection is necessary for both
    # real and control. W3's displaced cell still reads 18.
    assert ROWS['W3'][25]==ctrl['W3'][25]
    # Within each 18 placement, first try each branch alone; then the joint
    # path. A failure at either level suffices. Caps retain the candidate.
    branchplans=tuple(plan(ROWS,{n:25}) for n in NAMES)
    ctrlplans=tuple(plan(ctrl,{n:25}) for n in NAMES)
    caps=(plan(ROWS,{'W2':13}),plan(ROWS,{'E3':24}),plan(ROWS,{'W3':25}))
    conditional=np.zeros((len(words),3),dtype=np.bool_)
    slot_counts=[]
    for slot in args[1][18]:
        if slot<0:break
        sub=inputs(int(slot))
        # Skip histories already ruled out by the sound unconditioned screen.

        # For calibration include every history that passed the short screen,
        # since downstream all-panel failures do not imply a failed short read.
        pos=np.flatnonzero(status[:,0]!=0)
        verdict=scan(starts[pos],words[pos],*sub,caps+branchplans+ctrlplans+plans,256)
        short=np.all(verdict[:,:3]!=0,axis=1)&(verdict[:,-3]!=0)
        real=short&np.all(verdict[:,3:9]!=0,axis=1)&(verdict[:,-2]!=0)&(status[pos,1]!=0)
        displaced=short&np.all(verdict[:,9:15]!=0,axis=1)&(verdict[:,-1]!=0)&(status[pos,2]!=0)
        conditional[pos,0]|=short
        conditional[pos,1]|=real
        conditional[pos,2]|=displaced
        slot_counts.append([int(slot),int(short.sum()),int(real.sum()),int(displaced.sum())])
    assert set(int(w,2) for w in witnesses)<=set(words[(starts==1)&conditional[:,0]].tolist())
    own_slot=KEY['q']['18']
    own=scan(np.array([1]),np.array([known]),*inputs(own_slot),(plan(ROWS,{n:24 for n in NAMES}),),384)
    assert own[0,0]!=0
    stats=[]
    for s in range(83):
        ss=status[starts==s]
        stats.append(dict(start=s,total=len(ss),conditional=conditional[starts==s].sum(axis=0).tolist(),counts=[np.bincount(ss[:,i],minlength=3).tolist() for i in range(3)],
                          remaining=[int(np.count_nonzero((ss[:,0]!=0)&(ss[:,i]!=0))) for i in (1,2)]))
    print(status.shape,[np.bincount(status[:,i],minlength=3).tolist() for i in range(3)],np.sum([r['remaining'] for r in stats],axis=0))
    print('conditional survivors',conditional.sum(axis=0),flush=True)
    paths=[Path(__file__),PRIOR,CORPUS,check,HERE/'stutter_word_census.py',HERE/'stutter_slot_support.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_class_histories.py']
    dest=Path(__file__).with_suffix('.npz')
    np.savez_compressed(dest,status=status,conditional=conditional)
    paths.append(dest)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(stats=stats,slot_counts=slot_counts,limit=384,conditional_limit=256,coords='raw1:26; status in N1737 order: 0 exact rejection, 1 relaxed witness, 2 capped. Columns: W3 core, actual, displaced',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))


if __name__=='__main__':main()

