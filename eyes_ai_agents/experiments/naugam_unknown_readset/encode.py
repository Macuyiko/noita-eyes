import json
from pathlib import Path
import core

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
Circuit=core.Circuit
sha=core.sha
digest=core.digest
verify_clauses=core.verify_clauses
decode_model=core.decode_model


def gate(c,kind,a,b):
    y=c.var(); c.ops.append([kind,y,a,b])
    if kind=='and':
        for clause in [(-y,a),(-y,b),(y,-a,-b)]:c.clause(*clause)
    elif kind=='or':
        for clause in [(-a,y),(-b,y),(a,b,-y)]:c.clause(*clause)
    else:raise ValueError(kind)
    return y


def independent_mask(c,p):
    active=[c.var() for _ in range(p)]
    for i in range(p):c.clause(-active[i],-active[(i+1)%p])
    # Exact prefix thresholds; None is false, no fake constants or truth hints.
    bound=p//2; previous={}
    for i,x in enumerate(active):
        current={}
        for j in range(1,min(i+1,bound+1)+1):
            extra=x if j==1 else gate(c,'and',x,previous[j-1])
            current[j]=gate(c,'or',previous[j],extra) if j in previous else extra
        previous=current
    c.clause(-previous[bound+1])
    return active


def build(rows,param):
    p,d,s=param
    assert p>=3 and (d+s)%p==1 and rows and rows[0]
    c,schema=core.build(rows,(p,d,s,p))
    schema['base_variables']=c.n;schema['base_operations']=len(c.ops)
    active=independent_mask(c,p)
    for selectors in schema['heads']:
        for h,v in enumerate(selectors):c.clause(-v,active[h])
    first=schema['paths'][0][0]
    c.clause(schema['heads'][first][0])
    schema.update(active=active,variables=c.n,clauses=len(c.clauses),
                  operations=c.ops,mask_rule='cyclic_independent_delta1',
                  gauge='first_panel_first_input0',free_readset=True)
    return c,schema


def evaluate_extra(ops,out):
    for kind,y,a,b in ops:
        if kind=='and':out[y]=out[a]&out[b]
        elif kind=='or':out[y]=out[a]|out[b]
        else:raise ValueError(kind)


def values(schema,key,inputs):
    base=dict(schema,variables=schema['base_variables'],
              operations=schema['operations'][:schema['base_operations']])
    before=core.values(base,key,inputs)
    out=bytearray(schema['variables']+1);out[:len(before)]=before
    for h in {h for word in inputs for h in word}:out[schema['active'][h]]=1
    evaluate_extra(schema['operations'][schema['base_operations']:],out)
    return out


def write(tag,circuit,schema):
    cnf=HERE/(tag+'.cnf')
    with cnf.open('w',encoding='ascii',newline='\n')as f:
        f.write(f'p cnf {circuit.n} {len(circuit.clauses)}\n')
        for clause in circuit.clauses:f.write(' '.join(map(str,clause))+' 0\n')
    schema['cnf_sha256']=sha(cnf)
    (HERE/(tag+'_schema.json')).write_text(json.dumps(schema,separators=(',',':'))+'\n')
    return cnf
