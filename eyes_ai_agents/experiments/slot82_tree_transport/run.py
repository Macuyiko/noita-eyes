from collections import defaultdict
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIE = ROOT/"experiments/finite_permutation_state/run.py"
sys.path.insert(0,str(TIE.parent))
from run import ties


def build(rows):
    edges = {}
    parent = [-1]
    labels = [-1]
    positions = {}
    for name,row in rows.items():
        p = 0
        for i in range(1,len(row)):
            eye = row[i]
            if (p,eye) not in edges:
                edges[p,eye] = len(parent)
                parent.append(p)
                labels.append(eye)
            p = edges[p,eye]
            positions[name,i]=p
    return parent,labels,positions


def ancestor(parent,node,limit):
    a = parent[node]
    result = {}
    for d in range(limit+1):
        if a<0:
            break
        result[a]=d
        a=parent[a]
    return result


def observations(parent,labels):
    ancestors = [None]+[ancestor(parent,i,6) for i in range(1,len(parent))]
    pairs = []
    for i,j in combinations(range(1,len(parent)),2):
        equal = labels[i]==labels[j]
        a,b = ancestors[i],ancestors[j]
        meet = next((x for x in a if x in b),None)
        if meet is None:
            continue
        di,dj = a[meet],b[meet]
        if equal and di+dj<=6 or not equal and di+dj<=4 and (di*dj>0 or di==dj==0):
            pairs.append((i,j,meet,equal))
    return pairs


def inverse(p,r):
    d = (p-r)%83
    return (r+(1 if d==43 else d-1 if 3<=d<=42 else d-2))%83


def solve(rows,groups,fixed=None):
    parent,labels,cells = build(rows)
    obs = observations(parent,labels)
    model = cp_model.CpModel()
    sites = [model.new_bool_var(f"site{i}") for i in range(83)]
    for i in range(83):
        model.add(sum(sites[(i+j)%83] for j in range(4))<=1)
    read = {}
    def get(i):
        if i not in read:
            r = read[i] = model.new_int_var(0,82,f"r{i}")
            model.add_element(r,sites,1)
            if fixed:
                model.add(r==fixed[i])
        return read[i]
    origin = {}
    def step(p,r):
        relative = model.new_int_var(0,82,"relative")
        wrap = model.new_bool_var("wrap")
        model.add(relative==p-r+83*wrap)
        flags = [model.new_bool_var(f"case{i}") for i in range(3)]
        model.add_exactly_one(flags)
        model.add(relative==43).only_enforce_if(flags[0])
        model.add_linear_constraint(relative,3,42).only_enforce_if(flags[1])
        model.add_linear_expression_in_domain(relative,
            cp_model.Domain.from_intervals([(0,2),(44,82)])).only_enforce_if(flags[2])
        before = model.new_int_var(0,82,"before")
        rolls = model.new_int_var(0,1,"rolls")
        model.add(before==p-42*flags[0]-flags[1]-2*flags[2]+83*rolls)
        return before
    def at(node,target):
        p=parent[node]
        value=get(node)
        while p!=target:
            key=node,p
            if key not in origin:
                origin[key]=step(value,get(p))
            value=origin[key]
            p=parent[p]
        return value
    for i,j,k,equal in obs:
        a,b=at(i,k),at(j,k)
        model.add(a==b if equal else a!=b)
    for group in groups:
        nodes={cells[cell] for cell in group}
        for i in sorted(nodes)[1:]:
            model.add(get(i)==get(min(nodes)))
    if not fixed:
        model.add(get(min(read))==0)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=12
    solver.parameters.num_search_workers=1
    status=solver.solve(model)
    result=dict(status=solver.status_name(status),seconds=solver.wall_time,
                equal=sum(x[-1] for x in obs),unequal=sum(not x[-1] for x in obs),
                reads=len(read),tracks=len(origin))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result["sites"] = {i:solver.value(r) for i,r in read.items()}
        for i,j,k,equal in obs:
            vals=[]
            for a in (i,j):
                p=parent[a]
                x=result["sites"][a]
                while p!=k:
                    x=inverse(x,result["sites"][p])
                    p=parent[p]
                vals.append(x)
            assert (vals[0]==vals[1])==equal
    return result


def plant():
    rng=Random(552)
    active=[0,4,9,14,25,38,52,65,77]
    key=rng.sample(range(83),83)
    rows,seq={},{}
    stem=[rng.choice(active) for _ in range(5)]
    for i in range(3):
        name=f"P{i}"
        seq[name]=stem+[active[i]]+[rng.choice(active) for _ in range(22)]
        left,right=key.copy(),list(range(83))
        row=[-1]
        for r in seq[name]:
            p=right.index(r)
            row.append(left[p])
            left=left[p:]+left[:p]
            left.insert(41,left.pop(1))
            right=right[p+1:]+right[:p+1]
            right.append(right.pop(2))
        rows[name]=row
    _,_,mapping=build(rows)
    fixed={}
    for (name,t),node in mapping.items():
        assert fixed.setdefault(node,seq[name][t-1])==seq[name][t-1]
    return rows,fixed


source=ROOT/"data/corpus.json"
relations=ROOT/"experiments/marker_policy_dependence/result.json"
rows=json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
windows=json.loads(relations.read_bytes())["maximal"]
synthetic,fixed=plant()
gate=solve(synthetic,[],fixed)
assert "sites" in gate,gate
results={}
for name,groups in [("none",[])]+[(f"{gap}_{trim}",ties(windows,gap,trim))
                               for gap,trim in product((11,12),(0,1))]:
    result=solve(rows,groups)
    results[name]=result
    print(name,{k:v for k,v in result.items() if k!="sites"},flush=True)
paths=(source,relations,TIE,HERE/"PLAN.md",Path(__file__))
hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
    control=gate),indent=2)+"\n")
