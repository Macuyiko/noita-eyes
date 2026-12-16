import hashlib,json,struct,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'inputs.json').read_text());weights=struct.unpack('<'+'d'*(25**4),(P/'quadgrams.bin').read_bytes());pwsh=Path('C:/Program Files/PowerShell/7/pwsh.exe')
freeze=dict(code={p.name:sha(p)for p in P.iterdir()if p.suffix in ['.py','.ps1','.cs','.md']},
    inputs={p.name:sha(p)for p in (P/'jobs').glob('*.input.json')},data_sha256=sha(P/'inputs.json'),runtime_sha256=sha(pwsh))
assert not(P/'freeze.json').exists();(P/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
def score(parts,key):
    total=0;count=0
    for part in parts:
        x=[key[c]for c in part]
        for a,b,c,e in zip(x,x[1:],x[2:],x[3:]):total+=weights[((a*25+b)*25+c)*25+e];count+=1
    return total,count
def fit(name,ds):
    source=P/'jobs'/f'{name}.input.json';target=P/'jobs'/f'{name}.output.json';assert not target.exists()
    assert sha(source)==freeze['inputs'][source.name]
    before=time.monotonic()
    try:
        proc=subprocess.run([str(pwsh),'-NoProfile','-NonInteractive','-File',str(P/'worker.ps1'),'-InputPath',str(source),'-OutputPath',str(target)],capture_output=True,text=True,timeout=75)
        execution=dict(returncode=proc.returncode,stdout=proc.stdout,stderr=proc.stderr,wall_seconds=time.monotonic()-before)
        answer=json.loads(target.read_text(encoding='utf-8-sig'))if target.exists()else dict(Status='UNKNOWN_RUNTIME')
        if proc.returncode!=0:answer['Status']='UNKNOWN_RUNTIME'
    except subprocess.TimeoutExpired:
        execution=dict(returncode=None,wall_seconds=time.monotonic()-before,terminated_and_reaped=True);answer=dict(Status='UNKNOWN_PARENT_TIMEOUT')
    out=dict(name=name,execution=execution,answer=answer)
    if answer['Status']=='COMPLETE':
        assert len(answer['Restarts'])==8 and answer['Proposals']==1600000
        for r in answer['Restarts']:
            assert sorted(r['Key'])==list(range(25))and abs(score(ds['training'],r['Key'])[0]-r['Score'])<1e-6
        best=max(range(8),key=lambda i:answer['Restarts'][i]['Score']);key=answer['Restarts'][best]['Key']
        train,nt=score(ds['training'],key);suffix,ns=score(ds['suffix'],key)
        out.update(key=key,selected_restart=best,training_mean=train/nt,reserved_mean=suffix/ns)
        if 'full_codes'in ds:out['texts']={n:''.join('|'if c<0 else d['plain_alphabet'][key[c]]for c in a)for n,a in ds['full_codes'].items()}
    (P/'jobs'/f'{name}.receipt.json').write_text(json.dumps(out,indent=2)+'\n')
    print(name,answer['Status'],'seconds',answer.get('Seconds'),flush=True);return out
records=[];gate=True
for plant in d['plants']:
    r=fit(plant['name'],plant);correct=total=0
    if r['answer']['Status']=='COMPLETE':
        for a,b in zip(plant['suffix'],plant['truth']['suffix']):
            for c,x in zip(a,b):total+=1;correct+=r['key'][c]==x
    r['stage_accuracy']=correct/total if total else 0;r['reserved_correct']=correct;r['reserved_total']=total
    gate &= r['stage_accuracy']>=0.99;records.append(r);print('stage accuracy',r['stage_accuracy'],flush=True)
if gate:
    for name,ds in d['datasets'].items():records.append(fit(name,ds))
else:records.extend(dict(name=name,answer=dict(Status='UNRUN_GATE'))for name in d['datasets'])
(P/'summary.json').write_text(json.dumps(dict(stage_gate=gate,records=records,freeze_sha256=sha(P/'freeze.json')),indent=2)+'\n')
print('FINISHED gate='+str(gate),flush=True)
