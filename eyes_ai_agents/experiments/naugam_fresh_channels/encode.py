import root_basis
from root_basis import HERE,ROOT,Circuit,sha,digest,values,verify_clauses,write,decode_model
from fresh_rule import extract


def build(rows,param):
    c,schema=root_basis.build(rows,param)
    schema.update(fresh_base_variables=c.n,fresh_base_operations=len(c.ops),fresh_base_clauses=len(c.clauses))
    proof=extract(rows,[str(i)for i in range(len(rows))])
    for rule in proof['inequalities']:
        a,b,t=rule['left'],rule['right'],rule['raw_position']
        left=schema['heads'][schema['paths'][a][t]];right=schema['heads'][schema['paths'][b][t]]
        assert schema['rows'][a][t]!=schema['rows'][b][t]
        assert len(left)==len(right)==param[0]
        for x,y in zip(left,right):c.clause(-x,-y)
    schema.update(fresh_proof=proof,variables=c.n,clauses=len(c.clauses),operations=c.ops,
                  fresh_channel='different_outputs_before_first_pairwise_reuse_imply_different_heads')
    return c,schema
