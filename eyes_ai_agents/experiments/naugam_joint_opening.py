"""Jointly replay the opening tree, testing frozen keys on the unused suffixes."""
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,random
from pathlib import Path
import numpy as np
from numba import njit
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'; rows=json.loads(src.read_bytes())['full']
prev=here/'naugam_stutter_narrow.json';headers=here/'naugam_header_fork_deck.json'
names=list(rows); lens=[50,50,25,7,11,7,22,22,22]
def decode(root,d,s,row):
    deck=root.copy();w=[]
    for c in row:
        i=deck.index(c);w.append(i)
        j=(i+d)%83;deck[i],deck[j]=deck[j],deck[i]
        deck=deck[-s:]+deck[:-s]
    return w
def encode(root,d,s,w):
    deck=root.copy();out=[]
    for i in w:
        out.append(deck[i]);j=(i+d)%83
        deck[i],deck[j]=deck[j],deck[i]
        deck=deck[-s:]+deck[:-s]
    return out
def ties():
    equality=set()
    def add(grp,lo,hi):
        for n in grp[1:]:
            for t in range(lo,hi):equality.add((grp[0],n,t))
    add(list(range(9)),1,3);add([0,1,2],3,25)
    add([3,4,5,6,7,8],3,6);add([4,6,7,8],6,10)
    add([6,7,8],10,21);add([6,8],21,22)
    return sorted(equality)
eq=np.array(ties())
def audit(root,d,s,streams):
    words=[decode(root,d,s,row) for row in streams]
    assert all(encode(root,d,s,w)==row for w,row in zip(words,streams))
    depths=[next((j for j,x in enumerate(w) if x>=37),len(w)) for w in words]
    return dict(depths=depths,out=sum(sum(x>=37 for x in w[:l]) for w,l in zip(words,lens)),
                broken=sum(int(words[a][t]!=words[b][t]) for a,b,t in eq),
                stutter=[t for t in range(25,50) if words[0][t]!=words[1][t]])
@njit(nogil=True)
def evaluate(order,ct,eq,d,s):
    heads=np.zeros((9,50),np.int64)
    out=0
    for n,row in enumerate(ct):
        deck=order.copy();pos=np.empty(83,np.int64)
        for i,c in enumerate(deck):pos[c]=i
        for t,c in enumerate(row):
            if c<0:break
            i=pos[c];k=(i+d)%83
            h=(i+s*t)%83;heads[n,t]=h;out+=int(h>=37)
            v=deck[k];pos[c]=k;pos[v]=i;deck[k]=c;deck[i]=v
    broken=0
    for a,b,t in eq:broken+=int(heads[a,t]!=heads[b,t])
    return out+3*broken+3*max(0,np.sum(heads[0,25:50]!=heads[1,25:50])-6)
@njit(nogil=True)
def walk(order,ct,eq,d,s,seed,budget):
    np.random.seed(seed)
    # Keep the exceptional header pair exactly D apart in the read window.
    z=ct[8,0];v=ct[7,0]
    q=np.random.randint(37-d)
    for c,i in [(z,q),(v,q+d)]:
        j=np.where(order==c)[0][0]
        order[i],order[j]=order[j],order[i]
    best=score=evaluate(order,ct,eq,d,s);record=order.copy()
    for step in range(budget):
        if step and step%30000==0:order=record.copy();score=best;q=np.where(order==z)[0][0]
        trial=order.copy();newq=q
        if np.random.randint(20)==0:
            newq=np.random.randint(37-d)
            for off in (0,d):
                trial[q+off],trial[newq+off]=trial[newq+off],trial[q+off]
        else:
            i=np.random.randint(83);j=np.random.randint(83)
            if i==q or j==q or i==q+d or j==q+d:continue
            trial[i],trial[j]=trial[j],trial[i]
        val=evaluate(trial,ct,eq,d,s)
        if val<best:
            best=val;record=trial.copy()
            if not val:break
        temp=.12+.78*(1-(step%6000)/6000)**2
        if val<=score or np.random.random()<np.exp((score-val)/temp):order=trial;score=val;q=newq
    return record,best
def pack(streams):
    ct=np.full((9,50),-1)
    for n,l in enumerate(lens):ct[n,:l]=streams[n][:l]
    return ct
def plant():
    rng=random.Random(1447);d,s=33,8;root=rng.sample(range(83),83)
    words=[[rng.randrange(37) for _ in row] for row in rows.values()]
    for a,b,t in eq:words[b][t]=words[a][t]
    # Keep all six non-header edits from the physical stutter witness.
    w=json.loads(prev.read_bytes())['results'][0]['words']
    for t in range(25,50):words[0][t],words[1][t]=w[0][t],w[1][t]
    heads=rng.sample(range(4,33),9);heads[8]=1;heads[7]=34
    for word,h in zip(words,heads):word[0]=h
    streams=[encode(root,d,s,w) for w in words]
    check=audit(root,d,s,streams)
    assert check['broken']==check['out']==0 and len(check['stutter'])==6
    return streams
streams=list(rows.values());control=plant()
old=[r for r in json.loads(prev.read_bytes())['results'] if r['score']==0]
frozen=[dict(seed=r['seed'],**audit(r['root'],r['D'],r['S'],streams)) for r in old]
def task(arg):
    tag,st,d,s,seed=arg
    rng=random.Random(seed);initial=rng.sample(range(83),83)
    ct=pack(st)
    root,score=walk(np.array(initial),ct,eq,d,s,seed,600000)
    root=root.tolist();check=audit(root,d,s,st)
    assert score==check['out']+3*check['broken']+3*max(0,len(check['stutter'])-6)
    return dict(tag=tag,D=d,S=s,seed=seed,root=root,score=score,**check)
jobs=[(tag,st,33,8,144700+i) for tag,st in [('target',streams),('plant',control)] for i in range(8)]
with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(task,jobs))
print('frozen',[(r['depths'][2:],r['out']) for r in frozen])
print([(r['tag'],r['score'],r['out'],r['broken'],r['depths']) for r in results])
(here/'naugam_joint_opening.json').write_text(json.dumps(dict(frozen=frozen,results=results,plant=control,lengths=lens,names=names,equalities=ties(),
    coords='raw0 all nine full; unequal fitted prefix lengths and already exposed retrospective suffixes',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prev,Path(__file__))})))
