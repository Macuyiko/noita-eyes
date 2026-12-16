"""Lower bounds from all wholly ordinary reference panels at period 83."""
from pathlib import Path
import hashlib,json,random
import numpy as np
from clock_disjoint_palettes import differences

HERE=Path(__file__).resolve().parent
def placements(rows,n):
    diff=differences(rows)
    masks=[[{a for a in range(n)}-{d%n for d in e} for e in line] for line in diff]
    def visit(rest,offsets):
        yield offsets
        for j in rest:
            if 0 not in masks[j][j]:continue
            opts=set(range(n)) if offsets else {0}
            for i,s in offsets:opts &= {(s+d)%n for d in masks[i][j]}
            for s in sorted(opts):yield from visit([k for k in rest if k>j],offsets+[(j,s)])
    return visit(list(range(len(rows))),[])

def costs(row,here,n):
    pos=np.arange(n)
    # prev, next and skip refer to ordinary reference emissions.
    # An ordinary output cannot match a reference output one tick away.
    # A +2 trigger cannot match an ordinary predecessor or its +2 successor.
    ordinary=np.zeros(n,dtype=int);jump=ordinary.copy()
    for c in row:
        v=here[c]
        ok=~v[(pos-1)%n] & ~v[(pos+1)%n]
        # Distinct fixed trigger input is never an ordinary input at this phase.
        trigger=~v[(pos-1)%n] & ~v[(pos+2)%n] & ~v
        ordinary=np.minimum(np.roll(np.where(ok,ordinary,100000),1),1+np.roll(np.where(trigger,ordinary,100000),2))
        # Arbitrary jump relaxation: exempt the exceptional read entirely.
        jump=np.minimum(np.roll(np.where(ok,jump,100000),1),jump.min()+1)
    return int(jump.min()),int(ordinary.min())

def single_self(row,n):
    valid=[]
    for t,mark in enumerate(row):
        ordinary=[set() for _ in range(n)]
        for i,c in enumerate(row):
            if i!=t:ordinary[(i+(i>t))%n].add(c)
        q=t%n
        if any(ordinary[i]&ordinary[(i+1)%n] for i in range(n)):continue
        if any(mark in ordinary[i%n] for i in (q-1,q,q+2)):continue
        valid.append(t)
    return valid

def single_against(row,here,n,times):
    # For each cut, allow every start simultaneously. Prefix reads start at
    # phase s; suffix reads start at phase s+1 due to the extra tick.
    pos=np.arange(n)
    pre=np.ones((len(row)+1,n),bool)
    post=pre.copy()
    for i,c in enumerate(row):
        q=(pos+i)%n
        pre[i+1]=pre[i]&~here[c,(q-1)%n]&~here[c,(q+1)%n]
    for i in reversed(range(len(row))):
        q=(pos+i+1)%n;c=row[i]
        post[i]=post[i+1]&~here[c,(q-1)%n]&~here[c,(q+1)%n]
    for t in times:
        c=row[t];q=(pos+t)%n
        if (pre[t]&post[t+1]&~here[c,q]&~here[c,(q-1)%n]&~here[c,(q+2)%n]).any():return True
    return False

def analyze(rows,n,alphabet):
    best=[len(rows),len(rows)] # zero wholly ordinary panels already implies >= one per panel
    singles=[single_self(row,n) for row in rows]
    witness=[[],[]];maxclean=0;maxgroups=[];total=0
    for ref in placements(rows,n):
        if not ref:continue
        total+=1
        if len(ref)>maxclean:maxclean=len(ref);maxgroups=[]
        if len(ref)==maxclean:maxgroups.append(ref)
        here=np.zeros((alphabet,n),dtype=bool)
        for i,s in ref:
            for t,c in enumerate(rows[i]):here[c,(s+t)%n]=True
        used={i for i,_ in ref}
        count=[0,0]
        for j,row in enumerate(rows):
            if j in used:continue
            vals=costs(row,here,n)
            one=vals[1]<=1 and single_against(row,here,n,singles[j])
            count[0]+=max(1,vals[0])
            count[1]+=max(1 if one else 2,vals[1])
        for k in range(2):
            if count[k]<best[k]:best[k]=count[k];witness[k]=ref
    return dict(maxclean=maxclean,maxgroups=maxgroups,placements=total,lower=best,optimistic_refs=witness)

def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes());rows=[data['full'][s][1:] for s in data['names']]
    # Disjoint output identities per phase ensure valid one-skip plants.
    rng=random.Random(1884);gates=[]
    for rep in range(6):
        plant=[];events=[]
        for i in range(4):
            start=rng.randrange(7);phase=start;out=[];times=[]
            for t in range(30):
                special=i>0 and rng.random()<0.08
                out.append(phase*3+(2 if special else rng.randrange(2)))
                if special:times.append(t)
                phase=(phase+1+int(special))%7
            plant.append(out);events.append([start,times])
        test=analyze(plant,7,21)
        assert max(test['lower'])<=sum(len(t) for _,t in events)
        gates.append(dict(events=events,lower=test['lower'],plantHash=hashlib.sha256(json.dumps(plant).encode()).hexdigest()))
    controls=[]
    for seed in range(18840,18848):
        shuffle=random.Random(seed)
        maps=[shuffle.sample(range(83),83) for _ in rows]
        renamed=[[m[c] for c in row] for row,m in zip(rows,maps)]
        stats=analyze(renamed,83,83)
        controls.append(dict(seed=seed,lower=stats['lower'],maxclean=stats['maxclean']))
    return dict(target=analyze(rows,83,83),control=controls,plant=gates,frame='raw [1,end) nine private starting phases; always same ordinary +1, structural no doubles, structural fixed per-phase availability',names=data['names'],hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'clock_disjoint_palettes.py')})

if __name__=='__main__':print(json.dumps(main()))
