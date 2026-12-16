"""Three-copy read constraint with frozen class tapes and every seven-bit W1 gap."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for
from binary_cross_passage_audit import read

HERE=Path(__file__).resolve().parent


@njit
def possible(rows,cls,e1,w,e,wt,et):
    dom=np.ones((83,83),np.bool_)
    frames=np.empty((2,88,83),np.int64)
    for p in range(2):
        pos=np.arange(83)
        end=len(wt) if p==0 else len(et)
        for t in range(end):
            frames[p,t]=pos
            b=wt[t] if p==0 else et[t]
            c=w[t] if p==0 else e[t]
            for z in range(83):
                ok=cls[pos[z]]==b
                dom[c,z]&=ok
                if p==0 and t<50:dom[e1[t],z]&=ok
                pos[z]=rows[b,pos[z]]
    edges=np.empty((100,2),np.int64)
    moves=np.empty((100,83),np.int64)
    m=0
    for p,t0,t1,length in ((1,30,35,27),(0,34,64,23)):
        f=frames[0,t0];g=frames[p,t1]
        perm=np.argsort(g)[f]
        inv=np.argsort(perm)
        for t in range(length):
            a=w[t0+t];b=e[t1+t] if p else w[t1+t]
            edges[m,0]=a;edges[m,1]=b;moves[m]=perm;m+=1
            edges[m,0]=b;edges[m,1]=a;moves[m]=inv;m+=1
    visited=np.zeros(83,np.bool_)
    for anchor in range(83):
        if visited[anchor]:continue
        found=False
        for z in range(83):
            if not dom[anchor,z]:continue
            val=np.full(83,-1);used=np.zeros(83,np.bool_)
            val[anchor]=z;used[z]=True
            changed=True;ok=True
            while changed and ok:
                changed=False
                for j in range(m):
                    a,b=edges[j]
                    if val[a]<0:continue
                    y=moves[j,val[a]]
                    if val[b]==y:continue
                    if val[b]>=0 or used[y] or not dom[b,y]:
                        ok=False
                        break
                    val[b]=y;used[y]=True;changed=True
            if ok:
                visited|=val>=0;found=True
                break
        if not found:return False
    return True


def scan(rows,cls,e1,w,e,word,gap):
    eword=word[:25]+gap+word[30:57]
    return [k for k in range(128) if possible(rows,cls,np.array(e1),np.array(w),np.array(e),
            np.array(word+[(k>>j)&1 for j in range(7)]+word[34:57]),np.array(eword))]


def main():
    source=HERE.parent/'data/corpus.json'
    receipts=[HERE/v for v in ('binary_cross_extension_sat.json','binary_cross_passage.json','binary_stutter_capacity.json')]
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    rs=json.loads(receipts[0].read_bytes())['results']
    tapes,layouts=[{r['seed']:r for r in json.loads(p.read_bytes())['records']} for p in receipts[1:]]
    out=[]
    for r in rs:
        key=r['fits'].get('7')
        if not key:continue
        seed=r['seed'];rng=random.Random(seed+1620)
        ts=tapes[seed]['tapes']
        for t in ts[1:]:assert t==[rng.randrange(2) for _ in range(50)]
        free=sorted(set(range(83))-set(full['E2'][:25]));rn=dict(zip(free,rng.sample(free,len(free))))
        e=full['E2'] if r['mode']=='target' else [rn.get(c,c) for c in full['E2']]
        rows=np.array(rows_for(seed));cls=np.array(layouts[seed]['classes'])
        w=full['W1'];e1=full['E1']
        word=ts[r['index']]+key['bits'];gap=[(key['code']>>j)&1 for j in range(10)]
        passed=scan(rows,cls,e1,w,e,word,gap)
        hw,deck=read(w[:57],key['root'],rows,cls)
        hs=rng.choices(np.flatnonzero(cls>=0).tolist(),k=7)
        pw=w[:57].copy()
        deck=np.array(deck)
        for h in hs+hw[34:57]:
            pw.append(int(deck[h]));deck=deck[np.argsort(rows[cls[h]])]
        pword=word+[int(cls[h]) for h in hs]+word[34:57]
        assert possible(rows,cls,np.array(e1),np.array(pw),np.array(e),np.array(pword),np.array(word[:25]+gap+word[30:57]))
        out.append(dict(seed=seed,index=r['index'],mode=r['mode'],passed=passed,plant_hash=hashlib.sha256(json.dumps([key['root'],hs]).encode()).hexdigest()))
    print([(m,sum(r['mode']==m for r in out),sum(len(r['passed']) for r in out if r['mode']==m)) for m in ('target','control')])
    files=[source,*receipts,Path(__file__),HERE/'binary_cross_passage_audit.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
