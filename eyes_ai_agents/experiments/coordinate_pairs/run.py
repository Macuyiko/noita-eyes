import hashlib,json,struct,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data=json.loads((P/'inputs.json').read_text());table=struct.unpack('<'+'d'*(25**4),(P/'quadgrams.bin').read_bytes())
assert data['model_sha256']==sha(P/'quadgrams.bin')
pwsh=Path('C:/Program Files/PowerShell/7/pwsh.exe')
freeze=dict(code={x.name:sha(x)for x in P.iterdir()if x.suffix in ['.cs','.py','.ps1','.md']},
    inputs={x.name:sha(x)for x in (P/'jobs').glob('*.input.json')},private_sha256=sha(P/'inputs.json'),
    model_sha256=sha(P/'quadgrams.bin'),runtime_sha256=sha(pwsh))
assert not(P/'freeze.json').exists();(P/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
def score(labels,key):
    y=[key[x]for x in labels]
    return sum(table[((a*25+b)*25+c)*25+d]for a,b,c,d in zip(y,y[1:],y[2:],y[3:]))
def execute(name,labels,n):
    inputpath=P/'jobs'/f'{name}.input.json';output=P/'jobs'/f'{name}.output.json';assert not output.exists()
    assert sha(inputpath)==freeze['inputs'][inputpath.name]
    before=time.monotonic()
    try:
        proc=subprocess.run([str(pwsh),'-NoProfile','-NonInteractive','-File',str(P/'worker.ps1'),'-InputPath',str(inputpath),'-OutputPath',str(output)],capture_output=True,text=True,timeout=75)
        execution=dict(returncode=proc.returncode,stdout=proc.stdout,stderr=proc.stderr,seconds=time.monotonic()-before)
        answer=json.loads(output.read_text(encoding='utf-8-sig'))if output.exists()else dict(Status='UNKNOWN_RUNTIME')
        if proc.returncode!=0:answer['Status']='UNKNOWN_RUNTIME'
    except subprocess.TimeoutExpired:
        execution=dict(returncode=None,seconds=time.monotonic()-before,terminated_and_reaped=True);answer=dict(Status='UNKNOWN_PARENT_TIMEOUT')
    result=dict(name=name,execution=execution,answer=answer)
    if answer['Status']=='COMPLETE':
        assert len(answer['Restarts'])==8 and answer['Proposals']==1600000
        for restart in answer['Restarts']:
            key=restart['Key'];assert sorted(key)==list(range(25))
            assert abs(score(labels[:n],key)-restart['Score'])<1e-6
        best=max(range(8),key=lambda i:answer['Restarts'][i]['Score'])
        key=answer['Restarts'][best]['Key'];plaintext=''.join(data['alphabet'][key[x]]for x in labels)
        result.update(selected_restart=best,key=key,plaintext=plaintext,
                      training_score=score(labels[:n],key)/(n-3),
                      reserved_score=score(labels[n:],key)/(len(labels)-n-3))
    (P/'jobs'/f'{name}.receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(name,answer['Status'],'seconds',answer.get('Seconds'),flush=True);return result
records=[];gate=True
for plant in data['plants']:
    result=execute(plant['name'],plant['labels'],plant['train_letters'])
    accuracy=0
    if result['answer']['Status']=='COMPLETE':
        n=plant['train_letters'];truth=plant['plaintext'][n:]
        predicted=[result['key'][x]for x in plant['labels'][n:]]
        accuracy=sum(a==b for a,b in zip(predicted,truth))/len(truth)
    result['reserved_accuracy']=accuracy;records.append(result);gate &= accuracy>=0.99
    print('plant accuracy',accuracy,flush=True)
if gate:
    for name,ds in data['datasets'].items():records.append(execute(name,ds['labels'],ds['train_letters']))
else:
    records.extend(dict(name=name,answer=dict(Status='UNRUN_GATE'))for name in data['datasets'])
out=dict(gate=gate,records=records,freeze_sha256=sha(P/'freeze.json'))
(P/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('FINISHED gate='+str(gate),flush=True)
