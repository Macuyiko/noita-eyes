"""Full-corpus support minimum with a direction-ordered initial deck."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from run import HERE, ROOT, P, make, plant, PLANT_INDEPENDENT


@njit
def minima(rows,lengths):
    best_support=P+1
    best_width=P+1
    keys=np.zeros((2,4),np.int64)
    complete=0
    seen=np.empty(P,np.bool_)
    for c in range(6):
        for p in range(24):
            for q in range(120):
                for r in range(120):
                    key=make(c,p,q,r,False)
                    origin=np.argsort(key)
                    seen[:]=False
                    size=0
                    cutoff=max(best_support,best_width)
                    for n in range(len(rows)):
                        a=key.copy()
                        pos=origin.copy()
                        for t in range(lengths[n]):
                            x=rows[n,t]
                            i=pos[x]
                            h=(i+t*8)%P
                            if not seen[h]:
                                seen[h]=True
                                size+=1
                                if size>=cutoff:
                                    break
                            j=(i+33)%P
                            y=a[j]
                            a[i],a[j]=y,x
                            pos[x],pos[y]=j,i
                        if size>=cutoff:
                            break
                    if size>=cutoff:
                        continue
                    complete+=1
                    if size<best_support:
                        best_support=size
                        keys[0,:]=np.array([c,p,q,r])
                    gap=longest=0
                    for i in range(2*P):
                        if seen[i%P]:
                            longest=max(longest,gap)
                            gap=0
                        else:
                            gap+=1
                    width=P-longest
                    if width<best_width:
                        best_width=width
                        keys[1,:]=np.array([c,p,q,r])
    return best_support,best_width,keys,complete


def literal(rows,params):
    deck=make(*params,False).tolist()
    read=set()
    for seq in rows.values():
        a=deck.copy()
        for x in seq:
            h=a.index(x)
            read.add(h)
            j=(h+33)%83
            a[h],a[j]=a[j],a[h]
            a=a[-8:]+a[:-8]
    width,phase=min((1+max((h+b)%83 for h in read),b) for b in range(83))
    return dict(support=sorted(read),width=width,phase=phase)


def main():
    src=ROOT/"data/corpus.json"
    corpus=json.loads(src.read_bytes())["full"]
    assert sum(map(len,corpus.values()))==1036
    results={}
    for start in (0,1):
        actual={n:r[start:] for n,r in corpus.items()}
        synthetic=plant(actual,PLANT_INDEPENDENT,False,50683+start)
        for name,rows in (("actual",actual),("plant",synthetic)):
            lengths=np.array(list(map(len,rows.values())),np.int64)
            data=np.full((len(rows),max(lengths)),-1,np.int64)
            for i,r in enumerate(rows.values()):
                data[i,:len(r)]=r
            count,width,key,complete=minima(data,lengths)
            a,b=[literal(rows,k) for k in key.tolist()]
            assert len(a["support"])==count and b["width"]==width
            if name=="plant":
                assert width<=41
            results[f"raw{start}_{name}"]=dict(count=count,width=width,
                    order_keys=key.tolist(),witnesses=[a,b],completed_without_cutoff=complete)
            print(start,name,count,width,key.tolist(),flush=True)
    paths=(src,HERE/"SUPPORT_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"support_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
