"""Validate supplied true-key assignments against every serialized constraint.

The frozen constructor is used only to regenerate/hash its actual native proto;
the assignment and constraint interpreter are independent of cipher producer code.
No native Solve, key hint, recovery retry, or suffix selection occurs here.
"""
import hashlib,json,re,time
from pathlib import Path
import model
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inside(value,domain):return any(domain[j]<=value<=domain[j+1] for j in range(0,len(domain),2))
def expression(e,values):return e.offset+sum(c*values[v] for v,c in zip(e.vars,e.coeffs))
def validate(proto,values):
    assert len(values)==len(proto.variables)
    for var,value in zip(proto.variables,values):assert inside(value,list(var.domain)),var.name
    counts=dict(linear=0,element=0,all_diff=0)
    for c in proto.constraints:
        assert not list(c.enforcement_literal)
        if c.has_linear():assert inside(sum(values[v]*k for v,k in zip(c.linear.vars,c.linear.coeffs)),list(c.linear.domain));counts['linear']+=1
        elif c.has_all_diff():
            positions=[expression(e,values) for e in c.all_diff.exprs];assert len(positions)==len(set(positions));counts['all_diff']+=1
        elif c.has_element():
            z=c.element;index=expression(z.linear_index,values);assert 0<=index<len(z.exprs);assert expression(z.exprs[index],values)==expression(z.linear_target,values);counts['element']+=1
        else:raise AssertionError('Unexpected constraint type')
    return counts
def main():
    started=time.monotonic();index=read(OUT/'index.json');records=[];negatives=0;sumvars=0;sumcons=0
    for i in range(4):
        for kind in ['plant','conjugate']:
            name=f'{kind}{i}';folder=OUT/name;source=read(folder/'source.json');data=read(folder/'input.json');canon=read(folder/'canonical.json');ring=data['ring'];trueq=source['q'];rows=canon['rows'];labels=canon['label_order'];m,_,_,_=model.build(rows,ring);proto=m.Proto();assert m.Validate()==''
            if name in index['performed']:assert model.proto_hash(m)==read(folder/'result.json')['fit']['model_proto_sha256']
            # Build an independent exact physical trace from the actual raw data
            # and the supplied true output permutation, not saved source traces.
            traces=[]
            for row in data['rows']:
                oldout=0;oldin=0;trace=[]
                for raw in row:
                    d=(trueq[raw]-oldout)%83 or 83;dest=(oldin+d)%114;char=ring[dest];previous_occ=[p for p,v in enumerate(ring) if v==char];gap=min((dest-p)%114 or 114 for p in previous_occ)
                    assert d<=gap and d<=66;trace.append((oldin,d,dest,gap));oldin=dest;oldout=trueq[raw]
                traces.append(trace)
            values=[]
            for v in proto.variables:
                namevar=v.name
                if not namevar:assert list(v.domain)==[0,0];value=0
                elif namevar.startswith('q_'):value=trueq[labels[int(namevar[2:])]]
                elif namevar.startswith(('d_','outwrap_')):
                    prefix,previous,current=namevar.split('_');op=0 if previous=='None' else trueq[labels[int(previous)]];np=trueq[labels[int(current)]];value=((np-op)%83 or 83) if prefix=='d' else int(np<=op)
                else:
                    prefix,panel,at=namevar.split('_');before,d,dest,gap=traces[int(panel)][int(at)];value={'p':dest,'gap':gap,'inwrap':int(before+d>=114)}[prefix]
                values.append(value)
            counts=validate(proto,values);sumvars+=len(values);sumcons+=len(proto.constraints)
            if not negatives:
                for key in ['q_0','p_0_0','gap_0_0']:
                    changed=values.copy();at=next(j for j,v in enumerate(proto.variables) if v.name==key);changed[at]=values[next(j for j,v in enumerate(proto.variables) if v.name=='q_1')] if key=='q_0' else 0 if key.startswith('gap') else (values[at]+1)%114
                    try:validate(proto,changed)
                    except AssertionError:negatives+=1
                    else:raise AssertionError('Damaged encoded witness accepted')
            records.append(dict(case=name,proto_sha256=model.proto_hash(m),input_sha256=sha(folder/'input.json'),source_sha256=sha(folder/'source.json'),witness_values_sha256=digest(values),variables=len(values),constraints=len(proto.constraints),constraint_kinds=counts))
    assert negatives==3
    result=dict(status='PASS_ALL_GIVEN_KEY_ENCODED_WITNESSES_NOT_RECOVERY',records=records,total_variables=sumvars,total_constraints=sumcons,prefix_cells=8*688,damaged_assignments_rejected=negatives,code_sha256=sha(__file__),frozen_model_sha256=sha(HERE/'model.py'),seconds=time.monotonic()-started,scope='No native Solve. Supplied true keys satisfy every actual encoded constraint, including two recovery-timeout inputs; not recovered keys or uniqueness/optimality proof.')
    with (OUT/'encoded_witness_audit.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':main()
