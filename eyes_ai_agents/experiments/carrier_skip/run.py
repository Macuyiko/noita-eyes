import hashlib,json,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert json.loads((P/'preflight.json').read_text())['status']=='PASS'
private=json.loads((P/'inputs.json').read_text())
pwsh=private['pwsh_path']
assert sha(Path(pwsh))==private['pwsh_sha256']
freeze=dict(code={p.name:sha(p)for p in P.iterdir()if p.suffix in ['.cs','.ps1','.py','.md']},
    inputs={p.name:sha(p)for p in (P/'jobs').glob('*.input.json')},
    private_input_sha256=sha(P/'inputs.json'),preflight_sha256=sha(P/'preflight.json'))
assert not (P/'freeze.json').exists()
(P/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
def nextstate(s):
    hi,lo=divmod(s,127773);n=16807*lo-2836*hi
    return n+2147483647 if n<=0 else n
def digit(s):return int(83*(s*4.656612875e-10))
def advance(state,previous,count):
    i=0
    while i<count:
        state=nextstate(state);v=digit(state)
        if v!=previous:i+=1
    return state,v
def execute(name):
    inputpath=P/'jobs'/f'{name}.input.json';output=P/'jobs'/f'{name}.output.json'
    assert not output.exists() and sha(inputpath)==freeze['inputs'][inputpath.name]
    started=time.monotonic()
    try:
        process=subprocess.run([pwsh,'-NoProfile','-NonInteractive','-File',str(P/'worker.ps1'),'-InputPath',str(inputpath),'-OutputPath',str(output)],capture_output=True,text=True,timeout=75)
        execution=dict(returncode=process.returncode,stdout=process.stdout,stderr=process.stderr,wall_seconds=time.monotonic()-started)
        answer=json.loads(output.read_text(encoding='utf-8-sig'))if output.exists()else dict(Status='UNKNOWN_RUNTIME')
        if process.returncode!=0:answer['Status']='UNKNOWN_RUNTIME'
    except subprocess.TimeoutExpired:
        execution=dict(returncode=None,wall_seconds=time.monotonic()-started,terminated_and_reaped=True)
        answer=dict(Status='UNKNOWN_PARENT_TIMEOUT')
    result=dict(name=name,execution=execution,answer=answer)
    (P/'jobs'/f'{name}.receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,answer['Status'],'roots',answer.get('Roots'),'nodes',answer.get('Nodes'),'seconds',answer.get('Seconds'),flush=True)
    return result
records=[];gate=True
for i,plant in enumerate(private['plants']):
    result=execute('plant'+str(i));answer=result['answer'];recovery=dict(passed=False)
    if answer['Status']=='COMPATIBLE_COMPLETE' and answer['Witnesses']:
        witness=answer['Witnesses'][0];state=witness['LastState'];previous=plant['values'][65];predicted=[]
        for ordinal in plant['ordinals'][65:]:
            state,previous=advance(state,previous,ordinal);predicted.append(previous)
        recovery=dict(passed=witness['FirstState']==plant['first_state'] and predicted==plant['values'][66:],
                      recovered_first=witness['FirstState'],predicted_suffix=predicted,
                      prefix_ordinals_match=witness['Ordinals']==plant['ordinals'][:65])
    result['recovery']=recovery;records.append(result);gate &= recovery['passed']
    print('recovery',i,recovery['passed'],flush=True)
if gate:
    for name in ['actual','control']:records.append(execute(name))
else:
    records.extend(dict(name=name,answer=dict(Status='UNRUN_GATE'))for name in ['actual','control'])
summary=dict(recovery_gate=gate,records=records,freeze_sha256=sha(P/'freeze.json'))
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('FINISHED recovery_gate='+str(gate),flush=True)
