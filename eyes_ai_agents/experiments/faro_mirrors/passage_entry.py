"""Fit one repeated passage by embedding its partial label map in entry charts."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from joint_key import ROOT, decode, step


def embed(rows,bits,special,ties,cap):
    n=83
    slots=range(n)
    dom=[set(slots) for _ in slots]
    charts=[]
    for row,word in zip(rows,bits):
        chart=list(slots)
        states=[chart]
        for c,b in zip(row,word):
            dom[c].intersection_update(x for h,x in enumerate(chart) if (h in special)==b)
            chart=step(chart,2,False,b)
            states.append(chart)
        charts.append(states)
    graph=[[] for _ in slots]
    for p,t,q,u,c,e in ties:
        left,right=charts[p][t],charts[q][u]
        graph[c].append((e,dict(zip(left,right))))
        graph[e].append((c,dict(zip(right,left))))
    groups=[]
    seen=set()
    for c in slots:
        if c in seen:
            continue
        component={c}
        stack=[c]
        while stack:
            for other,_ in graph[stack.pop()]:
                if other not in component:
                    component.add(other)
                    stack.append(other)
        seen.update(component)
        choices=[]
        for x in sorted(dom[c]):
            assign={c:x}
            todo=[c]
            valid=True
            while todo and valid:
                a=todo.pop()
                for b,f in graph[a]:
                    y=f[assign[a]]
                    if y not in dom[b] or (b in assign and assign[b]!=y):
                        valid=False
                        break
                    if b not in assign:
                        assign[b]=y
                        todo.append(b)
            if valid and len(set(assign.values()))==len(component):
                choices.append((sum(1<<v for v in assign.values()),assign))
        if not choices:
            return 'empty component',None
        groups.append(choices)
    nodes=0
    def visit(groups,used):
        nonlocal nodes
        if not groups:
            return {}
        nodes+=1
        if nodes>cap:
            raise TimeoutError
        available=[[v for v in g if not v[0]&used] for g in groups]
        i=min(range(len(groups)),key=lambda j:len(available[j]))
        for mask,a in available[i]:
            tail=visit(available[:i]+available[i+1:],used|mask)
            if tail is not None:
                return {**tail,**a}
        return None
    try:
        assignment=visit(groups,0)
    except TimeoutError:
        return 'cap',None
    if assignment is None:
        return 'no packing',None
    return 'fit',sorted(slots,key=assignment.get)


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    keyfile=Path(__file__).with_name('joint_key.json')
    k=json.loads(keyfile.read_text())['witness']
    special=set(k['special'])
    panels=json.loads(corpus.read_text())['full']
    rows=[panels[p][1:] for p in ('E1','W1','E2')]
    hs=[decode(row,k['initial'],2,False,special) for row in rows]
    words=[[h in special for h in heads[:end]] for heads,end in zip(hs,(49,49,28))]
    ties=[]
    for i,j in itertools.combinations(range(3),2):
        for t in (range(49) if (i,j)==(0,1) else range(24,28)):
            if hs[i][t]==hs[j][t]:
                ties.append((i,t,j,t,rows[i][t],rows[j][t]))
    # Plant the repeated passage in the same opening template, retaining the original gap.
    plant=rows[2][:34]
    state=k['initial']
    for h in hs[2][:34]:
        state=step(state,2,False,h in special)
    for h in hs[1][29:56]:
        plant.append(state[h])
        state=step(state,2,False,h in special)
    def passage(r):
        return [(1,29,2,34,rows[1][29+i],r[34+i]) for i in range(27)]
    def replay(r,deck):
        out=[decode(row,deck,2,False,special) for row in r]
        assert sum(a!=b for a,b in zip(out[0][:49],out[1][:49]))==4
        assert sum(out[i][t]!=out[j][t] for i,j in itertools.combinations(range(3),2)
                   for t in range(24,28))==8
        assert out[1][29:56]==out[2][34:61]
    records={}
    for name,r in [('plant',rows[:2]+[plant]),('eyes',rows)]:
        counts=Counter()
        winner=None
        for gap in itertools.product((False,True),repeat=6):
            status,deck=embed(r,words[:2]+[words[2]+list(gap)],special,ties+passage(r[2]),10000)
            counts[status]+=1
            if deck:
                replay(r,deck)
                if winner is None:
                    winner=deck
        records[name]=dict(counts=dict(counts),first_deck=winner)
        print(name,counts,flush=True)
        if name=='plant':
            assert winner is not None
        elif winner:
            full={p:[None]+decode(row[1:],winner,2,False,special) for p,row in panels.items()}
            records[name]['H3_equal']=sum(x==y for x,y in zip(full['E4'][69:102],full['W4'][72:105]))
            records[name]['H1_equal']=sum(x==y for x,y in zip(full['E2'][40:71],full['E2'][75:106]))
            records[name]['used_heads']=len({h for row in full.values() for h in row[1:]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,
        coordinates='zero-based raw header-inclusive shared reset raw1, H5 W1[30:57) E2[35:62)',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,keyfile,Path(__file__),keyfile.with_suffix('.py')]})))
