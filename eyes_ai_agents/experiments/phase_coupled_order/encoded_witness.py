"""Direct serialized-constraint checking with GIVEN keys; no native Solve."""
import hashlib,json
from pathlib import Path
import model
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inside(v,domain):return any(domain[i]<=v<=domain[i+1] for i in range(0,len(domain),2))
def expression(e,x):return e.offset+sum(c*x[v] for v,c in zip(e.vars,e.coeffs))
def verify(proto,values):
    assert len(values)==len(proto.variables)
    for v,x in zip(proto.variables,values):assert inside(x,list(v.domain)),v.name
    counts=dict(linear=0,element=0,all_diff=0)
    for c in proto.constraints:
        assert not list(c.enforcement_literal)
        if c.has_linear():assert inside(sum(values[v]*k for v,k in zip(c.linear.vars,c.linear.coeffs)),list(c.linear.domain));counts['linear']+=1
        elif c.has_all_diff():
            vals=[expression(e,values) for e in c.all_diff.exprs];assert len(vals)==len(set(vals));counts['all_diff']+=1
        elif c.has_element():
            z=c.element;i=expression(z.linear_index,values);assert 0<=i<len(z.exprs) and expression(z.exprs[i],values)==expression(z.linear_target,values);counts['element']+=1
        else:raise AssertionError('Unexpected native constraint')
    return counts
def canonical(rows):
    labels=[]
    for row in rows:
        for v in row:
            if v not in labels:labels.append(v)
    labels.extend(v for v in range(83) if v not in labels);return [[labels.index(v) for v in row] for row in rows],labels
def main():
    index=read(OUT/'index.json');records=[];negative=0
    for i in range(4):
        for kind in ['plant','conjugate']:
            name=f'{kind}{i}';folder=OUT/name;data=read(folder/'input.json');source=read(folder/'source.json');rows,labels=canonical(data['rows']);q=source['q'];phase=q[labels[0]];relative=[(q[v]-phase)%83 for v in labels];ring=data['ring'];m,r,h,_,_=model.build(rows,ring);basehash=model.proto_hash(m)
            if name in index['performed']:
                fit=read(folder/'exact/result.json')['fit'];assert basehash==fit['model_base_sha256'];hint=read(folder/'exact/hint.json');model.add_hint(m,r,h,hint['q_canonical']);assert model.proto_hash(m)==fit['model_proto_sha256']
            proto=m.Proto();assert m.Validate()=='';traces=[]
            for row in data['rows']:
                ip=0;op=0;trace=[]
                for raw in row:
                    d=(q[raw]-op)%83 or 83;dest=(ip+d)%114;char=ring[dest];gap=min((dest-j)%114 or 114 for j,v in enumerate(ring) if v==char);assert d<=gap and d<=66;trace.append([ip,d,dest,gap]);ip=dest;op=q[raw]
                traces.append(trace)
            values=[]
            for v in proto.variables:
                key=v.name
                if not key:assert list(v.domain)==[0,0];value=0
                elif key=='phase':value=phase
                elif key.startswith('r_'):value=relative[int(key[2:])]
                elif key.startswith(('d_','outwrap_')):
                    prefix,previous,current=key.split('_');cur=int(current)
                    if previous=='None':movement=(relative[cur]+phase)%83 or 83;wrap=int(relative[cur]+phase>=83)
                    else:old=int(previous);movement=(relative[cur]-relative[old])%83 or 83;wrap=int(relative[cur]<=relative[old])
                    value=movement if prefix=='d' else wrap
                else:
                    prefix,panel,at=key.split('_');before,d,dest,gap=traces[int(panel)][int(at)];value={'p':dest,'gap':gap,'inwrap':int(before+d>=114)}[prefix]
                values.append(value)
            counts=verify(proto,values)
            if not negative:
                for key in ['r_0','phase','gap_0_0']:
                    changed=values.copy();at=next(j for j,v in enumerate(proto.variables) if v.name==key);changed[at]=1 if key=='r_0' else (values[at]+1)%83 if key=='phase' else 0
                    try:verify(proto,changed)
                    except AssertionError:negative+=1
                    else:raise AssertionError('Damaged true-key assignment accepted')
            records.append(dict(case=name,base_proto_sha256=basehash,proto_sha256=model.proto_hash(m),input_sha256=sha(folder/'input.json'),source_sha256=sha(folder/'source.json'),assignment_sha256=digest(values),variables=len(values),constraints=len(proto.constraints),constraint_kinds=counts))
    assert negative==3
    report=dict(status='PASS_GIVEN_KEYS_PHASE_MODEL_CONSTRAINTS_NOT_RECOVERY',records=records,total_variables=sum(r['variables'] for r in records),total_constraints=sum(r['constraints'] for r in records),prefix_cells=8*688,damaged_assignments_rejected=negative,code_sha256=sha(__file__),model_sha256=sha(HERE/'model.py'),scope='Supplied truth satisfies every encoded domain/constraint, including hinted models. Soft hints are not constraints. No native Solve, key injection or recovery rerun.')
    with (OUT/'encoded_witness_audit.json').open('x') as f:json.dump(report,f,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))
if __name__=='__main__':main()
