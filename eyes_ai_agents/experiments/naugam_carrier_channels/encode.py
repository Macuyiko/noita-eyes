import math
import prior_core
from prior_core import HERE,ROOT,sha,digest,verify_clauses,write,decode_model

def build(rows,param):
    p,d,s,k=param;assert math.gcd(d,p)==1
    c,z=prior_core.build(rows,param)
    z.update(prior_variables=c.n,prior_clauses=len(c.clauses),prior_operations=len(c.ops))
    carriers=[];cached={};queries=[];w=z['width']
    for panel,row in enumerate(rows):
        seen=[]
        for t,code in enumerate(row):
            if code in seen:break
            key=tuple(sorted(seen))
            if key not in cached:
                mask=[c.var()for _ in range(p)]
                vals=[[c.var()for _ in range(w)]for _ in range(p)]
                for q,v in enumerate(mask):
                    terms=[z['root_matrix'][label][q]for label in key]
                    c.clause(-v,*terms)
                    for term in terms:c.clause(-term,v)
                    for j,y in enumerate(vals[q]):
                        root=z['root'][q][j];following=vals[(q+d)%p][j]
                        # v => y==following; !v => y==root
                        c.clause(-v,-y,following);c.clause(-v,y,-following)
                        c.clause(v,-y,root);c.clause(v,y,-root)
                cached[key]=len(carriers);carriers.append(dict(prior=list(key),seen=mask,values=vals))
            index=cached[key];vals=carriers[index]['values']
            edge=z['paths'][panel][t]
            for h,selector in enumerate(z['heads'][edge]):
                for j,v in enumerate(vals[(h-t*s)%p]):c.clause(-selector,v if code>>j&1 else -v)
            queries.append(dict(panel=panel,raw=t,edge=edge,target=code,carrier=index))
            seen.append(code)
    z.update(carriers=carriers,carrier_queries=queries,variables=c.n,clauses=len(c.clauses),operations=c.ops)
    return c,z

def values(schema,key,inputs):
    old=dict(schema,variables=schema['prior_variables'],clauses=schema['prior_clauses'],
             operations=schema['operations'][:schema['prior_operations']])
    previous=prior_core.values(old,key,inputs);out=bytearray(schema['variables']+1);out[:len(previous)]=previous
    p,d,s,k=schema['parameter']
    for item in schema['carriers']:
        seen=set(item['prior'])
        for q,v in enumerate(item['seen']):out[v]=key[q]in seen
        for q,bits in enumerate(item['values']):
            x=q
            for _ in range(p):
                if key[x]not in seen:break
                x=(x+d)%p
            else:raise AssertionError('unanchored')
            for j,v in enumerate(bits):out[v]=key[x]>>j&1
    return out
