import collections
import fixed_core
from fixed_core import HERE,ROOT,sha,digest,verify_clauses,write,decode_model

def groups(rows):
    second=collections.defaultdict(list)
    for panel,row in enumerate(rows):
        if len(row)>=2:second[row[1]].append(panel)
    result=[]
    for output,panels in sorted(second.items()):
        if len(panels)<2 or len({rows[i][0]for i in panels})!=len(panels):continue
        thirds=collections.defaultdict(list)
        for i in panels:
            if len(rows[i])>=3:thirds[rows[i][2]].append(i)
        majority=[]
        for code,subset in sorted(thirds.items()):
            if len(subset)>=3 and code!=output and code not in {rows[i][0]for i in subset}:majority.append(subset)
        result.append(dict(panels=panels,majorities=majority))
    return result

def majority(c,heads,p,d):
    k=len(heads[0]);main=[c.var()for _ in range(k)];exceptions=[c.var()for _ in heads]
    c.exactly_one(main)
    for i,a in enumerate(exceptions):
        for b in exceptions[i+1:]:c.clause(-a,-b)
    for vector,e in zip(heads,exceptions):
        for h,m in enumerate(main):
            c.clause(-m,e,vector[h]);c.clause(-m,-e,-vector[h])
            allowed=sorted({(h-d)%p,(h-2*d)%p}-{h})
            c.clause(-m,-e,*[vector[q]for q in allowed if q<k])
    return dict(main=main,exceptions=exceptions)

def build(rows,param):
    p,d,s,k=param;delta=(d+s)%p;assert k<=delta<=p-k
    c,z=fixed_core.build(rows,param);z.update(base_variables=c.n,base_clauses=len(c.clauses),base_operations=len(c.ops))
    derived=groups(rows);channels=[];equalities=0
    for group in derived:
        panels=group['panels'];a=z['heads'][z['paths'][panels[0]][1]]
        for panel in panels[1:]:
            b=z['heads'][z['paths'][panel][1]]
            for x,y in zip(a,b):c.clause(-x,y);c.clause(x,-y);equalities+=2
        for subset in group['majorities']:
            heads=[z['heads'][z['paths'][i][2]]for i in subset]
            channels.append(dict(panels=subset,**majority(c,heads,p,d)))
    z.update(opening_groups=derived,majority_channels=channels,equality_clauses=equalities,
             variables=c.n,clauses=len(c.clauses),operations=c.ops)
    return c,z

def values(z,key,words):
    old=dict(z,variables=z['base_variables'],operations=z['operations'][:z['base_operations']])
    previous=fixed_core.values(old,key,words);out=bytearray(z['variables']+1);out[:len(previous)]=previous
    for channel in z['majority_channels']:
        chosen=[words[i][2]for i in channel['panels']];main=collections.Counter(chosen).most_common(1)[0][0]
        assert sum(h!=main for h in chosen)<=1
        out[channel['main'][main]]=1
        for e,h in zip(channel['exceptions'],chosen):out[e]=h!=main
    for kind,y,*args in z['operations'][z['base_operations']:]:
        if kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        else:raise ValueError(kind)
    return out
