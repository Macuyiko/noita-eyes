"""Literal known-source feasibility check; no solver or recovery hints."""
import hashlib
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P=load(ROOT/'experiments/naugam_trie_recovery/run.py','folded_encoder')
A=load(ROOT/'experiments/naugam_trie_recovery/audit.py','independent_literal_states')

def main():
    src=json.loads((HERE/'source.json').read_bytes()); rows=[src['rows'][p] for p in P.TRAIN]
    local={p:i for i,p in enumerate(P.TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in P.WORDS]
    model,_,_,tr,dom,profile=P.build(rows,(83,33,8,41),words); assert model is not None and not len(model.proto.solution_hint.vars)
    decoded,known=A.decode(rows,src['key'],(83,33,8,41),True); assert decoded is not None
    assert all(known[v][c] in allowed for (v,c),allowed in dom.items())
    values=[]
    for variable in model.proto.variables:
        name=variable.name
        if name.startswith('initial'): value=src['key'].index(int(name[7:]))
        elif name.startswith('pos'):
            v,c=map(int,name[3:].split('_')); value=known[v][c]
        elif name.startswith('partner') or name.startswith('head'):
            prefix=re.match('[a-z]+',name).group(); w=int(name[len(prefix):]); v,c=tr['edge'][w]
            a=known[v][c]; value=(a+33)%83 if prefix=='partner' else (a+tr['depth'][v]*8)%83
        elif name.startswith('touch'):
            w,c=map(int,name[5:].split('_')); v,eye=tr['edge'][w]; value=int(known[v][c]==(known[v][eye]+33)%83)
        else: raise AssertionError(name)
        assert any(variable.domain[j]<=value<=variable.domain[j+1] for j in range(0,len(variable.domain),2)),name
        values.append(value)
    def expr(e): return e.offset+sum(c*values[v] for v,c in zip(e.vars,e.coeffs))
    def literal(v): return values[v] if v>=0 else 1-values[-v-1]
    counts=Counter(); inactive=0
    for constraint in model.proto.constraints:
        if not all(literal(v) for v in constraint.enforcement_literal): inactive+=1; continue
        if constraint.has_linear():
            value=sum(c*values[v] for v,c in zip(constraint.linear.vars,constraint.linear.coeffs)); domain=constraint.linear.domain
            assert any(domain[j]<=value<=domain[j+1] for j in range(0,len(domain),2)); counts['linear']+=1
        elif constraint.has_all_diff():
            row=[expr(e) for e in constraint.all_diff.exprs]; assert len(row)==len(set(row)); counts['all_diff']+=1
        elif constraint.has_table():
            table=constraint.table; target=tuple(expr(e) for e in table.exprs); width=len(target)
            found=any(tuple(table.values[j+i] for i in range(width))==target for j in range(0,len(table.values),width))
            assert found!=table.negated; counts['table']+=1
        else: raise AssertionError(str(constraint))
    frozen=json.loads((HERE/'control.json').read_bytes())['result']; mh=hashlib.sha256(str(model.proto).encode()).hexdigest(); assert mh==frozen['model_sha256']
    report=dict(status='PASS',variables=len(values),constraints_checked=sum(counts.values())+inactive,active_constraint_types=counts,inactive_satisfied=inactive,
                model_sha256=mh,assignment_sha256=P.digest(values),domain_sha256=P.digest([[v,c,sorted(a)] for (v,c),a in sorted(dom.items())]),
                no_solver_invoked=True,truth_not_supplied_to_blind_fit=True,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'assignment_check.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
