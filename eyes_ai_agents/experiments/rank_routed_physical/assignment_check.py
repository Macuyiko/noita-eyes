"""Check a complete known-source model assignment without invoking a solver.

This is an encoding diagnostic. Truth is used here only and is never passed
to the concurrently frozen blind feasibility run.
"""
import hashlib
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('physical_encoder',HERE/'run.py'); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

def main():
    src=json.loads((HERE/'source.json').read_bytes()); model,*_=P.build(src['rows'],83,37,P.WORDS)
    # Match fit()'s serialized empty hint field. The binding materializes this
    # optional field when read, although it still contains zero hints.
    assert not len(model.proto.solution_hint.vars)
    gauge=src['truth'][0]; values=[None]*len(model.proto.variables)
    codes=[[83*(b^gauge)+r for b,r in ops] for ops in src['inputs']]
    palette=set(v for rr in codes for v in rr)
    for v in range(166):
        if len(palette)>=37: break
        palette.add(v)
    palette=sorted(palette); posts={}; cursor=83
    for p,row in enumerate(src['rows']):
        for t in range(len(row)): posts[p,t]=src['truth'][cursor]^gauge; cursor+=1
    for j,var in enumerate(model.proto.variables):
        name=var.name
        if name.startswith('initial'): value=src['truth'][int(name[7:])]^gauge
        elif name.startswith('post'): value=posts[tuple(map(int,name[4:].split('_')))]
        elif name.startswith('palette'): value=palette[int(name[7:])]
        elif name.startswith('rank') or name.startswith('parity') or name.startswith('code') or name.startswith('input'):
            prefix=re.match('[a-z]+',name).group(); p,t=map(int,name[len(prefix):].split('_')); b,r=src['inputs'][p][t]
            value={'rank':r,'parity':r%2,'code':codes[p][t],'input':palette.index(codes[p][t])}[prefix]
        elif name.startswith('equal'): continue
        else:
            assert len(var.domain)==2 and var.domain[0]==var.domain[1],name
            value=var.domain[0]
        values[j]=value
    for j,var in enumerate(model.proto.variables):
        if var.name.startswith('equal'):
            a,b=map(int,var.name[5:].split('_')); assert values[a] is not None and values[b] is not None
            values[j]=int(values[a]==values[b])
    assert all(v is not None for v in values)
    for value,var in zip(values,model.proto.variables):
        assert any(var.domain[j]<=value<=var.domain[j+1] for j in range(0,len(var.domain),2))
    def expr(e): return e.offset+sum(c*values[v] for v,c in zip(e.vars,e.coeffs))
    def literal(v): return values[v] if v>=0 else 1-values[-v-1]
    counts=Counter()
    for c in model.proto.constraints:
        assert not len(c.enforcement_literal)
        if c.has_linear():
            value=sum(v*values[j] for j,v in zip(c.linear.vars,c.linear.coeffs)); domain=c.linear.domain
            assert any(domain[j]<=value<=domain[j+1] for j in range(0,len(domain),2)); counts['linear']+=1
        elif c.has_bool_xor(): assert sum(literal(v) for v in c.bool_xor.literals)%2==1; counts['bool_xor']+=1
        elif c.has_int_mod(): assert expr(c.int_mod.target)==expr(c.int_mod.exprs[0])%expr(c.int_mod.exprs[1]); counts['int_mod']+=1
        elif c.has_element():
            index=expr(c.element.linear_index); assert 0<=index<len(c.element.exprs)
            assert expr(c.element.linear_target)==expr(c.element.exprs[index]); counts['element']+=1
        else: raise AssertionError(str(c))
    model_hash=hashlib.sha256(str(model.proto).encode()).hexdigest()
    frozen=json.loads((HERE/'control.json').read_bytes())['result']; assert model_hash==frozen['model_sha256']
    report=dict(status='PASS',variables=len(values),constraints=sum(counts.values()),constraint_types=counts,
                planted_support=len({v for rr in codes for v in rr}),bank_name_gauge=gauge,
                model_sha256=model_hash,matches_blind_model=True,assignment_sha256=P.digest(values),
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),no_solver_invoked=True,
                truth_not_supplied_to_blind_run=True)
    (HERE/'assignment_check.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
