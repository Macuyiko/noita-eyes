import baseline
from baseline import HERE,ROOT,Circuit,sha,digest,verify_clauses,write,decode_model


def build(rows,param):
    c,schema=baseline.build(rows,param);p=param[0]
    schema.update(root_base_variables=c.n,root_base_operations=len(c.ops),root_base_clauses=len(c.clauses))
    matrix=[[c.var()for _ in range(p)]for _ in range(p)]
    for card,row in enumerate(matrix):
        for q,selector in enumerate(row):
            bits=schema['root'][q]
            mismatch=[-v if card>>bit&1 else v for bit,v in enumerate(bits)]
            c.clause(selector,*mismatch)
            for bit,v in enumerate(bits):c.clause(-selector,v if card>>bit&1 else -v)
        c.exactly_one(row)
    for q in range(p):c.exactly_one([matrix[card][q]for card in range(p)])
    links=0
    for e,(parent,card,child)in enumerate(schema['edges']):
        if parent:continue
        for h,selector in enumerate(schema['heads'][e]):
            c.clause(-selector,matrix[card][h]);c.clause(selector,-matrix[card][h]);links+=2
    schema.update(root_matrix=matrix,root_edge_link_clauses=links,variables=c.n,
                  clauses=len(c.clauses),operations=c.ops,root_channel='card_position_bijection')
    return c,schema


def values(schema,key,inputs):
    old=dict(schema,variables=schema['root_base_variables'],
             operations=schema['operations'][:schema['root_base_operations']])
    previous=baseline.values(old,key,inputs)
    out=bytearray(schema['variables']+1);out[:len(previous)]=previous
    for card,row in enumerate(schema['root_matrix']):
        for q,v in enumerate(row):out[v]=key[q]==card
    for kind,y,*args in schema['operations'][schema['root_base_operations']:]:
        if kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        else:raise ValueError(kind)
    return out
