import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def encode(text,cap):
    d={(0,):0,(1,):1};w=();out=[]
    for c in text:
        v=w+(c,)
        if v in d:w=v
        else:
            out.append(d[w])
            if len(d)<cap:d[v]=len(d)
            w=(c,)
    if w:out.append(d[w])
    return out

result=json.loads((HERE/'result.json').read_bytes())
cases=[]
for case in result['cases']:
    start=case['start_raw']
    candidates=[dict(name=p['name'],pair=r['pair'],positions=r['positions'],
        first_relative=r['positions'][0]-start,
        K_bound=83-(r['positions'][0]-start)) for p in case['panels'] for r in p['repeated_bigrams']]
    cases.append(dict(start_raw=start,capacity=83,strongest=max(candidates,key=lambda c:c['K_bound'])))
checks=0
for cap in range(3,7):
    for length in range(15):
        for text in itertools.product(range(2),repeat=length):
            code=encode(text,cap);seen={}
            for i,pair in enumerate(zip(code,code[1:])):
                if pair in seen:assert 2+seen[pair]>=cap
                else:seen[pair]=i
            checks+=1
out=dict(hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in
    ['result.json','SATURATION_NOTE.md','saturation.py']},cases=cases,
    binary_finite_cap_texts=checks)
(HERE/'saturation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
