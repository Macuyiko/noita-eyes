"""Construct (or detect inconsistent slot constraints in) a local switching substitution."""
import hashlib
import random
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ANCHORS=[('W1',50),('W1',80),('E2',55),('E2',90)]
def build(rows,k,stationary=None,independent=False):
    left,right=-18,16
    groups={};occ={};intervals={}
    for idx,(name,t) in enumerate(ANCHORS):
        begin=t+left;end=t+right
        if independent:
            intervals[idx]=(begin,end)
        else:
            lo,hi=intervals.get(name,(begin,end))
            intervals[name]=min(lo,begin),max(hi,end)
    def domain(idx,name):return idx if independent else name
    for name,(lo,hi) in intervals.items():
        state=(name,0)
        physical=ANCHORS[name][0] if independent else name
        for t in range(lo,hi):
            c=rows[physical][t];vertex=(state,c)
            groups.setdefault(state,{})[c]=vertex;occ[name,t]=vertex
            for idx,(p,a) in enumerate(ANCHORS):
                if domain(idx,p)==name and t==a+k and idx!=stationary:
                    state=(name,idx+1)
    parent={v:v for v in occ.values()}
    def find(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]];v=parent[v]
        return v
    for z in range(left,right):
        vertices=[occ[domain(i,n),a+z] for i,(n,a) in enumerate(ANCHORS)]
        if z!=k:
            for v in vertices[1:]:parent[find(v)]=find(vertices[0])
    def fail(reason,detail):return dict(status=reason,detail=detail)
    for state,vals in groups.items():
        by={}
        for c,v in vals.items():
            label=find(v)
            if label in by:return fail('slot collision',[state,by[label],c])
            by[label]=c
    triggers=[find(occ[domain(i,n),t+k]) for i,(n,t) in enumerate(ANCHORS)]
    ordinary={find(v) for (panel,t),v in occ.items() if not any(domain(i,n)==panel and t==a+k for i,(n,a) in enumerate(ANCHORS))}
    if len(set(triggers))!=4 or any(v in ordinary for i,v in enumerate(triggers) if i!=stationary):
        return fail('trigger reused',[])
    labels={find(v) for v in parent}
    neighbors={v:set() for v in labels}
    for vals in groups.values():
        members={find(v) for v in vals.values()}
        for v in members:neighbors[v].update(members-{v})
    for i,v in enumerate(triggers):
        for u in (set(triggers)-{v})|(ordinary-{v} if i!=stationary else set()):
            neighbors[v].add(u);neighbors[u].add(v)
    coloring={}
    while len(coloring)<len(labels):
        def rank(v):return (len({coloring[u] for u in neighbors[v] if u in coloring}),len(neighbors[v]),v)
        v=max(labels-coloring.keys(),key=rank)
        taken={coloring[u] for u in neighbors[v] if u in coloring}
        coloring[v]=next(h for h in range(83) if h not in taken)
    decks={}
    for state,vals in groups.items():
        assigned={coloring[find(v)]:c for c,v in vals.items()}
        spare=iter(sorted(set(range(83))-set(assigned.values())))
        decks[state]=[assigned[h] if h in assigned else next(spare) for h in range(83)]
    moves={};roots={};heads={};next_reads={}
    for panel,(lo,hi) in intervals.items():
        physical=ANCHORS[panel][0] if independent else panel
        current=decks[panel,0];roots[panel]=current;word=[]
        for t in range(lo,hi):
            h=coloring[find(occ[panel,t])]
            assert current[h]==rows[physical][t]
            word.append(h)
            for i,(n,a) in enumerate(ANCHORS):
                if domain(i,n)==panel and t==a+k and i!=stationary:
                    new=decks[panel,i+1]
                    moves[h]=[current.index(c) for c in new]
                    current=new
        heads[panel]=word
        next_reads[panel]=current.index(rows[physical][hi])
    size=1+max(coloring.values());identity=list(range(83))
    for panel,word in heads.items():
        deck=roots[panel].copy();out=[]
        for h in word:
            out.append(deck[h]);deck=[deck[x] for x in moves.get(h,identity)]
        n=ANCHORS[panel][0] if independent else panel
        lo,hi=intervals[panel];assert out==rows[n][lo:hi]
    for z in range(left,right):
        reads={heads[domain(i,n)][a+z-intervals[domain(i,n)][0]] for i,(n,a) in enumerate(ANCHORS)}
        assert len(reads)==(4 if z==k else 1)
    return dict(status='replayed',K=size,rows=len({tuple(v) for v in [identity,*moves.values()]}),
                key_sha256=hashlib.sha256(json.dumps([roots,moves],sort_keys=True).encode()).hexdigest(),
                intervals=intervals,roots=roots,moves=moves,heads=heads,next_reads=next_reads)
def main():
    source=HERE.parent/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    result={}
    for mode in ('continuous','separate'):
        result[mode]={str(k):{str(s):build(rows,k,s,mode=='separate') for s in (None,0,1,2,3)} for k in (4,5,6,7)}
    controls=[]
    for seed in range(8):
        rng=random.Random(seed)
        word=[rng.randrange(16) for _ in range(34)]
        word[30:]=word[:4]
        plant={n:[0]*len(rows[n]) for n in ('E2','W1')}
        identity=list(range(83));rules={h:rng.sample(identity,83) for h in range(21,24)}
        for name in plant:
            inputs={}
            for i,(n,a) in enumerate(ANCHORS):
                if n!=name:continue
                for offset,h in enumerate(word,-18):
                    if offset==4:h=20+i
                    assert inputs.setdefault(a+offset,h)==h
            deck=rng.sample(identity,83)
            for t in range(min(inputs),max(inputs)+1):
                h=inputs.get(t,6);plant[name][t]=deck[h]
                deck=[deck[j] for j in rules.get(h,identity)]
        fit=build(plant,4,0)
        assert fit['status']=='replayed'
        controls.append(dict(seed=seed,key_sha256=fit['key_sha256'],plant_sha256=hashlib.sha256(json.dumps(plant,sort_keys=True).encode()).hexdigest()))
    return dict(result=result,controls=controls,frame='four raw anchors in ANCHORS, offsets [-18,16); continuous mode W1/E2 separate roots but physical trajectories within each panel, E2 gap included as ordinary',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
if __name__=='__main__':print(json.dumps(main()))
