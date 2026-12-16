import math
import numpy as np
from numba import njit
from experiments.orientation_words.kernel import objective

@njit
def impose(key,raw,start,word,length):
    trial=key.copy();assigned=np.full(166,-1,np.int64)
    for j in range(length+2):
        c=36 if j==0 or j==length+1 else word[j-1];v=raw[start+j]
        if assigned[v]>=0 and assigned[v]!=c:return False,trial
        assigned[v]=c;trial[v]=c
    return True,trial

@njit
def candidate_scores(key,current,raw,bounds,start,length,quad,mono,edges,terminal,spell_letters,log_alpha,word_chars,grouped,group_bounds):
    lo=group_bounds[length-1];hi=group_bounds[length];scores=np.full(hi-lo+1,-np.inf);scores[0]=current;best=current;bestkey=key.copy();invalid=0;identical=0;scored=0
    for at in range(lo,hi):
        valid,trial=impose(key,raw,start,word_chars[grouped[at]],length)
        if not valid:invalid+=1;continue
        if np.all(trial==key):identical+=1;continue
        value=objective(trial,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha)[0];scores[at-lo+1]=value;scored+=1
        if value>best:best=value;bestkey=trial.copy()
    return scores,best,bestkey,invalid,identical,scored

@njit
def run(raw,bounds,quad,mono,probabilities,edges,terminal,spell_letters,log_alpha,word_chars,grouped,group_bounds,seed):
    np.random.seed(seed);cumulative=np.cumsum(probabilities);key=np.zeros(166,np.int64)
    for v in range(166):key[v]=min(np.searchsorted(cumulative,np.random.random()),36)
    total=objective(key,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha)[0];best=total;bestkey=key.copy();stats=np.zeros(9,np.int64);tracekeys=np.empty((16,166),np.int64);tracescores=np.empty(16)
    for sweep in range(16):
        for j in range(12500):
            trial=key.copy();stats[0]+=1;stats[8]+=1
            if np.random.random()<.8:trial[np.random.randint(166)]=np.random.randint(37)
            else:
                a=np.random.randint(166);b=np.random.randint(166);trial[a]=key[b];trial[b]=key[a]
            value=objective(trial,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha)[0];delta=value-total;temperature=15.*math.exp(math.log(.5/15.)*(sweep*12500+j)/199999.)
            if delta>=0 or np.random.random()<math.exp(delta/temperature):
                key=trial;total=value;stats[1]+=1
                if total>best:best=total;bestkey=key.copy()
        for panel in np.random.permutation(len(bounds)-1):
            length=np.random.randint(1,13);available=bounds[panel+1]-bounds[panel]-length-2;assert available>=0;start=bounds[panel]+np.random.randint(available+1)
            scores,blockbest,blockkey,invalid,identical,scored=candidate_scores(key,total,raw,bounds,start,length,quad,mono,edges,terminal,spell_letters,log_alpha,word_chars,grouped,group_bounds)
            stats[2]+=1;stats[3]+=len(scores)-1;stats[4]+=scored;stats[5]+=invalid;stats[6]+=identical;stats[8]+=scored
            if blockbest>best:best=blockbest;bestkey=blockkey.copy()
            peak=np.max(scores);weights=np.exp((scores-peak)/temperature);target=np.random.random()*np.sum(weights);acc=0.;chosen=0
            for i in range(len(weights)):
                acc+=weights[i]
                if acc>target:chosen=i;break
            if chosen>0:
                valid,key=impose(key,raw,start,word_chars[grouped[group_bounds[length-1]+chosen-1]],length);assert valid;total=scores[chosen];stats[7]+=1
        tracekeys[sweep]=key;tracescores[sweep]=total
    return best,bestkey,total,key,stats,tracekeys,tracescores
