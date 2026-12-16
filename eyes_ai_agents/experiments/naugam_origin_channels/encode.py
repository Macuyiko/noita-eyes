import fresh_basis
from fresh_basis import HERE,ROOT,Circuit,sha,digest,values,verify_clauses,write,decode_model
from origin_rule import derive


def build(rows,param):
    c,schema=fresh_basis.build(rows,param);p,d,s=param
    schema.update(origin_base_variables=c.n,origin_base_operations=len(c.ops),origin_base_clauses=len(c.clauses))
    existing={(r['left'],r['right'],r['raw_position'],r['raw_position'])for r in schema['fresh_proof']['inequalities']}
    proof=derive(rows);allcoords={(r['left'],r['right'],r['left_raw'],r['right_raw'])for r in proof['rules']}
    assert existing<=allcoords
    added=[]
    for rule in proof['rules']:
        a,b,t,u=rule['left'],rule['right'],rule['left_raw'],rule['right_raw']
        if(a,b,t,u)in existing:continue
        A=schema['heads'][schema['paths'][a][t]];B=schema['heads'][schema['paths'][b][u]]
        offset=(u-t)*s%p
        for h,x in enumerate(A):c.clause(-x,-B[(h+offset)%p])
        added.append([a,b,t,u])
    schema.update(origin_proof=proof,origin_added_coordinates=added,variables=c.n,clauses=len(c.clauses),
                  operations=c.ops,origin_channel='disjoint_unseen_stationary_origins_for_individually_unique_prefixes')
    return c,schema
