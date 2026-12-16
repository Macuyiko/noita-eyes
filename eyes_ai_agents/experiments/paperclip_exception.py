"""Single exceptional input shift on the six already exposed N2066 circles."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from paperclip_alphabet_search import arrays, CORPUS, head, HERE
from paperclip_hidden_predecessor import ties

@njit
def decode(r,c,p,t,base,trigger,delta):
    hs=np.empty(len(c),np.int64)
    o=0
    for i in range(len(c)):
        if t[i]==0:o=0
        h=head(r,c[i],p[i],o)
        hs[i]=h
        o=(o+(delta if h==trigger else base))%83
    return hs

@njit
def scan(r,c,p,t,es,base,fit_mask):
    result=np.full((82,83,4),-1,np.int64)
    plain=decode(r,c,p,t,base,-1,0)
    for trigger in range(82):
        for delta in range(83):
            if delta==base:continue
            hs=decode(r,c,p,t,base,trigger,delta)
            matches=changed=0
            for i,j in es:
                if hs[i]==hs[j]:matches+=1
                if hs[i]!=plain[i] or hs[j]!=plain[j]:changed+=1
            if matches!=len(es):continue
            allowed=np.zeros(82,np.bool_)
            for i in range(len(c)):
                if fit_mask[i]:allowed[hs[i]]=True
            result[trigger,delta]=np.array([changed,np.sum(allowed),np.sum(hs[fit_mask]==trigger),np.sum(hs[fit_mask]!=plain[fit_mask])])
    return result

def audit(data,r,base,trig,alt,train):
    ring=sorted(range(83),key=r.__getitem__)
    seq={}
    for k,row in data.items():
        prev=row[0]
        origin=0
        seq[k]=[]
        for target in row[1:]:
            visible=ring[origin:]+ring[:origin]
            visible.remove(prev)
            h=visible.index(target)
            hidden=(r[prev]-origin)%83
            prev=ring[(origin+h+int(h>=hidden))%83]
            assert prev==target
            origin=(origin+(alt if h==trig else base))%83
            seq[k].append(h)
    assert all(seq[a][i-1]==seq[b][j-1] for es in ties(data).values() for (a,i),(b,j) in es)
    allowed=set(h for k in train for h in seq[k])
    other={k:[i+1 for i,h in enumerate(row) if h not in allowed] for k,row in seq.items() if k not in train}
    return dict(train_count=len(allowed),global_count=len(set.union(*(set(v) for v in seq.values()))),misses_by_panel=other,
                heldout_hits=sum(len(v) for k,v in seq.items() if k not in train)-sum(map(len,other.values())))

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    c,p,t,es=arrays(data)
    train=sorted({k for vv in ties(data).values() for edge in vv for k,i in edge})
    mask=np.array([k in train for k,row in data.items() for _ in row[1:]])
    key=HERE/'paperclip_alphabet_search.json'
    keys=json.loads(key.read_bytes())['results']
    # Positive recovery on a physical two-shift plant, using actual panel lengths
    # and tie coordinates. Generate heads jointly by union-find, then encrypt.
    rng=np.random.default_rng(2070)
    r=rng.permutation(83)
    parent=list(range(len(c)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for i,j in es:parent[root(i)]=root(j)
    symbols=rng.integers(0,37,len(c))
    hs=np.array([symbols[root(i)] for i in range(len(c))])
    ring=np.argsort(r)
    pc=c.copy()
    pp=p.copy()
    for i,h in enumerate(hs):
        if t[i]==0:o=0;prev=p[i]
        pp[i]=prev
        prev=ring[(o+h+int(h>=(r[prev]-o)%83))%83]
        pc[i]=prev
        o=(o+(19 if h==7 else 22))%83
    assert np.array_equal(decode(r,pc,pp,t,22,7,19),hs)
    plant=scan(r,pc,pp,t,es,22,mask)
    assert plant[7,19,0]>0 and plant[7,19,1]==37
    results={}
    for source,w in keys.items():
        s=int(source)
        r=np.array(w['ranks'])
        obs=scan(r,c,p,t,es,s,mask)
        valid=obs[:,:,0]>=0
        useful=obs[:,:,0]>0
        candidates=[(int(obs[h,d,1]),-int(obs[h,d,0]),h,d) for h,d in zip(*np.where(useful))]
        summary=dict(all_ties=int(valid.sum()),changed_ties=int(useful.sum()),baseline=audit(data,list(r),s,-1,0,train))
        # A common phase jump can rename all tied inputs without changing
        # the relative origins at the two ends of even one tied observation.
        meaningful=[]
        for h,d in zip(*np.where(valid)):
            k=int(obs[h,d,1])
            trial=decode(r,c,p,t,s,h,d)
            phase=0
            origins=[]
            for i,letter in enumerate(trial):
                if t[i]==0:phase=0
                origins.append(phase)
                phase=(phase+((d-s) if letter==h else 0))%83
            changed=sum(origins[i]!=origins[j] for i,j in es)
            if changed:meaningful.append((k,-changed,h,d))
        summary['relative_phase_changes']=len(meaningful)
        if meaningful:
            k,n,h,d=min(meaningful)
            summary['relative_choice']=dict(trigger=int(h),alternate=int(d),changed_relative_origins=int(-n),**audit(data,list(r),s,h,d,train))
        if candidates:
            k,n,h,d=min(candidates)
            summary['chosen']=dict(trigger=int(h),alternate=int(d),changed_equalities=-n,**audit(data,list(r),s,h,d,train))
        results[s]=summary
        print(s,summary['all_ties'],summary['changed_ties'],summary.get('chosen',{}).get('train_count'),flush=True)
    file=Path(__file__)
    files=[file,key,CORPUS,HERE/'paperclip_alphabet_search.py',HERE/'paperclip_hidden_predecessor.py']
    file.with_suffix('.json').write_text(json.dumps(dict(results=results,train=train,heldout_cells=int(sum(~mask)),coordinates='raw zero-based header-inclusive',plant=dict(seed=2070,passing_active=int((plant[:,:,0]>0).sum())),hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

if __name__=='__main__':main()



