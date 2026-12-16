"""Constructive all-panel phase schedule and integer lower bound from overlapping groups."""
import ast
import hashlib
import json
from pathlib import Path
import random
from phase_meet_cost import HERE,replay


def bound(records):
    cons=[(tuple(ast.literal_eval(k)),r['Lower']) for k,r in records.items()]
    def find(total,counts):
        # Residual requirements on unassigned panels, with a disjoint-set lower bound.
        needed={}
        for ids,limit in cons:
            free=tuple(i for i in ids if i>=len(counts))
            gap=limit-sum(counts[i] for i in ids if i<len(counts))
            if gap>0:
                if not free or gap>total:return
                needed[free]=max(needed.get(free,0),gap)
        used=set()
        floor=0
        for ids,v in sorted(needed.items(),key=lambda pair:-pair[1]):
            if not used.intersection(ids):
                floor+=v
                used.update(ids)
        if floor>total:return
        if len(counts)==9:return counts if total==0 else None
        for v in range(needed.get((len(counts),),0),total+1):
            ans=find(total-v,counts+[v])
            if ans is not None:return ans
    for total in range(100):
        found=find(total,[])
        if found is not None:return total,found


def beam(rows,width,gap):
    n=len(rows)
    # A parent link records only marked reads; replay validates the final schedule.
    layer={(tuple([0]*n),0,tuple([-1]*n)):(0,None)}
    rng=random.Random(1857)
    for clock in range(2*max(map(len,rows))+1):
        next_layer={}
        for (ix,wait,last),(cost,link) in layer.items():
            active=[p for p in range(n) if ix[p]<len(rows[p]) and not wait>>p&1]
            if not active and all(i==len(row) for i,row in zip(ix,rows)):
                marks=[[] for row in rows]
                while link:
                    event,link=link
                    for p,i in event:marks[p].append(i)
                for events in marks:events.reverse()
                assert replay(rows,marks) and sum(map(len,marks))==cost
                if gap:
                    for m,row in zip(marks,rows):
                        assert all(b-a<=gap for a,b in zip([-1,*m],[*m,len(row)]))
                        assert all(b-a>=2 for a,b in zip(m,m[1:]))
                return dict(cost=cost,marks=marks)
            labels={rows[p][ix[p]] for p in active}
            if any(ix[p] and rows[p][ix[p]-1] in labels for p in active):continue
            due={rows[p][ix[p]] for p in active if gap and ix[p]-last[p]>=gap}
            if len(due)>1:continue
            nxt=tuple(i+(p in active) for p,i in enumerate(ix))
            for label in sorted(due or (labels|{-1})):
                marked=[p for p in active if rows[p][ix[p]]==label]
                if gap and any(last[p]>=0 and ix[p]-last[p]<2 for p in marked):continue
                last2=list(last)
                if gap:
                    for p in marked:last2[p]=ix[p]
                mask=sum(1<<p for p in marked if nxt[p]<len(rows[p]))
                key=(nxt,mask,tuple(last2))
                proposed=cost+len(marked)
                if key not in next_layer or next_layer[key][0]>proposed:
                    newlink=(tuple((p,ix[p]) for p in marked),link) if marked else link
                    next_layer[key]=proposed,newlink
        if not next_layer:break
        if len(next_layer)>width:
            def priority(k):
                ix,_,last=k
                pressure=sum(max(0,(i-m)-gap//2) for i,m,row in zip(ix,last,rows) if i<len(row)) if gap else 0
                return next_layer[k][0]+pressure*.35+rng.random()*3
            best=sorted(next_layer,key=priority)[:width]
            layer={k:next_layer[k] for k in best}
        else:layer=next_layer
    return None


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'phase_meet_cost.json'
    obj=json.loads(source.read_bytes())
    original=[p[1:] for p in obj['full'].values()]
    rng=random.Random(1857)
    deck=rng.sample(range(83),83)
    plant=[]
    for row in original:
        phase=0;ct=[]
        for i in range(len(row)):
            rare=rng.random()<.14
            head=0 if rare else rng.choice([82,*range(3,80,3)])
            ct.append(deck[(head+phase)%83]);phase+=1+rare
        plant.append(ct)
    control=[]
    for row in original:
        order=rng.sample(range(83),83)
        control.append([order[c] for c in row])
    reference=json.loads(prev.read_bytes())
    assert hashlib.sha256(bytes(x for row in control for x in row)).hexdigest()==reference['control_sha256']
    out=[]
    for rows,r in zip((original,plant,control),reference['results']):
        out.append(dict(lower=bound(r['local']),free=beam(rows,256,None),bounded=beam(rows,256,12)))
    return dict(results=out,seed=1857,width=256,coords='raw[1:end); saved trigger indices zero-based within bodies',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prev,Path(__file__),HERE/'phase_meet_cost.py')})


if __name__=='__main__':print(json.dumps(main(),separators=(',',':')))
