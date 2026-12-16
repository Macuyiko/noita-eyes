"""Export frozen local builder output for an independent serialized-model audit."""
import gzip,json
from pathlib import Path
import run
p=Path(__file__).resolve().parent
d=json.loads((p/'plant0.json').read_text());m,*_=run.build([r[:2*len(r)//3] for r in d['panels']],83,37)
proto=m.Proto();cs=[]
for c in proto.constraints:
    assert not list(c.enforcement_literal)
    if c.has_bool_or():cs.append(['or',list(c.bool_or.literals)])
    elif c.has_exactly_one():cs.append(['one',list(c.exactly_one.literals)])
    elif c.has_linear():cs.append(['linear',list(c.linear.vars),list(c.linear.coeffs),list(c.linear.domain)])
    else:raise AssertionError(str(c))
obj={'builder_sha256':run.sha(p/'run.py'),'model_sha256':run.hashlib.sha256(str(proto).encode()).hexdigest(),
     'variables':[[v.name,list(v.domain)] for v in proto.variables],'constraints':cs,
     'objective':{'vars':list(proto.objective.vars),'coeffs':list(proto.objective.coeffs),'offset':proto.objective.offset,'scaling_factor':proto.objective.scaling_factor}}
with gzip.open(p/'plant0_model.json.gz','wt',encoding='utf8') as f:json.dump(obj,f,separators=(',',':'))
print(len(cs),'constraints exported')
