import importlib.util
import itertools
import json
import random
from collections import defaultdict,deque
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEPENDENCY=ROOT/'experiments/packet_turnover/run.py'
spec=importlib.util.spec_from_file_location('packet_core',DEPENDENCY)
packet=importlib.util.module_from_spec(spec);spec.loader.exec_module(packet)
WINDOWS=(("E2",39,"E2",74,32),("E4",57,"E5",58,33),
         ("E4",68,"W4",71,34),("E1",33,"W1",33,17))
TRAIN=('E1','W1','E2','E4','W4','E5')
EVAL=('W2','E3','W3')
N=84
PAIRS=list(itertools.combinations(range(N),2))
INDEX={p:i for i,p in enumerate(PAIRS)}

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def edge(a,b):
    assert a!=b
    return INDEX[min(a,b),max(a,b)]

class DSU:
    def __init__(self):
        self.parent=list(range(len(PAIRS)))
    def root(self,x):
        while self.parent[x]!=x:
            self.parent[x]=self.parent[self.parent[x]];x=self.parent[x]
        return x
    def union(self,a,b):
        a,b=self.root(a),self.root(b)
        if a!=b:
            self.parent[b]=a
    def groups(self):
        groups=defaultdict(list)
        for i in range(len(PAIRS)):
            groups[self.root(i)].append(i)
        return sorted(groups.values(),key=lambda x:x[0])

def states(rows,aux):
    history={};backs={};all_inverse=[];c0=next(iter(rows.values()))[1]
    if aux==c0:
        return None,None,None,dict(reason='auxiliary_equals_initial_back')
    for name,row in rows.items():
        assert row[1]==c0
        inv=list(range(N));back=c0
        history[name,1]=inv[:];backs[name,1]=back;all_inverse.append(inv[:])
        for t in range(2,len(row)):
            c=row[t]
            if c!=aux:
                if c==back:
                    return None,None,None,dict(reason='ordinary_repeat',panel=name,raw=t,eye=c)
                inv[back],inv[c]=inv[c],inv[back];back=c
            history[name,t]=inv[:];backs[name,t]=back;all_inverse.append(inv[:])
    return history,backs,all_inverse,None

def build(rows,aux,truth=None):
    history,backs,inverses,error=states(rows,aux)
    if error:
        return None,error
    dsus=[DSU(),DSU()];maps=[];equivalences=[0,0]
    truth_edges=None
    if truth is not None:
        truth_edges=[{edge(i,j) for i,j in enumerate(m) if i<j} for m in truth]
    def join(kind,a,b):
        if truth_edges is not None:
            assert (a in truth_edges[kind])==(b in truth_edges[kind])
        dsus[kind].union(a,b);equivalences[kind]+=1
    for wid,(p,s,q,t,length) in enumerate(WINDOWS):
        mapping={};reverse={};origins={}
        def add(a,b,origin):
            if (a in mapping and mapping[a]!=b) or (b in reverse and reverse[b]!=a):
                return dict(reason='relative_map_conflict',window=wid,new=[a,b],origin=origin,
                            existing=sorted(mapping.items()))
            mapping[a]=b;reverse[b]=a;origins[a]=origin
            return None
        for a,b,origin in [(aux,aux,'auxiliary'),(83,83,'sentinel')]+[
            (rows[p][s+k],rows[q][t+k],['emission',k]) for k in range(1,length)]+[
            (backs[p,s+k],backs[q,t+k],['back',k]) for k in range(length)]:
            error=add(a,b,origin)
            if error:
                return None,error
        points=sorted(mapping)
        for a,c in itertools.combinations(points,2):
            join(0,edge(a,c),edge(mapping[a],mapping[c]))
        for k in range(length):
            left=history[p,s+k];right=history[q,t+k]
            for a,c in itertools.combinations(points,2):
                join(1,edge(left[a],left[c]),edge(right[mapping[a]],right[mapping[c]]))
        maps.append(dict(window=wid,map=sorted(mapping.items())))
    groups=[d.groups() for d in dsus]
    return dict(groups=groups,inverses=inverses,maps=maps,equivalences=equivalences),None

def propagate(model,aux,c0,truth=None):
    groups=model['groups'];owners=[];vertices=[];incident=[]
    values=[];trace=[];queue=deque();processed=set()
    truth_ids=None
    if truth is not None:
        truth_ids=[{edge(i,j) for i,j in enumerate(m) if i<j} for m in truth]
    for kind in range(2):
        owner=[0]*len(PAIRS);verts=[];inc=[set() for _ in range(N)]
        for j,group in enumerate(groups[kind]):
            flat=[v for e in group for v in PAIRS[e]];verts.append(set(flat))
            for e in group:
                owner[e]=j
            for v in set(flat):
                inc[v].add(j)
        owners.append(owner);vertices.append(verts);incident.append(inc);values.append([-1]*len(verts))
    def assign(kind,j,value,reason):
        if values[kind][j]==value:
            return None
        if values[kind][j]!=-1:
            return dict(reason='class_conflict',kind=kind,group=j,wanted=value,previous=values[kind][j],cause=reason)
        if truth_ids is not None:
            assert all((e in truth_ids[kind])==bool(value) for e in groups[kind][j])
        values[kind][j]=value;trace.append([kind,j,value,reason]);queue.append((kind,j,value))
        return None
    for kind in range(2):
        for j,group in enumerate(groups[kind]):
            flat=[v for e in group for v in PAIRS[e]]
            if len(flat)!=len(set(flat)):
                error=assign(kind,j,0,'incident_collision')
                if error:
                    return None,error
    for kind,pair in [(0,(aux,83)),(1,(aux,c0))]:
        error=assign(kind,owners[kind][edge(*pair)],1,'anchor')
        if error:
            return None,error
    while True:
        while queue:
            kind,j,value=queue.popleft()
            if not value:
                continue
            for v in vertices[kind][j]:
                for other in incident[kind][v]-{j}:
                    error=assign(kind,other,0,['covered',j,v])
                    if error:
                        return None,error
            # A true mate/contact edge cannot also be a contact/mate edge
            # at any fitted state; otherwise those two vertices disconnect.
            for inv in model['inverses']:
                if kind==1:
                    forward=[0]*N
                    for i,v in enumerate(inv):
                        forward[v]=i
                else:
                    forward=inv
                for e in groups[kind][j]:
                    a,b=PAIRS[e]
                    other=owners[1-kind][edge(forward[a],forward[b])]
                    error=assign(1-kind,other,0,['parallel',kind,j])
                    if error:
                        return None,error
        changed=False
        for kind in range(2):
            for v,choices in enumerate(incident[kind]):
                possible=[j for j in choices if values[kind][j]!=0]
                if not possible:
                    return None,dict(reason='uncovered_vertex',kind=kind,vertex=v,
                                     trace=trace,class_counts=list(map(len,groups)))
                if len(possible)==1 and values[kind][possible[0]]==-1:
                    error=assign(kind,possible[0],1,['only_choice',v])
                    if error:
                        return None,error
                    changed=True
        if not changed and not queue:
            break
    matchings=[]
    for kind in range(2):
        matching=[-1]*N
        for j,value in enumerate(values[kind]):
            if value==1:
                for e in groups[kind][j]:
                    a,b=PAIRS[e];matching[a]=b;matching[b]=a
        matchings.append(matching)
    return dict(matchings=matchings,values=values,trace=trace,
                covered=[sum(v>=0 for v in m) for m in matchings],
                classes=list(map(len,groups))),None

def candidate(rows,aux,truth=None):
    model,error=build(rows,aux,truth)
    if error:
        return dict(auxiliary=aux,status='EXCLUDED',certificate=error)
    solved,error=propagate(model,aux,next(iter(rows.values()))[1],truth)
    if error:
        return dict(auxiliary=aux,status='EXCLUDED',certificate=error,
                    classes=list(map(len,model['groups'])),equivalences=model['equivalences'])
    result=dict(auxiliary=aux,status='UNKNOWN',covered=solved['covered'],classes=solved['classes'],
                equivalences=model['equivalences'],maps=model['maps'],
                closure_sha256=sha256(json.dumps(solved['values'],separators=(',',':')).encode()).hexdigest())
    if all(n==N for n in solved['covered']):
        mate,contact=solved['matchings']
        if len(packet.components(mate,contact))!=1:
            return dict(result,status='EXCLUDED',certificate=dict(reason='unique_disconnected_initial'))
        word=packet.order(mate,contact,aux)
        ranks,valid=packet.decode(rows,word,aux)
        if not valid:
            return dict(result,status='EXCLUDED',certificate=dict(reason='unique_invalid_trace'))
        for p,s,q,t,n in WINDOWS:
            if ranks[p][s+1-2:s+n-2]!=ranks[q][t+1-2:t+n-2]:
                return dict(result,status='EXCLUDED',certificate=dict(reason='unique_wrong_input_ties'))
        result.update(status='RECOVERED',word=word,mate=mate,initial_contact=contact,ranks=ranks)
    return result

def generate(shape,seed):
    rng=random.Random(seed);aux=rng.randrange(83)
    word=[i for i in range(83) if i!=aux];rng.shuffle(word)
    coords=[(p,t) for p,row in shape.items() for t in range(2,len(row))]
    parent={p:p for p in coords}
    def root(p):
        while parent[p]!=p:
            parent[p]=parent[parent[p]];p=parent[p]
        return p
    for p,s,q,t,n in WINDOWS:
        for k in range(1,n):
            parent[root((q,t+k))]=root((p,s+k))
    codes={}
    for point in coords:
        r=root(point)
        if r not in codes:
            codes[r]=rng.randrange(42)
    rows={};plain={}
    for p,model in shape.items():
        deck=word[:];row=[rng.randrange(83),word[1]];inputs=[]
        for t in range(2,len(model)):
            r=codes[root((p,t))];inputs.append(r)
            if r==41:
                row.append(aux)
            else:
                row.append(deck[2*r]);deck[:2*r+2]=reversed(deck[:2*r+2])
        rows[p]=row;plain[p]=inputs
    truth=packet.matchings(word,aux)
    return dict(seed=seed,auxiliary=aux,word=word,rows=rows,plain=plain,truth=truth)

def main():
    source=ROOT/'data/corpus.json';shape=json.loads(source.read_bytes())['full']
    assert sum(map(len,shape.values()))==1036
    plants=[]
    for i in range(3):
        p=generate(shape,622000+i)
        train={name:p['rows'][name] for name in TRAIN}
        true_case=candidate(train,p['auxiliary'],p['truth'])
        assert true_case['status']!='EXCLUDED'
        print('plant',i,'true auxiliary',p['auxiliary'],true_case['status'],
              true_case.get('covered'),true_case.get('classes'),flush=True)
        outcomes=[candidate(train,j) for j in range(83)]
        recovered=[r for r in outcomes if r['status']=='RECOVERED']
        gate=False
        if len(recovered)==1:
            selected=recovered[0]
            held={name:p['rows'][name] for name in EVAL}
            decoded,valid=packet.decode(held,selected['word'],selected['auxiliary'])
            pairs=[(a,b) for name in EVAL for a,b in zip(decoded[name],p['plain'][name],strict=True)]
            correct=sum(a==b for a,b in pairs)
            gate=valid and 10*correct>=9*len(pairs)
            selected.update(heldout_valid=valid,heldout_correct=correct,heldout_size=len(pairs))
        p.update(true_case=true_case,outcomes=outcomes,gate=gate);plants.append(p)
        print('plant',i,'statuses',{s:sum(r['status']==s for r in outcomes) for s in ('EXCLUDED','UNKNOWN','RECOVERED')},'gate',gate,flush=True)
    paths=[source,DEPENDENCY,HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},windows=WINDOWS,
                fit_panels=TRAIN,evaluation_panels=EVAL,plants=plants,
                recovery_gate=all(p['gate'] for p in plants),actual_fits=0)
    (HERE/'result.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
