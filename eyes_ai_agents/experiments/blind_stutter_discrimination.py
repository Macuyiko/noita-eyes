"""Matched fresh-key experiments on how diagnostic a stutter mask is."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

HERE=Path(__file__).parent
CORPUS=HERE.parent/'data/corpus.json'
# Two synchronized body openings; only equality after the first differing cell is scored.
WINDOWS=[('E1','W1',25,24),('E4','E5',21,21)]

@njit
def shuffle(k):
    # New slot h reads old slot p[h]. All readable slots draw from outside the
    # read window, so consecutive outputs cannot coincide under any input.
    spare=np.random.permutation(np.arange(k,83))
    rest=np.concatenate((np.arange(k),spare[k:]))
    return np.concatenate((spare[:k],np.random.permutation(rest)))

@njit
def perturb(base,k,d):
    p=base.copy()
    for _ in range(d):
        i=np.random.randint(83)
        a,b=(0,k) if i<k else (k,83)
        j=np.random.randint(a,b-1)
        if j>=i:j+=1
        p[i],p[j]=p[j],p[i]
    return p

@njit
def draw(k,skew):
    if skew and np.random.random()<0.65:return np.random.randint(max(2,k//4))
    return np.random.randint(k)

@njit
def generate(seed,count):
    masks=np.zeros((count,3,45),np.int8)
    meta=np.zeros((count,5),np.int16)
    sizes=np.array([26,37,41])
    for n in range(count):
        np.random.seed(seed+n)
        k=sizes[np.random.randint(3)]
        nc=np.random.randint(2,5)
        cl=np.random.permutation(k)%nc
        if n%2==0:
            cl[np.random.permutation(k)[:k//2]]=0
        swaps=np.random.randint(1,5)
        skew=np.random.randint(2)
        regime=n%3  # one edit, scattered edits, clustered edits
        within=(n//3)%2
        meta[n]=np.array([k,nc,swaps,regime,within])
        base=shuffle(k)
        independent=np.empty((nc,83),np.int64)
        similar=np.empty_like(independent)
        individual=np.empty((k,83),np.int64)
        for j in range(nc):
            independent[j]=shuffle(k)
            similar[j]=perturb(base,k,swaps)
        for j in range(k):individual[j]=perturb(base,k,swaps)
        for fork in range(2):
            prefix=24 if fork==0 else 20
            tail=24 if fork==0 else 21
            length=prefix+1+tail
            a=np.empty(length,np.int64)
            for i in range(length):a[i]=draw(k,skew)
            b=a.copy()
            edits=np.zeros(length,np.bool_)
            edits[prefix]=True
            if regime==1:
                for idx in np.random.permutation(tail)[:np.random.randint(1,5)]:
                    edits[prefix+1+idx]=True
            if regime==2:
                for z in range(np.random.randint(2,5)):
                    start=prefix if z==0 else np.random.randint(prefix+1,length)
                    edits[start:min(length,start+np.random.randint(1,5))]=True
            for i in range(length):
                if edits[i]:
                    options=np.where((np.arange(k)!=a[i]) & (cl==cl[a[i]]))[0]
                    if within and len(options)>0 and np.random.random()<0.9:
                        b[i]=options[np.random.randint(len(options))]
                    else:
                        while b[i]==a[i]:b[i]=draw(k,skew)
            for model in range(3):
                left=np.arange(83)
                right=left.copy()
                old_left=old_right=-1
                for i in range(length):
                    if i:
                        assert old_left!=left[a[i]] and old_right!=right[b[i]]
                    old_left=left[a[i]]
                    old_right=right[b[i]]
                    same=old_left==old_right
                    if i==prefix:assert not same
                    if i>prefix:masks[n,model,(0 if fork==0 else 24)+i-prefix-1]=same
                    if model==0:
                        left=left[independent[cl[a[i]]]]
                        right=right[independent[cl[b[i]]]]
                    elif model==1:
                        left=left[individual[a[i]]]
                        right=right[individual[b[i]]]
                    else:
                        left=left[similar[cl[a[i]]]]
                        right=right[similar[cl[b[i]]]]
    return masks,meta

def features(masks):
    out=[]
    for v in (masks[:,:24],masks[:,24:]):
        lengths=np.zeros(len(v),int)
        longest=lengths.copy()
        for col in v.T:
            lengths=(lengths+1)*col
            longest=np.maximum(longest,lengths)
        out.extend([v.sum(1),longest,np.sum(v[:,1:]!=v[:,:-1],axis=1),
                    v[:,:5].sum(1),v[:,-5:].sum(1)])
    return np.column_stack(out)

def paired_metrics(a,b):
    # a and b are paired probabilities for class-shuffle and per-letter trials.
    scores=((a>=.5).astype(float)+(b<.5))/2
    acc=scores.mean()
    se=scores.std(ddof=1)/np.sqrt(len(scores))
    return dict(balanced_accuracy=acc,ci95=[max(0.,acc-1.96*se),min(1.,acc+1.96*se)],
                class_recall=float((a>=.5).mean()),letter_recall=float((b<.5).mean()),
                auc=roc_auc_score(np.r_[np.ones(len(a)),np.zeros(len(b))],np.r_[a,b]),keys=len(a))

def matched_auc(a,b,fa,fb):
    # Compare only records having identical agreement counts in both forks.
    from collections import defaultdict
    bins=defaultdict(lambda:[[],[]])
    for side,(scores,mat) in enumerate(((a,fa),(b,fb))):
        for s,f in zip(scores,mat):bins[int(f[0]),int(f[5])][side].append(s)
    weight=0
    total=0.
    for left,right in bins.values():
        w=min(len(left),len(right))
        if not w:continue
        right=np.sort(right)
        ranks=(np.searchsorted(right,left,'left')+np.searchsorted(right,left,'right'))/2
        total+=w*np.mean(ranks)/len(right)
        weight+=w
    return dict(overlap_per_class=weight,weighted_auc=total/weight if weight else None)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    observed=[]
    for a,b,start,tail in WINDOWS:
        assert data[a][1:start]==data[b][1:start] and data[a][start]!=data[b][start]
        observed.extend(x==y for x,y in zip(data[a][start+1:start+1+tail],data[b][start+1:start+1+tail]))
    eyes=features(np.array([observed],dtype=np.int8))
    train,_=generate(20580000,6000)
    test,meta=generate(20590000,6000)
    tr=[features(train[:,j]) for j in range(3)]
    ev=[features(test[:,j]) for j in range(3)]
    results={}
    for task,c in [('independent_class_rows',0),('similar_class_rows',2)]:
        models={}
        for tag,cols in [('counts',[0,5]),('counts_and_timing',list(range(10)))]:
            # Identical feature set, estimator and budget in the difficult control.
            model=HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=9,min_samples_leaf=40,random_state=2058)
            model.fit(np.vstack([tr[c][:,cols],tr[1][:,cols]]),np.repeat([1,0],len(train)))
            s=[model.predict_proba(m[:,cols])[:,1] for m in ev]
            r=paired_metrics(s[c],s[1])
            r['timing_at_fixed_counts']=matched_auc(s[c],s[1],ev[c],ev[1])
            r['edit_strata']={}
            for regime in range(3):
                for within in range(2):
                    mask=(meta[:,3]==regime)&(meta[:,4]==within)
                    r['edit_strata'][str((regime,within))]=paired_metrics(s[c][mask],s[1][mask])
            # The real forks were chosen for visible reunions. Apply a common
            # three-cell return-run requirement to both simulated forks.
            sel=[(m[:,1]>=3)&(m[:,6]>=3) for m in ev]
            r['selected_reunions']=dict(class_n=int(sel[c].sum()),letter_n=int(sel[1].sum()),
                class_recall=float((s[c][sel[c]]>=.5).mean()),letter_recall=float((s[1][sel[1]]<.5).mean()))
            r['other_class_recall']=float((s[2 if c==0 else 0]>=.5).mean())
            r['eyes_model_score']=float(model.predict_proba(eyes[:,cols])[0,1])
            models[tag]=r
        results[task]=models
    # Report descriptive coverage of this small, previously seen target.
    support=[]
    for mat in ev:
        counts=mat[:,[0,5]]
        support.append(dict(exact_counts=int(np.all(counts==eyes[:,[0,5]],axis=1).sum()),
                            counts_within_two_each=int(np.all(np.abs(counts-eyes[:,[0,5]])<=2,axis=1).sum()),
                            exact_features=int(np.all(mat==eyes,axis=1).sum())))
    files=[CORPUS,Path(__file__)]
    out=dict(results=results,observed_support=support,eyes_features=eyes.tolist(),window_definitions=WINDOWS,train_seed_start=20580000,test_seed_start=20590000,
             feature_names_per_fork=['matches','longest match run','switches','first five matches','last five matches'],
             scope='6000 matched key/templates train and 6000 distinct test; balanced synthetic mechanisms only. Actual two exposed forks selected for reunions. Header excluded. No plaintext alignment on target established.',
             hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
    print('observed',eyes)
    for task,models in results.items():
        for tag,r in models.items():
            print(task,tag,r['balanced_accuracy'],r['class_recall'],r['letter_recall'],r['timing_at_fixed_counts'],r['other_class_recall'],r['eyes_model_score'])
if __name__=='__main__':main()


