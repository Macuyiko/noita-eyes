"""Known-key fixed-read pivot codec; output fibres must be matchings."""
from itertools import combinations

def chart14():
    return {edge:rank%83 for rank,edge in enumerate(combinations(range(14),2))}

def chart15():
    groups=[[edge] for edge in combinations(range(15),2)]
    while len(groups)>83:
        found=False
        for i,left in enumerate(groups):
            used={v for edge in left for v in edge}
            for j in range(i+1,len(groups)):
                if all(v not in used for edge in groups[j] for v in edge):
                    groups[i]+=groups[j];groups.pop(j);found=True;break
            if found:break
        assert found
    return {edge:color for color,group in enumerate(groups) for edge in group}

def validate_chart(chart,n):
    assert set(chart)==set(combinations(range(n),2))
    fibers={color:[] for color in chart.values()}
    for edge,color in chart.items():fibers[color].append(edge)
    assert all(len({v for e in es for v in e})==2*len(es) for es in fibers.values())
    return fibers

def encrypt(inputs,key,chart):
    deck=list(key);ct=[]
    for symbol in inputs:
        j=symbol+2
        if not 2<=j<len(deck):raise ValueError('input outside nonpivot head alphabet')
        edge=tuple(sorted((deck[1],deck[j])));ct.append(chart[edge])
        deck[0],deck[1],deck[j]=deck[1],deck[j],deck[0]
    return ct

def decrypt(ciphertext,key,chart):
    deck=list(key);fibers=validate_chart(chart,len(deck));inputs=[]
    for color in ciphertext:
        candidates=[edge for edge in fibers.get(color,[]) if deck[1] in edge]
        if len(candidates)!=1:raise ValueError('no unique pair at current read card')
        edge=candidates[0];other=edge[0]if edge[1]==deck[1]else edge[1];j=deck.index(other)
        if j<2:raise ValueError('pair contains unavailable pivot card')
        inputs.append(j-2);deck[0],deck[1],deck[j]=deck[1],deck[j],deck[0]
    return inputs
