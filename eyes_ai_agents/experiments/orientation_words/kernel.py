import math
import numpy as np
from numba import njit

@njit
def token_score(node,spelling,terminal,log_spell_mix):
    fallback=log_spell_mix+spelling
    if node<0 or terminal[node]==-np.inf:return fallback
    known=terminal[node];high=max(known,fallback)
    return high+math.log(math.exp(known-high)+math.exp(fallback-high))

@njit
def objective(key,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha):
    charcounts=np.zeros(37,np.int64);markov=0.;words=0.
    for panel in range(len(bounds)-1):
        node=0;spelling=log_alpha;u=0;v=0;w=0
        for i in range(bounds[panel],bounds[panel+1]):
            c=key[raw[i]];charcounts[c]+=1
            if i-bounds[panel]>=3:markov+=quad[((u*37+v)*37+w)*37+c]
            u=v;v=w;w=c
            if c==36:words+=token_score(node,spelling,terminal,math.log(.1));node=0;spelling=log_alpha
            else:
                if node>=0:node=edges[node,c]
                spelling+=spell_letters[c]
        words+=token_score(node,spelling,terminal,math.log(.1))
    prior=0.
    for c in range(37):prior+=mono[c,charcounts[c]]
    return markov+prior+words,markov+prior,words

@njit
def run(raw,bounds,quad,mono,probabilities,edges,terminal,spell_letters,log_alpha,word_chars,word_lengths,word_cumulative,seed):
    np.random.seed(seed);cumulative=np.cumsum(probabilities);key=np.zeros(166,np.int64)
    for v in range(166):key[v]=min(np.searchsorted(cumulative,np.random.random()),36)
    total=objective(key,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha)[0];best=total;bestkey=key.copy();stats=np.zeros(7,np.int64);tracekeys=np.empty((25,166),np.int64);tracescores=np.empty(25)
    for step in range(250000):
        trial=key.copy();kind=np.random.random();valid=True;wordmove=False
        if kind<.64:
            stats[0]+=1;trial[np.random.randint(166)]=np.random.randint(37)
        elif kind<.8:
            stats[1]+=1;a=np.random.randint(166);b=np.random.randint(166);trial[a]=key[b];trial[b]=key[a]
        else:
            stats[2]+=1;wordmove=True;wi=min(np.searchsorted(word_cumulative,np.random.random()*word_cumulative[-1]),len(word_lengths)-1);length=word_lengths[wi]+2;panel=np.random.randint(len(bounds)-1);available=bounds[panel+1]-bounds[panel]-length
            if available<0:valid=False
            else:
                start=bounds[panel]+np.random.randint(available+1);assigned=np.full(166,-1,np.int64)
                for j in range(length):
                    c=36 if j==0 or j==length-1 else word_chars[wi,j-1];v=raw[start+j]
                    if assigned[v]>=0 and assigned[v]!=c:valid=False;break
                    assigned[v]=c;trial[v]=c
            if not valid:stats[3]+=1
        if valid:
            value=objective(trial,raw,bounds,quad,mono,edges,terminal,spell_letters,log_alpha)[0];stats[6]+=1;delta=value-total;temperature=15.*math.exp(math.log(.5/15.)*step/249999.)
            if delta>=0 or np.random.random()<math.exp(delta/temperature):
                key=trial;total=value;stats[5 if wordmove else 4]+=1
                if total>best:best=total;bestkey=key.copy()
        if (step+1)%10000==0:tracekeys[step//10000]=key;tracescores[step//10000]=total
    return best,bestkey,total,key,stats,tracekeys,tracescores
