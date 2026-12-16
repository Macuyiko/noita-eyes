"""Independent exact catalogue and threshold-DAG verification, no native import."""
from functools import lru_cache
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent

def determinant(a):
    if not a:return 1
    if len(a)==1:return a[0][0]
    return sum((-1)**j*a[0][j]*determinant([row[:j]+row[j+1:] for row in a[1:]]) for j in range(len(a)))

def catalogue_check(catalogue):
    checked=0
    for n in range(1,6):
        pairs=list(itertools.combinations(range(n),2));bad=[]
        for mask in range(1<<len(pairs)):
            a=[[2*int(i==j) for j in range(n)] for i in range(n)]
            for j,(x,y) in enumerate(pairs):a[x][y]=a[y][x]=(mask>>j)&1
            ok=all(determinant([[a[i][j] for j in subset] for i in subset])>=0 for size in range(1,n+1) for subset in itertools.combinations(range(n),size))
            if not ok:bad.append(mask)
            checked+=1
        assert bad==catalogue[str(n)]
    return checked

def verify_threshold(record,node_iterator,units,next_var,node_offset,emit):
    guard=record['guard'];reduced_guard=(1 if units[abs(guard)]==(guard>0) else -1) if abs(guard) in units else guard
    assert reduced_guard==record['reduced_guard'] and reduced_guard!=-1
    offset=0;coefficients={}
    for literal,coefficient in record['terms']:
        var=abs(literal)
        if literal<0:offset+=coefficient;coefficient=-coefficient
        coefficients[var]=coefficients.get(var,0)+coefficient
    weighted=[];used={}
    for var,coefficient in sorted(coefficients.items()):
        if not coefficient:continue
        if var in units:offset+=coefficient*int(units[var]);used[var]=units[var];continue
        if coefficient<0:offset+=coefficient;weighted.append([-var,-coefficient])
        else:weighted.append([var,coefficient])
    divisor=math.gcd(*(w for lit,w in weighted)) if weighted else 1
    target=math.ceil((record['bound']-offset)/divisor)
    weighted=[[lit,w//divisor] for lit,w in weighted];weighted.sort(key=lambda t:(-t[1],t[0]))
    assert (record['offset'],record['divisor'],record['target'],record['normalized'])==(offset,divisor,target,weighted)
    assert {int(k):v for k,v in record['used_units'].items()}==used
    assert record['first_node']==node_offset
    suffix=[sum(w for lit,w in weighted[i:]) for i in range(len(weighted)+1)];nodes=[]
    @lru_cache(None)
    def resolve(i,remaining):
        nonlocal next_var
        if remaining<=0:return 1
        if remaining>suffix[i]:return -1
        lit,weight=weighted[i];low=resolve(i+1,remaining);high=resolve(i+1,remaining-weight)
        if low==high:return low
        if low==-1 and high==1:return lit
        if low==1 and high==-1:return -lit
        next_var+=1;node=next(node_iterator)
        assert node==[next_var,lit,low,high,i,remaining]
        nodes.append(node);emit([-next_var,-lit,high]);emit([-next_var,lit,low]);return next_var
    root=resolve(0,target);assert root==record['root']
    emit([root] if reduced_guard==1 else [-reduced_guard,root])
    assert record['last_node']==node_offset+len(nodes)
    return next_var,nodes

def extension(variables,assignment,nodes):
    values={1:True};values.update(dict(zip(variables,assignment)))
    def truth(lit):return values[abs(lit)]==(lit>0)
    for z,lit,low,high,i,remaining in nodes:values[z]=truth(high if truth(lit) else low)
    return values

def run():
    catalogue=json.loads((HERE/'catalogue.json').read_bytes());count=catalogue_check(catalogue)
    tests=json.loads((HERE/'encoding_tests.json').read_bytes());assert tests['status']=='PASS' and tests['incremental_answers']==[True,False]
    total=0
    for c in tests['cases']:
        vars=c['variables']+[c['guard']];expected=[[1]]+[[v,-v] for v in vars];units={1:True}
        def emit(clause):
            expected.append(clause)
            if len(clause)==1:units.setdefault(abs(clause[0]),clause[0]>0)
        assert len(c['pb'])==1
        nextvar,nodes=verify_threshold(c['pb'][0],iter(c['nodes']),units,vars[-1],0,emit)
        assert nodes==c['nodes'] and expected==c['clauses']
        for index,assignment in enumerate(itertools.product((False,True),repeat=len(vars))):
            values=extension(vars,assignment,nodes)
            actual=all(any(values[abs(lit)]==(lit>0) for lit in clause) for clause in c['clauses'])
            specified=not values[c['guard']] or sum(weight*int(values[abs(lit)]==(lit>0)) for lit,weight in c['terms'])>=c['bound']
            assert actual==specified==c['answers'][index];total+=1
    assert len(tests['cases'])==16
    return dict(status='PASS',catalogue_graphs=count,bdd_cases=16,bdd_assignments=total,incremental_answers=tests['incremental_answers'])

if __name__=='__main__':print(json.dumps(run()),flush=True)
