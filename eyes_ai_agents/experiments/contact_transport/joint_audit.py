import itertools
import json
import random
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(84),2));INDEX={p:i for i,p in enumerate(PAIRS)}

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def ix(a,b):
    return INDEX[min(a,b),max(a,b)]

def physical_matchings(word,aux):
    mate=[-1]*84;contact=[-1]*84
    for a,b in [(aux,83),*zip(word[::2],word[1::2])]:
        mate[a]=b;mate[b]=a
    walk=[aux]+[v for f,b in zip(word[::2],word[1::2]) for v in (b,f)]+[83]
    for a,b in zip(walk[::2],walk[1::2]):
        contact[a]=b;contact[b]=a
    return mate,contact

def main():
    record=HERE/'joint.json';result=json.loads(record.read_bytes())
    assert all(digest(ROOT/p)==h for p,h in result['hashes'].items())
    assert not result['recovery_gate'] and result['actual_key_fits']==0 and len(result['plants'])==1
    old=json.loads((HERE/'result.json').read_bytes());windows=old['windows']
    shape=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,shape.values()))==1036
    p=result['plants'][0];aux=p['auxiliary'];word=p['word']
    rng=random.Random(p['seed']);assert rng.randrange(83)==aux
    generated=[i for i in range(83) if i!=aux];rng.shuffle(generated);assert generated==word
    groups=[]
    for a,s,b,t,n in windows:
        for k in range(1,n):
            new={(a,s+k),(b,t+k)};touched=[g for g in groups if g&new]
            groups=[g for g in groups if not g&new];groups.append(new.union(*touched))
    groupof={point:i for i,g in enumerate(groups) for point in g};codes={};plain={}
    for name,row in shape.items():
        values=[]
        for t in range(2,len(row)):
            key=groupof.get((name,t),('single',name,t))
            if key not in codes:
                codes[key]=rng.randrange(42)
            values.append(codes[key])
        plain[name]=values
    assert plain==p['plain']
    arrays={};inverse={}
    for name,model in shape.items():
        deck=word[:];row=[rng.randrange(83),word[1]];forward=list(range(84));back=word[1]
        arrays[name,1]=deck[:];inverse[name,1]=list(range(84))
        for t,code in enumerate(plain[name],2):
            if code==41:
                row.append(aux)
            else:
                c=deck[2*code];row.append(c)
                deck=deck[:2*code+2][::-1]+deck[2*code+2:]
                forward=[c if v==back else back if v==c else v for v in forward];back=c
            inv=[0]*84
            for a,b in enumerate(forward):
                inv[b]=a
            arrays[name,t]=deck[:];inverse[name,t]=inv
        assert row==p['rows'][name]
    truth=physical_matchings(word,aux);assert list(map(list,truth))==p['truth']
    graphs=[[set() for _ in PAIRS] for _ in range(2)]
    for a,s,b,t,n in windows:
        lam=dict(zip(arrays[a,s],arrays[b,t]));lam[aux]=aux;lam[83]=83
        domain={aux,83}|set(p['rows'][a][s+1:s+n])|{arrays[a,s+k][1] for k in range(n)}
        partial={x:lam[x] for x in domain}
        gamma={inverse[a,s][x]:inverse[b,t][y] for x,y in partial.items()}
        for k in range(n):
            actual=dict(zip(arrays[a,s+k],arrays[b,t+k]));actual[aux]=aux;actual[83]=83
            assert actual==lam
            assert {inverse[a,s+k][x]:inverse[b,t+k][y] for x,y in partial.items()}==gamma
        for kind,mapping in ((0,partial),(1,gamma)):
            for x,y in itertools.combinations(mapping,2):
                u=ix(x,y);v=ix(mapping[x],mapping[y]);graphs[kind][u].add(v);graphs[kind][v].add(u)
    partitions=[];owners=[]
    for graph in graphs:
        seen=set();classes=[]
        for first in range(len(PAIRS)):
            if first in seen:
                continue
            todo=[first];group={first}
            while todo:
                more=graph[todo.pop()]-group;group.update(more);todo.extend(more)
            seen.update(group);classes.append(sorted(group))
        partitions.append(classes);owners.append({e:j for j,g in enumerate(classes) for e in g})
    values=[];incident=[]
    for kind,classes in enumerate(partitions):
        state=[];inc=[set() for _ in range(84)]
        for j,group in enumerate(classes):
            flat=[v for e in group for v in PAIRS[e]]
            state.append(0 if len(flat)!=len(set(flat)) else -1)
            for v in set(flat):
                inc[v].add(j)
            assert len({truth[kind][PAIRS[e][0]]==PAIRS[e][1] for e in group})==1
        values.append(state);incident.append(inc)
    values[0][owners[0][ix(aux,83)]]=1;values[1][owners[1][ix(aux,word[1])]]=1
    history={key:value for key,value in inverse.items() if key[0] in result['fit_panels']}
    processed=set()
    while True:
        changed=False
        def set_false(kind,j):
            nonlocal changed
            assert values[kind][j]!=1
            if values[kind][j]!=0:
                values[kind][j]=0;changed=True
        for kind in range(2):
            for vertex,choices in enumerate(incident[kind]):
                possible=[j for j in choices if values[kind][j]!=0]
                selected=[j for j in possible if values[kind][j]==1]
                assert possible and len(selected)<=1
                if selected:
                    for j in possible:
                        if j!=selected[0]:
                            set_false(kind,j)
                elif len(possible)==1:
                    values[kind][possible[0]]=1;changed=True
            for j,value in enumerate(values[kind]):
                if value!=1 or (kind,j) in processed:
                    continue
                processed.add((kind,j))
                for inv in history.values():
                    transform=inv
                    if kind==1:
                        transform=[0]*84
                        for a,b in enumerate(inv):
                            transform[b]=a
                    for e in partitions[kind][j]:
                        a,b=PAIRS[e]
                        other=owners[1-kind][ix(transform[a],transform[b])]
                        set_false(1-kind,other)
        if not changed:
            break
    fit=next(o for o in p['fit']['outcomes'] if 'trace' in o)
    assert fit['auxiliary']==aux and fit['status']=='UNKNOWN' and p['fit']['selected'] is None
    assert [sum(v!=0 for v in a) for a in values]==fit['active_classes']
    for kind,classes in enumerate(partitions):
        for j,value in enumerate(values[kind]):
            if value!=-1:
                assert all((truth[kind][PAIRS[e][0]]==PAIRS[e][1])==bool(value) for e in classes[j])
    binary=set()
    for inv in history.values():
        for e,(a,b) in enumerate(PAIRS):
            left=owners[0][e];right=owners[1][ix(inv[a],inv[b])]
            if values[0][left]!=0 and values[1][right]!=0:
                binary.add((left,right))
                assert not (truth[0][a]==b and truth[1][inv[a]]==inv[b])
    assert len(binary)==fit['binary_clauses']
    cuts=0
    for item in fit['trace']:
        if 'mate' not in item:
            continue
        candidate=[item['mate'],item['initial_contact']]
        for kind,m in enumerate(candidate):
            assert all(m[a]!=a and m[m[a]]==a for a in range(84))
            for j,group in enumerate(partitions[kind]):
                bits={m[PAIRS[e][0]]==PAIRS[e][1] for e in group}
                assert len(bits)==1
                if values[kind][j]!=-1:
                    assert bits=={bool(values[kind][j])}
        assert candidate[0][aux]==83 and candidate[1][aux]==word[1]
        for inv in history.values():
            assert all(candidate[1][inv[a]]!=inv[candidate[0][a]] for a in range(84))
        for cut in item['cuts']:
            c=set(cut['group']);d=set(cut['original_group']);inv=history[cut['panel'],cut['raw']]
            assert d=={inv[x] for x in c} and 0<len(c)<84
            assert all(candidate[0][x] in c for x in c) and all(candidate[1][x] in d for x in d)
            assert any(truth[0][x] not in c for x in c) or any(truth[1][x] not in d for x in d)
            cuts+=1
    assert len(fit['trace'])==512 and cuts==65536 and not p['gate']
    heldout=sum(len(shape[name])-2 for name in result['evaluation_panels']);assert heldout==357
    paths=[record,HERE/'JOINT_PLAN.md',HERE/'joint.py',HERE/'run.py',Path(__file__),ROOT/'data/corpus.json']
    output=dict(hashes={str(q.relative_to(ROOT)):digest(q) for q in paths},source_seed=p['seed'],
                physical_key_retained=True,binary_clauses_checked=len(binary),candidates_checked=512,
                connectivity_cuts_checked=cuts,heldout_rank_cells_not_evaluated=heldout,actual_key_fits=0)
    (HERE/'joint_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='hashes'}))

if __name__=='__main__':
    main()
