"""Same-key, cross-feature prediction for two guarded shuffle mechanisms."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from scipy.special import expit,logit,logsumexp

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neighbors import NearestNeighbors

import blind_stutter_discrimination as prior

NAMES=['E1','W1','E4','E5','E2','W2','E3','W3','W4']
@njit
def table(base,k,guarded,swaps):
    row=base.copy()
    for _ in range(swaps):
        while True:
            i,j=np.random.randint(83),np.random.randint(83)
            if i==j:continue
            if (i<k and guarded[row[j]]) or (j<k and guarded[row[i]]):continue
            row[i],row[j]=row[j],row[i]
            break
    return row

@njit
def sim(n,seed,strong,lengths,prefix):
    masks=np.zeros((n,2,45),np.int8)
    counts=np.zeros((n,2,3),np.int16)
    meta=np.zeros((n,3),np.int8)
    for it in range(n):
        np.random.seed(seed+it)
        k=(26,37,41)[np.random.randint(3)]
        nc=np.random.randint(2,5)
        cl=np.random.permutation(k)%nc
        if it%2==0:cl[np.random.permutation(k)[:k//2]]=0
        swaps=np.random.randint(1,5)
        skew=np.random.randint(2)
        regime=it%3
        within=(it//3)%2
        meta[it]=np.array([skew,regime,within])
        # Copy the observed opening tree only. Beyond the forks use generated inputs.
        pts=np.zeros((9,max(lengths)),np.int64)
        for g in range(9):
            l=lengths[g]
            for t in range(l):pts[g,t]=prior.draw(k,skew)
            if g:
                donor=np.argmax(prefix[g,:g])
                s=prefix[g,donor]
                pts[g,:s]=pts[donor,:s]
                if g==1 or g==3:
                    pts[g,s:l]=pts[donor,s:l]
                    edits=np.zeros(l,np.bool_)
                    edits[s]=True
                    tail=l-s-1
                    if regime==1:
                        for idx in np.random.permutation(tail)[:np.random.randint(1,5)]:edits[s+1+idx]=True
                    if regime==2:
                        for z in range(np.random.randint(2,5)):
                            st=s if z==0 else np.random.randint(s+1,l)
                            edits[st:min(l,st+np.random.randint(1,5))]=True
                    for t in range(s,l):
                        if not edits[t]:continue
                        h=pts[donor,t]
                        opts=np.where((cl==cl[h])&(np.arange(k)!=h))[0]
                        if within and len(opts)>0 and np.random.random()<.9:
                            pts[g,t]=opts[np.random.randint(len(opts))]
                        else:
                            while pts[g,t]==h:pts[g,t]=prior.draw(k,skew)
                while any_match(pts,g,s,prefix):pts[g,s]=prior.draw(k,skew)
        base=prior.shuffle(k)
        np.random.seed(seed+it+8000000+1000000*int(strong))
        rows=np.empty((2,k,83),np.int64)
        for j in range(nc):
            guard=np.zeros(83,np.bool_)
            for h in range(k):guard[h]=strong or cl[h]==j
            row=table(base,k,guard,swaps)
            for h in range(k):
                if cl[h]==j:rows[0,h]=row
        for h in range(k):
            guard=np.zeros(83,np.bool_)
            if strong:guard[:k]=True
            else:guard[h]=True
            rows[1,h]=table(base,k,guard,swaps)
        for m in range(2):
            cts=np.zeros_like(pts)
            for g in range(9):
                deck=np.arange(83)
                for t in range(lengths[g]):
                    h=pts[g,t]
                    c=deck[h]
                    cts[g,t]=c
                    if t:assert c!=cts[g,t-1]
                    if g>=4:
                        for lag in (2,3,4):
                            if t>=lag and c==cts[g,t-lag]:counts[it,m,lag-2]+=1
                    deck=deck[rows[m,h]]
            for g,s,offset in ((1,24,0),(3,20,24)):
                assert cts[g,s]!=cts[g-1,s]
                for t in range(s+1,lengths[g]):masks[it,m,offset+t-s-1]=cts[g,t]==cts[g-1,t]
    return masks,counts,meta

@njit
def any_match(pt,g,t,prefix):
    for j in range(g):
        if prefix[g,j]==t and pt[g,t]==pt[j,t]:return True
    return False

def summarize(scores,meta):
    base,joint=scores
    def classify(s):return np.stack([s[0]>=.5,s[1]<.5]).astype(float)
    a,b=classify(base),classify(joint)
    diff=(b-a).mean(axis=0)
    se=diff.std(ddof=1)/np.sqrt(len(diff))
    return dict(reunion_accuracy=a.mean(),joint_accuracy=b.mean(),gain=diff.mean(),gain_ci95=[diff.mean()-1.96*se,diff.mean()+1.96*se],
                gains_by_edits=[diff[meta[:,1]==i].mean() for i in range(3)],
                gains_by_skew=[diff[meta[:,0]==i].mean() for i in range(2)],
                joint_recall=b.mean(axis=1).tolist())

def run(strong,lengths,prefix,eye_f,eye_r):
    a,ar,_=sim(6000,205900000,strong,lengths,prefix)
    b,br,meta=sim(3000,206000000,strong,lengths,prefix)
    train=[prior.features(a[:,k]) for k in range(2)]
    test=[prior.features(b[:,k]) for k in range(2)]
    clf=HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=9,min_samples_leaf=40,random_state=2059)
    clf.fit(np.vstack(train),np.repeat([1,0],len(a)))
    f=np.vstack(test+[eye_f])
    r=np.vstack([br[:,0],br[:,1],eye_r])
    p=clf.predict_proba(f)[:,1]
    scale=np.maximum(1,np.vstack(train).std(axis=0))
    logpdf=[]
    coverage=[]
    for k in range(2):
        nn=NearestNeighbors(n_neighbors=100).fit(train[k]/scale)
        # Candidates are selected solely by reunion measurements.
        idx=nn.kneighbors(f/scale,return_distance=False)
        pred=ar[:,k][idx]
        z=2*np.sqrt(pred+.375)
        obs=2*np.sqrt(r+.375)
        logpdf.append(logsumexp(-.5*((z-obs[:,None])**2).sum(axis=2),axis=1)-np.log(100))
        # Calibrate multivariate forecast error against same-model blind puzzles.
        d=np.linalg.norm(z-obs[:,None],axis=2).mean(axis=1)
        own=d[k*len(b):(k+1)*len(b)]
        coverage.append(dict(median=np.median(pred[-1],axis=0).tolist(),q05_q95=np.quantile(pred[-1],[.05,.95],axis=0).tolist(),
            keys=idx[-1].tolist(),eye_error_percentile=float((own<=d[-1]).mean())))
    joint=expit(logit(p)+logpdf[0]-logpdf[1])
    summary=summarize([x[:-1].reshape(2,len(b)) for x in (p,joint)],meta)
    # Secondary estimator check after the predeclared forecast gate.
    joint_clf=HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=9,min_samples_leaf=40,random_state=2059)
    joint_clf.fit(np.vstack([np.column_stack((train[k],ar[:,k])) for k in range(2)]),np.repeat([1,0],len(a)))
    direct=joint_clf.predict_proba(np.column_stack((f,r)))[:,1]
    diagnostic=summarize([x[:-1].reshape(2,len(b)) for x in (p,direct)],meta)
    return dict(summary=summary,secondary_direct_classifier=diagnostic,eye_reunion_class_score=p[-1],eye_joint_class_score=joint[-1],
                eye_conditional_log_ratio=logpdf[0][-1]-logpdf[1][-1],conditional_forecasts=coverage)

def main():
    data=json.loads(prior.CORPUS.read_bytes())['full']
    body=[data[k][1:] for k in NAMES]
    lengths=np.array([49,49,42,42]+[len(x) for x in body[4:]])
    prefix=np.zeros((9,9),int)
    for i,x in enumerate(body):
        for j,y in enumerate(body[:i]):prefix[i,j]=next(t for t,(a,b) in enumerate(zip(x,y)) if a!=b)
    eye_f=prior.features(np.array([[int(body[g][t]==body[g-1][t]) for g,s in ((1,24),(3,20)) for t in range(s+1,lengths[g])]]))
    eye_r=np.array([[sum(sum(u==v for u,v in zip(x,x[l:])) for x in body[4:]) for l in (2,3,4)]])
    assert eye_r.tolist()==[[5,5,13]]
    out={}
    for name,strong in [('whole_window',True),('emitted_card',False)]:
        out[name]=run(strong,lengths,prefix,eye_f,eye_r)
        print(name,out[name]['summary'],flush=True)
    files=[Path(__file__),Path(prior.__file__),prior.CORPUS]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,observed=eye_r.tolist(),
        scope='Previously exposed corpus. Bodies start raw1. Match observed raw prefix tree; synthetic edits and marginal plaintext frequencies, independent tail draws. One common key on all panels. 100 reunion-nearest candidates/model; unit Gaussian smoothing in sqrt-count coordinates. Paired blind conditional forecast.',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

