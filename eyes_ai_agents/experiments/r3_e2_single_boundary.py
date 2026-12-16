"""Clock-slot equations for the E2 repeated passage, with zero or one exceptional step."""
from collections import defaultdict,Counter
from pathlib import Path
import json,hashlib,random
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
N=83


def solve(row,k,s,trigger,tied=True,reserve=True,inside=False,probe=None):
    # Within a frame, root slot = ordinary head + local_time*stride.
    full=row
    if inside:row=full[:35]
    times=[(int(trigger is not None and t>trigger), t-trigger-1 if trigger is not None and t>trigger else t)
           for t in range(len(row))]
    nodes=[(phase,c) for (phase,_),c in zip(times,row)]
    graph={v:[] for v in nodes}
    if trigger is not None:graph.setdefault((1,row[trigger]),[])
    qnode=(-1,-1)
    def link(a,b,d):
        graph[a].append((b,d))
        graph[b].append((a,-d))
    if reserve:graph[qnode]=[]
    if trigger is not None:link(qnode,nodes[trigger],times[trigger][1]*s)
    if inside:
        for a,b in zip(full[:32],full[35:],strict=True):
            graph.setdefault((0,a),[])
            graph.setdefault((1,b),[])
            link((0,a),(1,b),(34-trigger)*s)
    elif tied:
        for t in range(32):link(nodes[t],nodes[t+35],(times[t+35][1]-times[t][1])*s)
    if probe is not None:
        assert inside
        c,preimage,fire=probe
        graph.setdefault((0,preimage),[])
        graph.setdefault((1,c),[])
        link((0,preimage),(1,c),(34-trigger)*s)
        graph.setdefault((1,preimage),[])
        times.append((1,31-trigger))
        nodes.append((1,preimage))
        if fire:link(qnode,(1,preimage),(31-trigger)*s)
    reads=defaultdict(list)
    for t,node in enumerate(nodes):reads[node].append(t)
    seen=set()
    pool=IDPool()
    groups=[]
    occupy=defaultdict(list)
    forbidden=defaultdict(list)
    qchoice={}
    clauses=[]
    def atmost(lits):
        if len(lits)>1:clauses.extend(CardEnc.atmost(lits,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for first in graph:
        if first in seen:continue
        offsets={first:0}; todo=[first]
        while todo:
            u=todo.pop()
            for v,d in graph[u]:
                z=(offsets[u]+d)%N
                if v in offsets:
                    if offsets[v]!=z:return None
                else:offsets[v]=z;todo.append(v)
        seen.update(offsets)
        options=[]
        for root in range(N):
            pos={v:(root+o)%N for v,o in offsets.items()}
            slots=[(phase,p) for (phase,c),p in pos.items() if phase>=0]
            if len(set(slots))!=len(slots):continue
            ordinary={(p-times[t][1]*s)%N for v,p in pos.items() for t in reads[v] if t!=trigger and not (probe and probe[2] and t==35)}
            if any(h>=k for h in ordinary):continue
            if qnode in pos:
                if pos[qnode]>=k or pos[qnode] in ordinary:continue
                if any(h!=pos[qnode] and (h-s)%N<k for h in range(k)):continue
            if trigger is not None and pos.get((1,row[trigger]),k)<k:continue
            b=pool.id()
            options.append((b,pos))
            if qnode in pos:qchoice[pos[qnode]]=b
            for h in ordinary:forbidden[h].append(b)
            for slot in slots:occupy[slot].append(b)
        if not options:return None
        lits=[b for b,pos in options];clauses.append(lits);atmost(lits);groups.append(options)
    for lits in occupy.values():atmost(lits)
    for q,b in qchoice.items():clauses.extend([[-b,-v] for v in forbidden[q]])
    with Solver(name='cadical195',bootstrap_with=clauses) as sat:
        if not sat.solve():return None
        model=set(sat.get_model())
    pos={v:p for group in groups for b,opts in group if b in model for v,p in opts.items()}
    decks=[]
    for phase in range(1+int(trigger is not None)):
        d=[None]*N
        for (f,c),p in pos.items():
            if f==phase:
                assert d[p] is None
                d[p]=c
        unused=iter(sorted(set(range(N))-set(d)))
        decks.append([next(unused) if c is None else c for c in d])
    q=pos.get(qnode)
    G=None
    if trigger is not None:
        prior=[decks[0][(p+s*trigger)%N] for p in range(N)]
        G=[prior.index(c) for c in decks[1]]
        assert G.index(q)>=k
    d=decks[0];word=[]
    for t,c in enumerate(full+([probe[0]] if probe else [])):
        at_trigger=t==trigger or (inside and t==35+trigger) or bool(probe and t==67 and probe[2])
        h=d.index(c);word.append(h)
        assert h<k and (not reserve or (h==q)==at_trigger)
        d=[d[p] for p in G] if at_trigger else [d[(p+s)%N] for p in range(N)]
    assert not tied or word[:32]==word[35:67]
    return dict(k=k,s=s,trigger=trigger,q=q,root=decks[0],G=G,word=word)


def main():
    src=ROOT/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    row=full['E2'][39:106]
    rng=random.Random(1433)
    for trigger in (None,32,33,34):
        k,s,q=27,35,4
        d=rng.sample(range(N),N)
        G=rng.sample(range(N),N)
        j=G.index(q);G[j],G[70]=G[70],G[j]
        ordinary=[h for h in range(k) if h!=q]
        w=rng.choices(ordinary,k=35)
        if trigger is not None:w[trigger]=q
        w+=w[:32];ct=[]
        for h in w:
            ct.append(d[h]);d=[d[p] for p in G] if h==q else [d[(i+s)%N] for i in range(N)]
        assert solve(ct,k,s,trigger)
    cases=[];witnesses={}
    for k in (27,37,41):
        for s in range(k,42):
            for name,t,tied,res in [('untied',None,False,False),('pure',None,True,False),('zero',None,True,True)]+[(str(t),t,True,True) for t in (32,33,34)]:
                w=solve(row,k,s,t,tied,res)
                cases.append([k,s,name,w is not None])
                if w:witnesses.setdefault((k,name),w)
    print(Counter((k,name) for k,s,name,ok in cases if ok),flush=True)
    out=dict(cases=cases,witnesses={str(k):w for k,w in witnesses.items()},coords='E2 raw[39,106), paired [39,71) and [74,106), local trigger index added to 39. Retrospective, arbitrary private entry.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
