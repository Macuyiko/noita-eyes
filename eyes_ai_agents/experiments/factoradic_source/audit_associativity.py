"""Supplement: both associations through independent literal composition."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('n97_literal_checker',HERE/'check.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
count=0
for a,b,c in itertools.product(list(itertools.permutations(range(4))),repeat=3):
    assert C.product(C.product(a,b),c)==C.product(a,C.product(b,c));count+=1
assert count==13824
result=dict(status='PASS',triples=count,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256((HERE/'check.py').read_bytes()).hexdigest(),
    scope='Proper two-association literal-function check. Original checkerS4loop used a weaker direct-vs-single-nesting identity; producerpreflight already checked both table associations. Neither finite corpus count nor gate is changed.')
with (HERE/'results/associativity_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps(result))
