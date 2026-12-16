import fixed_core
from fixed_core import HERE,ROOT,Circuit,sha,digest,verify_clauses,write,decode_model
from origin_rule import derive


def build(rows,param):
    p,d,s,k=param;assert 1<=k<=p
    c,schema=fixed_core.build(rows,param)
    schema.update(base_variables=c.n,base_operations=len(c.ops),base_clauses=len(c.clauses))
    matrix=[[c.var()for _ in range(p)]for _ in range(p)]
    for card,row in enumerate(matrix):
        for q,v in enumerate(row):
            bits=schema['root'][q];c.clause(v,*[-x if card>>bit&1 else x for bit,x in enumerate(bits)])
            for bit,x in enumerate(bits):c.clause(-v,x if card>>bit&1 else -x)
        c.exactly_one(row)
    for q in range(p):c.exactly_one([matrix[card][q]for card in range(p)])
    for e,(parent,card,child)in enumerate(schema['edges']):
        if parent:continue
        for h,v in enumerate(schema['heads'][e]):
            c.clause(-v,matrix[card][h]);c.clause(v,-matrix[card][h])
    proof=derive(rows);added=0
    for rule in proof['rules']:
        a,b,t,u=rule['left'],rule['right'],rule['left_raw'],rule['right_raw']
        A=schema['heads'][schema['paths'][a][t]];B=schema['heads'][schema['paths'][b][u]]
        assert len(A)==len(B)==k
        for h,x in enumerate(A):
            right=(h+(u-t)*s)%p
            if right<k:c.clause(-x,-B[right]);added+=1
    schema.update(root_matrix=matrix,origin_proof=proof,origin_clauses=added,variables=c.n,
        clauses=len(c.clauses),operations=c.ops,read_domain='fixed_front_window',gauge=None,
        framing='ordinary_first_input_included',root_channel='card_position_bijection')
    return c,schema


def values(schema,key,inputs):
    old=dict(schema,variables=schema['base_variables'],operations=schema['operations'][:schema['base_operations']])
    previous=fixed_core.values(old,key,inputs);out=bytearray(schema['variables']+1);out[:len(previous)]=previous
    for card,row in enumerate(schema['root_matrix']):
        for q,v in enumerate(row):out[v]=key[q]==card
    for kind,y,*args in schema['operations'][schema['base_operations']:]:
        if kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        else:raise ValueError(kind)
    return out
