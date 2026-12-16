"""Replay saved native witnesses and extract an explicit synthetic collision."""
import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
summary=json.loads((P/'summary.json').read_text());freeze=json.loads((P/'freeze.json').read_text())
assert summary['freeze_sha256']==sha(P/'freeze.json') and not summary['recovery_gate']
for name,h in freeze['code'].items():assert sha(P/name)==h
for name,h in freeze['inputs'].items():assert sha(P/'jobs'/name)==h
assert sha(P/'inputs.json')==freeze['private_input_sha256']
assert sha(P/'preflight.json')==freeze['preflight_sha256']
private=json.loads((P/'inputs.json').read_text())
assert sha(R/'data/corpus.json')==private['corpus_sha256']
for name,h in private['source_hashes'].items():assert sha(R/name)==h
assert sha(Path(private['pwsh_path']))==private['pwsh_sha256']

def digit(s):return int(83*(s*4.656612875e-10))
def step(s):
    hi,lo=divmod(s,127773);v=16807*lo-2836*hi
    return v if v>0 else v+2147483647
def walk(first,words):
    state=first;values=[digit(first)];states=[first]
    for ordinal in words:
        assert 1<=ordinal<=30
        eligible=[]
        while len(eligible)<ordinal:
            state=step(state);value=digit(state)
            if value!=values[-1]:eligible.append(value)
        values.append(eligible[-1]);states.append(state)
    return values,states

paths=[];replayed=0
for i in range(2):
    record=summary['records'][i];answer=record['answer']
    assert record['execution']['returncode']==0
    assert answer['Status']=='UNKNOWN_WITNESS_CAP' and len(answer['Witnesses'])==128
    assert not record['recovery']['passed']
    job=json.loads((P/'jobs'/f'plant{i}.input.json').read_text())
    assert len(job['values'])==66
    assert answer['Roots']<answer['Upper']-answer['Lower']
    assert digit(answer['Lower'])==digit(answer['Upper']-1)==job['values'][0]
    for witness in answer['Witnesses']:
        values,states=walk(witness['FirstState'],witness['Ordinals'])
        assert values==job['values'] and states[-1]==witness['LastState']
        paths.append(dict(plant=i,witness=witness,states=states,values=values));replayed+=1
for record in summary['records'][2:]:
    assert record['answer']['Status']=='UNRUN_GATE'
    assert not(P/'jobs'/f"{record['name']}.output.json").exists()
best=None
for x,y in itertools.combinations(paths,2):
    if x['plant']!=y['plant'] or x['states'][0]!=y['states'][0] or x['states'][-1]!=y['states'][-1]:continue
    a=x['witness']['Ordinals'];b=y['witness']['Ordinals']
    for start in range(65):
        if x['states'][start]!=y['states'][start] or a[start]==b[start]:continue
        end=next((j for j in range(start+1,66)if x['states'][j]==y['states'][j]),None)
        if end is None or (best is not None and end-start>=best['steps']):continue
        best=dict(plant=x['plant'],steps=end-start,
            coordinate_system='Synthetic plant positions, NOT actual Eyes positions; output interval includes initial output',
            output_interval=[start,end+1],initial_state=x['states'][start],
            initial_output=x['values'][start],input_A=a[start:end],input_B=b[start:end],
            emitted_outputs=x['values'][start+1:end+1],final_state=x['states'][end])
assert best is not None and best['input_A']!=best['input_B']
for key in ['input_A','input_B']:
    values,states=walk(best['initial_state'],best[key])
    assert values==[best['initial_output']]+best['emitted_outputs'] and states[-1]==best['final_state']
(P/'collision.json').write_text(json.dumps(best,indent=2)+'\n')
report=dict(status='PASS',replayed_prefix_witnesses=replayed,actual_control_unrun=True,
    gate_failed=True,scope='Hash bindings, process terminal statuses, 256 exact prefix witnesses and compact noninjectivity witness; NOT completed production state-space enumeration',
    summary_sha256=sha(P/'summary.json'),collision_sha256=sha(P/'collision.json'),audit_code_sha256=sha(Path(__file__)))
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(audit=report,collision=best),indent=2))
