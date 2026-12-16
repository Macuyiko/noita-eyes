"""Proven head-name symmetries; no source-specific inference."""
import itertools
import re


def signatures(chart,n,u):
    pairs=list(itertools.combinations(range(n),2));labels=[[] for _ in range(n)]
    for eye,value in enumerate(chart):
        if value<len(pairs):
            a,b=pairs[value];labels[a].append(eye);labels[b].append(eye)
    total=len(chart)
    out=[total*sorted(row)[0]+sorted(row)[1] for row in labels]
    assert len(set(out))==n
    return out


def required_alphabet(chart,observed,n,u):
    heads=list(itertools.combinations(range(1,n),2));rank=signatures(chart,n,u)
    return set(observed)|{heads.index((i,i+1)) for i in range(1,n-1) if rank[i]>rank[i+1]}


def allowed(chart,palette,n,u):
    return required_alphabet(chart,palette,n,u)==set(palette)


def relabel(chart,palette,n,u,i):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2))
    sigma=list(range(n));sigma[i],sigma[i+1]=sigma[i+1],sigma[i]
    out=[value if value>=len(pairs) else pairs.index(tuple(sorted(sigma[x] for x in pairs[value]))) for value in chart]
    code_map=[heads.index(tuple(sorted((sigma[a],sigma[b])))) for a,b in heads]+list(range(len(heads),len(heads)+u))
    return out,sorted(code_map[c] for c in palette),code_map


def normalize(chart,palette,n,u):
    heads=list(itertools.combinations(range(1,n),2));chart=list(chart);palette=sorted(palette)
    mapping=list(range(len(heads)+u));steps=[]
    while True:
        before=signatures(chart,n,u)
        i=next((i for i in range(1,n-1) if heads.index((i,i+1)) not in palette and before[i]>before[i+1]),None)
        if i is None:
            return dict(chart=chart,palette=palette,code_map=mapping,steps=steps)
        chart,palette,step_map=relabel(chart,palette,n,u,i)
        mapping=[step_map[c] for c in mapping];after=signatures(chart,n,u)
        assert tuple(after[1:])<tuple(before[1:])
        steps.append(dict(adjacent=i,before=before,after=after))
        assert len(steps)<=((n-1)*(n-2))//2


def training_alignment(decoded,truth):
    if len(decoded)!=len(truth) or any(len(a)!=len(b) for a,b in zip(decoded,truth)):
        return None
    mapping={};inverse={}
    for row_a,row_b in zip(decoded,truth):
        for a,b in zip(row_a,row_b):
            if a in mapping and mapping[a]!=b or b in inverse and inverse[b]!=a:
                return None
            mapping[a]=b;inverse[b]=a
    return mapping


def apply_alignment(decoded,mapping):
    if mapping is None or any(c not in mapping for row in decoded for c in row):
        return None
    return [[mapping[c] for c in row] for row in decoded]


def find_used(model,total):
    found={}
    for index,v in enumerate(model.proto.variables):
        match=re.fullmatch(r'used(\d+)',v.name)
        if match:
            found[int(match.group(1))]=model.get_bool_var_from_proto_index(index)
    assert sorted(found)==list(range(total))
    return [found[i] for i in range(total)]


def add_cuts(model,chart,used,n,u):
    pairs=list(itertools.combinations(range(n),2));heads=list(itertools.combinations(range(1,n),2));total=len(chart)
    inverse=[model.new_int_var(0,total-1,f'sym_inverse{k}') for k in range(total)]
    model.add_inverse(chart,inverse);ranks=[]
    for vertex in range(n):
        incident=[inverse[k] for k,pair in enumerate(pairs) if vertex in pair]
        first=model.new_int_var(0,total-1,f'sym_first{vertex}');model.add_min_equality(first,incident)
        candidates=[]
        for k,value in enumerate(incident):
            selected=model.new_bool_var(f'sym_selected{vertex}_{k}')
            model.add(value==first).only_enforce_if(selected);model.add(value!=first).only_enforce_if(selected.Not())
            candidate=model.new_int_var(0,2*total-1,f'sym_candidate{vertex}_{k}')
            model.add(candidate==value+total*selected);candidates.append(candidate)
        second=model.new_int_var(0,total-1,f'sym_second{vertex}');model.add_min_equality(second,candidates)
        ranks.append(total*first+second)
    for i in range(1,n-1):
        model.add(ranks[i]<ranks[i+1]).only_enforce_if(used[heads.index((i,i+1))].Not())
    return ranks
