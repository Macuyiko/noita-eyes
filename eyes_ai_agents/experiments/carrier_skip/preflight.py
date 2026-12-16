import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
inp=json.loads((P/'preflight.input.json').read_text());out=json.loads((P/'preflight.output.json').read_text(encoding='utf-8-sig'))
def reference(values):
    # Breadth-first propagation of complete (initial,state,ordinal-word) tuples.
    live={(s,s,())for s in range(1,127)if 5*s//127==values[0]}
    for previous,target in zip(values,values[1:]):
        nxt=set()
        for initial,state,word in live:
            eligible=0
            while eligible<3:
                state=state*3%127;v=5*state//127
                if v==previous:continue
                eligible+=1
                if v==target:nxt.add((initial,state,word+(eligible,)))
        live=nxt
    return live
for values,answer in zip(inp['cases'],out['tiny']):
    truth=reference(values)
    observed={(w['FirstState'],w['LastState'],tuple(w['Ordinals']))for w in answer['Witnesses']}
    assert observed==truth and answer['Status'] in ['COMPATIBLE_COMPLETE','INCOMPATIBLE_COMPLETE']
    assert answer['Roots']==answer['Upper']-answer['Lower']
for s,n,v in out['arithmetic']:
    hi,lo=divmod(s,127773);expected=16807*lo-2836*hi
    if expected<=0:expected+=2147483647
    assert n==expected and v==int(83*(s*4.656612875e-10))
bins=out['bins'];assert bins[0]==1 and bins[-1]==2147483647
for digit,(lo,hi)in enumerate(zip(bins,bins[1:])):
    assert int(83*(lo*4.656612875e-10))==digit
    assert int(83*((hi-1)*4.656612875e-10))==digit
    if lo>1:assert int(83*((lo-1)*4.656612875e-10))<digit
report=dict(status='PASS',tiny_cases=16,tiny_sat=sum(bool(reference(x))for x in inp['cases']),arithmetic_samples=1000,production_bins=83,
    input_sha256=hashlib.sha256((P/'preflight.input.json').read_bytes()).hexdigest(),
    output_sha256=hashlib.sha256((P/'preflight.output.json').read_bytes()).hexdigest())
(P/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
