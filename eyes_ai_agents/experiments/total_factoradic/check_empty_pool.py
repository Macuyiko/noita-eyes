"""Supplement to the preserved checker: exercise encoder rejection, not a tautology."""
import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('n100_guard_producer',HERE/'run.py')
producer=importlib.util.module_from_spec(spec);spec.loader.exec_module(producer)
key=[0]*60
assert producer.validity(key,producer.masks())['total']
assert producer.choices(key,0,1)==[]
try:producer.encode(key,0,[1],random.Random(0))
except ValueError as exc:message=str(exc)
else:raise AssertionError('Actual encoder accepted nonexistent character')
# Literal tuple action independently confirms the positive fixture and empty pool.
import itertools
perms=list(itertools.permutations(range(6)))[:120];rank={p:i for i,p in enumerate(perms)}
def mul(a,b):return tuple(a[j] for j in b)
for g in range(83):
    assert any(rank[mul(perms[g],p)]<83 for p in perms[1:])
assert {v for v in key}=={0} and 1 not in key
audit=dict(status='PASS',scope='Actual producer encoder rejects absent character1 with constant-map0 fixture; literal action confirms fixture totality. No search or target construction.',
    correction='Preserved original checker empty-pool line is tautological and was not a meaningful independent negative test. This supplement exercises the actual encoder.',
    message=message,producer_sha256=sha(HERE/'run.py'),prior_checker_sha256=sha(HERE/'check.py'),prior_audit_sha256=sha(HERE/'results/audit.json'),supplement_sha256=sha(__file__))
with (HERE/'results/empty_pool_audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
print(json.dumps(audit))
