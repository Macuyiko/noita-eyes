import itertools
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=84
PAIRS=list(itertools.combinations(range(N),2))
INDEX={p:i for i,p in enumerate(PAIRS)}

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def index(a,b):
    return INDEX[min(a,b),max(a,b)]

def reconstruct(rows,aux,windows):
    initial=next(iter(rows.values()))[1]
    if initial==aux:
        return None,'auxiliary_equals_initial_back'
    invs={};backs={};all_inverses=[]
    for name,row in rows.items():
        forward=list(range(N));back=initial
        invs[name,1]=list(range(N));backs[name,1]=back;all_inverses.append(list(range(N)))
        for t in range(2,len(row)):
            c=row[t]
            if c!=aux:
                if c==back:
                    return None,'ordinary_repeat'
                forward=[c if v==back else back if v==c else v for v in forward]
                back=c
            inverse=[0]*N
            for i,v in enumerate(forward):
                inverse[v]=i
            invs[name,t]=inverse;backs[name,t]=back;all_inverses.append(inverse)
    graphs=[[set() for _ in PAIRS] for _ in range(2)];maps=[]
    for a,s,b,t,n in windows:
        correspondence={};preimages={}
        requests=[(aux,aux),(83,83)]+[(rows[a][s+k],rows[b][t+k]) for k in range(1,n)]+[
            (backs[a,s+k],backs[b,t+k]) for k in range(n)]
        for x,y in requests:
            if (x in correspondence and correspondence[x]!=y) or (y in preimages and preimages[y]!=x):
                return None,'relative_map_conflict'
            correspondence[x]=y;preimages[y]=x
        gamma0=None
        for k in range(n):
            left=invs[a,s+k];right=invs[b,t+k]
            gamma={left[x]:right[y] for x,y in correspondence.items()}
            if gamma0 is None:
                gamma0=gamma
            assert gamma==gamma0 # later aligned states add the same relations
        for kind,mapping in ((0,correspondence),(1,gamma0)):
            for x,y in itertools.combinations(mapping,2):
                u=index(x,y);v=index(mapping[x],mapping[y])
                graphs[kind][u].add(v);graphs[kind][v].add(u)
        maps.append(correspondence)
    groups=[]
    for graph in graphs:
        seen=set();components=[]
        for first in range(len(PAIRS)):
            if first in seen:
                continue
            todo=[first];found={first}
            while todo:
                new=graph[todo.pop()]-found;found.update(new);todo.extend(new)
            seen.update(found);components.append(sorted(found))
        groups.append(components)
    values=[];owners=[]
    for kind,components in enumerate(groups):
        anchor=index(aux,83 if kind==0 else initial)
        covered={aux,83 if kind==0 else initial}
        owner={e:i for i,g in enumerate(components) for e in g};owners.append(owner)
        assert components[owner[anchor]]==[anchor]
        assignment=[];possible=defaultdict(set)
        for i,g in enumerate(components):
            flat=[v for e in g for v in PAIRS[e]]
            if anchor in g:
                value=1
            elif len(flat)!=len(set(flat)) or set(flat)&covered:
                value=0
            else:
                value=-1
            assignment.append(value)
            if value!=0:
                for v in set(flat):
                    possible[v].add(i)
        for v in range(N):
            assert len(possible[v])==(1 if v in covered else len(possible[v]))
            if v not in covered:
                assert len(possible[v])>=2 # no further singleton unit exists
        values.append(assignment)
    # The only true classes are the two anchors. Their cross-matching
    # two-cycle implications are already false by matching coverage.
    assert values[1][owners[1][index(aux,83)]]==0
    for name,row in rows.items():
        for t in range(1,len(row)):
            assert values[0][owners[0][index(aux,backs[name,t])]]==0
    return dict(classes=list(map(len,groups)),values=values,maps=maps),None

def main():
    source=ROOT/'data/corpus.json';record=HERE/'screen.json'
    result=json.loads(record.read_bytes());plants=json.loads((HERE/'result.json').read_bytes())
    assert all(digest(ROOT/p)==h for p,h in result['hashes'].items())
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    rows={p:full[p] for p in result['fit_panels']}
    permutation=result['control_permutation']
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    summaries=[]
    for name,data,outcomes in [('actual',rows,result['actual']),('control',control,result['control'])]:
        rejected=0;surviving=[]
        for r in outcomes:
            checked,error=reconstruct(data,r['auxiliary'],plants['windows'])
            if error is not None:
                assert r['status']=='EXCLUDED' and r['certificate']['reason']==error
                rejected+=1
            else:
                assert r['status']=='UNKNOWN' and r['covered']==[2,2]
                assert checked['classes']==r['classes']
                h=sha256(json.dumps(checked['values'],separators=(',',':')).encode()).hexdigest()
                assert h==r['closure_sha256']
                surviving.append(r['auxiliary'])
        assert rejected==70 and len(surviving)==13
        summaries.append(dict(dataset=name,rejected=rejected,surviving=surviving,only_anchor_pairs_forced=True))
    assert result['necessary_only'] and result['actual_key_fits']==0
    paths=[source,record,HERE/'run.py',HERE/'SCREEN_PLAN.md',HERE/'screen.py',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},summaries=summaries,
                independent_pair_graph_closure=True,state_redundancy_checked=True,actual_key_fits=0)
    (HERE/'screen_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(summaries))

if __name__=='__main__':
    main()
