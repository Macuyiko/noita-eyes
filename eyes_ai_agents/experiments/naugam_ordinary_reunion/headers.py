"""Vary both ordinary first inputs while preserving the fitted body through raw 37."""
import json
from tail import HERE,ROOT,probe
data=json.loads((ROOT/'data/corpus.json').read_text())['full']
rows=[data[n][:50] for n in ('E1','W1')]
orig=json.loads((HERE/'actual.json').read_text())['inputs']
cases=[]
witness=None
for a in range(41):
    for b in range(41):
        if a==b:
            continue
        words=[[a]+orig[0][1:37],[b]+orig[1][1:37]]
        result=probe(rows,words,37)
        if result is None:
            continue
        cases.append([a,b,result['counts']])
        for mask,key in result['examples'].items():
            if mask and witness is None:
                witness=dict(heads=[a,b],mask=mask,key=key)
(HERE/'headers.json').write_text(json.dumps(dict(cases=cases,witness=witness),indent=2))
print(len(cases),'candidate header pairs;', 'alternative found',witness is not None,flush=True)
