"""Compare equal-count root hints under the same 5000-node direct recovery budget."""
import json
import random
from direct import HERE, ROOT, recover
meta = json.loads((ROOT/'experiments/naugam_binary_cnf/control_meta.json').read_text())
src = json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text())
# Weight a card once per panel at its first appearance; early appearances carry most weight.
scores = {c:sum(1/(1+r.index(c)) for r in meta['rows'] if c in r) for c in range(83)}
random_order = list(range(83))
random.Random(1006).shuffle(random_order)
orders = {'early':sorted(scores,key=lambda c:(scores[c],c)), 'random':random_order}
output = {}
for name,order in orders.items():
    results = {}
    for missing in (12,16,20,24,32,64):
        fixed = {c:src['key'].index(c) for c in order[missing:]}
        res = recover(meta['rows'],meta['words'],fixed,5000)
        results[missing] = dict(nodes=res['nodes'], exhausted=res['exhaustive'], count=len(res['keys']), exact=src['key'] in res['keys'])
    output[name] = dict(order=order,results=results)
    print(name,results,flush=True)
(HERE/'placement.json').write_text(json.dumps(output,indent=2))
