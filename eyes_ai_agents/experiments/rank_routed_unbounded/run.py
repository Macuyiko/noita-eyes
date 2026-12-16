import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
ENCODER=ROOT/'experiments/rank_routed_physical/run.py'
spec=importlib.util.spec_from_file_location('frozen_physical_rank',ENCODER); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

def preflight():
    old=json.loads((ROOT/'experiments/rank_routed_physical/preflight.json').read_bytes())['cases']
    cases=[dict(n=c['n'],rows=c['rows'],words=c['words']) for c in old if c['cap']==4]
    for n in (3,4): cases.append(dict(n=n,rows=[[0,0,0,0],[0,0,1,0]],words=[(0,0,1,0,4)]))
    out=[]
    for c in cases:
        cap=2*c['n']; expected=P.oracle(c['rows'],c['n'],cap,c['words']); r=P.fit(c['rows'],c['n'],cap,c['words'],10)
        assert r['status'] not in ('UNKNOWN','MODEL_INVALID') and ('keys' in r)==expected
        if 'keys' in r: assert r['palette']==list(range(cap))
        out.append(dict(**c,cap=cap,expected=expected,result=r))
    assert sum(c['expected'] for c in out)==4
    return out

def main():
    tiny=preflight(); (HERE/'preflight.json').write_text(json.dumps(tiny,indent=2)+'\n'); print('6 full-domain tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in P.NAMES]; assert sum(map(len,rows))==1036
    src=P.S.source(0,0,5,list(map(len,rows))); (HERE/'source.json').write_text(json.dumps(src,indent=2)+'\n')
    control=P.fit(src['rows'],83,166,P.WORDS); gate='keys' in control
    if gate: assert control['palette']==list(range(166))
    (HERE/'control.json').write_text(json.dumps(dict(result=control,gate_pass=gate,original_key_recovery_claimed=False),indent=2)+'\n')
    print('control',control['status'],round(control['seconds'],3),'gate',gate,flush=True)
    target=None
    if gate:
        target=P.fit(rows,83,166,P.WORDS)
        if 'keys' in target: assert target['palette']==list(range(166))
        (HERE/'target.json').write_text(json.dumps(target,indent=2)+'\n'); print('target',target['status'],round(target['seconds'],3),flush=True)
    paths=[ROOT/'data/corpus.json',ENCODER,Path(P.S.__file__),HERE/'PLAN.md',Path(__file__),
           ROOT/'experiments/rank_routed_physical/preflight.json',HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if target is not None: paths.append(HERE/'target.json')
    out=dict(gate_pass=gate,target_admitted=gate,alphabet_restriction=False,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
