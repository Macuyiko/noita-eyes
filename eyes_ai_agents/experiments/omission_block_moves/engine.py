"""N156 derivative: kind3 exchanges aligned C/Fblocks, see PLAN.md."""
import importlib.util,math
from pathlib import Path
import numpy as np
from numba import njit
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('local_rank_score_helpers',P.parent/'keyed_rank/run.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
def layout(rows):
    raw,starts,lengths,first,windows,pw,ps=prior.layout([np.array(row,dtype=np.int64) for row in rows]);prev=np.full(len(raw),-1,dtype=np.int64)
    for start,n in zip(starts,lengths):prev[start+1:start+n]=raw[start:start+n-1]
    return raw,prev,starts,lengths,windows,pw,ps
def encode(codes,C):
    out=[]
    for row in codes:
        previous=None;raw=[]
        for code in row:
            deck=C if previous is None else [c for c in C if c!=previous];previous=deck[code];raw.append(previous)
        out.append(raw)
    return out
def decode(rows,C):
    q=[0]*len(C)
    for i,c in enumerate(C):q[c]=i
    return [[q[c] if t==0 else q[c]-int(q[row[t-1]]<q[c]) for t,c in enumerate(row)] for row in rows]
@njit
def full_score(plain,windows,quad,mono,size):
    total=0.;counts=np.zeros(size,dtype=np.int64)
    for v in plain:counts[v]+=1
    for positions in windows:total+=prior.window_score(plain,positions,quad,size)
    for c in range(size):total+=mono[c,counts[c]]
    return total
@njit
def anneal(raw,prev,windows,pw,ps,quad,mono,p1,steps,seed,random_initial,verify,trace):
    np.random.seed(seed);size=len(p1);C=np.arange(83,dtype=np.int64)
    if random_initial:np.random.shuffle(C)
    q=np.empty(83,dtype=np.int64)
    for i in range(83):q[C[i]]=i
    cumulative=np.cumsum(p1);F=np.empty(83,dtype=np.int64)
    for k in range(83):F[k]=min(np.searchsorted(cumulative,np.random.random()),size-1)
    plain=np.empty(len(raw),dtype=np.int64)
    for i in range(len(raw)):
        code=q[raw[i]]
        if prev[i]>=0 and q[prev[i]]<code:code-=1
        plain[i]=F[code]
    counts=np.zeros(size,dtype=np.int64)
    for v in plain:counts[v]+=1
    scores=np.empty(len(windows),dtype=np.float64);total=0.
    for i in range(len(windows)):scores[i]=prior.window_score(plain,windows[i],quad,size);total+=scores[i]
    for c in range(size):total+=mono[c,counts[c]]
    best=total;bestC=C.copy();bestF=F.copy();initialC=C.copy();initialF=F.copy();initial_score=total
    changed=np.empty(len(raw),dtype=np.int64);newletters=np.empty(len(raw),dtype=np.int64);oldletters=np.empty(len(raw),dtype=np.int64);letterdelta=np.zeros(size,dtype=np.int64);marks=np.zeros(len(windows),dtype=np.int64);touched=np.empty(len(windows),dtype=np.int64);trialscores=np.empty(len(windows),dtype=np.float64);mapindices=np.empty(4,dtype=np.int64);oldmap=np.empty(4,dtype=np.int64);attempts=np.zeros(4,dtype=np.int64);accepted=np.zeros(4,dtype=np.int64)
    length_trace=steps if trace else 0;trialC=np.empty((length_trace,83),dtype=np.int64);trialF=np.empty((length_trace,83),dtype=np.int64);stateC=np.empty((length_trace,83),dtype=np.int64);stateF=np.empty((length_trace,83),dtype=np.int64);trace_scores=np.empty((length_trace,5),dtype=np.float64)
    oldC=C.copy();oldF=F.copy()
    for step in range(steps):
        choice=np.random.random();kind=0 if choice<.5 else 1 if choice<.7 else 2 if choice<.9 else 3;attempts[kind]+=1;mapcount=0;u=-1;v=-1;left=-1;right=-1
        if kind==0:
            first=np.random.randint(83);mapindices[0]=first;oldmap[0]=F[first];mapcount=1
            if np.random.random()<.8:F[first]=np.random.randint(size)
            else:
                second=np.random.randint(83);mapindices[1]=second;oldmap[1]=F[second];mapcount=2;F[first]=oldmap[1];F[second]=oldmap[0]
        else:
            if kind==3:
                oldC=C.copy();oldF=F.copy()
                a=np.random.randint(84);b=np.random.randint(84);c=np.random.randint(84)
                while a==b or a==c or b==c:
                    a=np.random.randint(84);b=np.random.randint(84);c=np.random.randint(84)
                cuts=np.sort(np.array([a,b,c]));a=cuts[0];b=cuts[1];c=cuts[2]
                C=np.concatenate((C[:a],C[b:c],C[a:b],C[c:]))
                F=np.concatenate((F[:a],F[b:c],F[a:b],F[c:]))
                for j in range(83):q[C[j]]=j
            else:
                if kind==1:u=np.random.randint(82);v=u+1
                else:
                    u=np.random.randint(83);v=np.random.randint(83)
                    while v==u:v=np.random.randint(83)
                left=C[u];right=C[v];C[u]=right;C[v]=left;q[left]=v;q[right]=u
        length=0
        for i in range(len(raw)):
            code=q[raw[i]]
            if prev[i]>=0 and q[prev[i]]<code:code-=1
            letter=F[code]
            if letter!=plain[i]:changed[length]=i;newletters[length]=letter;length+=1
        delta,used=prior.trial_plain(plain,changed,newletters,length,oldletters,counts,letterdelta,windows,pw,ps,quad,mono,size,scores,marks,step+1,touched,trialscores)
        if verify:assert abs(full_score(plain,windows,quad,mono,size)-total-delta)<1e-6
        temperature=15.*math.exp(math.log(.5/15.)*step/max(steps-1,1));draw=-1.
        if delta<0:draw=np.random.random()
        take=delta>=0 or draw<math.exp(delta/temperature)
        if trace:trialC[step]=C;trialF[step]=F
        if take:
            accepted[kind]+=1;counts+=letterdelta
            for j in range(used):scores[touched[j]]=trialscores[j]
            total+=delta
            if total>best:best=total;bestC=C.copy();bestF=F.copy()
        else:
            for j in range(length):plain[changed[j]]=oldletters[j]
            for j in range(mapcount):F[mapindices[j]]=oldmap[j]
            if kind==1 or kind==2:C[u]=left;C[v]=right;q[left]=u;q[right]=v
            elif kind==3:
                C=oldC;F=oldF
                for j in range(83):q[C[j]]=j
        if verify:assert abs(full_score(plain,windows,quad,mono,size)-total)<1e-6
        if trace:stateC[step]=C;stateF[step]=F;trace_scores[step,0]=delta;trace_scores[step,1]=1.0 if take else 0.0;trace_scores[step,2]=draw;trace_scores[step,3]=total;trace_scores[step,4]=kind
    return best,bestC,bestF,attempts,accepted,initialC,initialF,initial_score,trialC,trialF,stateC,stateF,trace_scores
