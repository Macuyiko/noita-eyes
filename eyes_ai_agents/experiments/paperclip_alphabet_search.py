"""Paperclip alphabet upper bound, verified on every body and sparse tie."""
import hashlib,json
from pathlib import Path
import numpy as np
from numba import njit
from paperclip_hidden_predecessor import CORPUS,ties,replay
HERE=Path(__file__).parent
KEY=HERE/'paperclip_hidden_predecessor.json'
def arrays(data):
    c=[];p=[];ts=[];idx={}
    for k,row in data.items():
        for t in range(1,len(row)):
            idx[k,t]=len(c);c.append(row[t]);p.append(row[t-1]);ts.append(t-1)
    pairs=[(idx[a],idx[b]) for es in ties(data).values() for a,b in es]
    return np.array(c),np.array(p),np.array(ts),np.array(pairs)

@njit
def head(r,c,p,o):
    h=(r[c]-o)%83
    return h-int((r[p]-o)%83<h)

@njit
def search(r,c,p,time,edges,rate,seed,steps):
    np.random.seed(seed)
    o=(time*rate)%83
    incident=np.full((83,120),-1)
    lengths=np.zeros(83,np.int64)
    for i in range(len(c)):
        for x in (c[i],p[i]):
            incident[x,lengths[x]]=i;lengths[x]+=1
    heads=np.array([head(r,c[i],p[i],o[i]) for i in range(len(c))])
    hist=np.bincount(heads,minlength=82)
    best=int(sum(hist>0));winner=r.copy()
    stamp=np.full(len(c),-1)
    touched=np.zeros(len(c),np.int64)
    saved=np.zeros(len(c),np.int64)
    for step in range(steps):
        if step and step%40000==0:
            r=winner.copy()
            for i in range(len(c)):heads[i]=head(r,c[i],p[i],o[i])
            hist=np.bincount(heads,minlength=82)
        a,b=np.random.randint(83),np.random.randint(83)
        if a==b:continue
        r[a],r[b]=r[b],r[a]
        valid=True
        for i,j in edges:
            if head(r,c[i],p[i],o[i])!=head(r,c[j],p[j],o[j]):
                valid=False;break
        if not valid:
            r[a],r[b]=r[b],r[a];continue
        loss=0.
        count=0
        for x in (a,b):
            for ix in range(lengths[x]):
                i=incident[x,ix]
                if stamp[i]==step:continue
                stamp[i]=step
                old=heads[i];new=head(r,c[i],p[i],o[i])
                if old==new:continue
                touched[count]=i;saved[count]=old;count+=1
                loss-=0.52**(hist[old]-1)
                hist[old]-=1
                loss+=0.52**hist[new]
                hist[new]+=1
                heads[i]=new
        temp=.18*(1-(step%40000)/40000)**2+.002
        if loss<=0 or np.random.random()<np.exp(-loss/temp):
            used=sum(hist>0)
            if used<best:best=used;winner=r.copy()
        else:
            r[a],r[b]=r[b],r[a]
            for j in range(count):
                i=touched[j];hist[heads[i]]-=1;heads[i]=saved[j];hist[heads[i]]+=1
    return winner

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    c,p,t,e=arrays(data)
    assert max(np.bincount(c,minlength=83)+np.bincount(p,minlength=83))<=120
    result={}
    for s,k in json.loads(KEY.read_bytes())['results']['clock'].items():
        if 'ranks' not in k:continue
        rate=int(s)
        r=search(np.array(k['ranks']),c,p,t,e,rate,2066+rate,500000)
        w=dict(rate=rate,ranks=r.tolist())
        hs=replay(data,w)
        w['heads']=sorted(set(h for v in hs.values() for h in v))
        result[s]=w
        print(rate,len(w['heads']),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (CORPUS,KEY,Path(__file__),HERE/'paperclip_hidden_predecessor.py')}),indent=1))
if __name__=='__main__':main()
