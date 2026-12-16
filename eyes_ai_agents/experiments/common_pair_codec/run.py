import concurrent.futures,hashlib,json,struct,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    data=json.loads((P/'inputs.json').read_text());table=struct.unpack('<'+'d'*(83**3),(P/'trigrams.bin').read_bytes())
    assert data['table_sha256']==sha(P/'trigrams.bin')
    pwsh=Path('C:/Program Files/PowerShell/7/pwsh.exe')
    frozen=dict(code={x.name:sha(x) for x in P.iterdir() if x.suffix in ['.py','.cs','.ps1','.md']},
                inputs_sha256=sha(P/'inputs.json'),table_sha256=sha(P/'trigrams.bin'),runtime_sha256=sha(pwsh),
                jobs={x.name:sha(x) for x in (P/'jobs').glob('*.input.json')})
    assert not(P/'freeze.json').exists();(P/'freeze.json').write_text(json.dumps(frozen,indent=2)+'\n')
    def score(rows,key,reserve=False):
        values=[]
        for a in rows.values():
            cut=2*len(a)//3;s=a[cut:] if reserve else a[:cut]
            values.extend(table[(key[x]*83+key[y])*83+key[z]] for x,y,z in zip(s,s[1:],s[2:]))
        return sum(values),len(values)
    def execute(case):
        name=case['name'];ip=P/'jobs'/(name+'.input.json');op=P/'jobs'/(name+'.output.json');assert not op.exists()
        start=time.monotonic()
        try:
            proc=subprocess.run([str(pwsh),'-NoProfile','-NonInteractive','-File',str(P/'worker.ps1'),'-InputPath',str(ip),'-OutputPath',str(op)],capture_output=True,text=True,timeout=150,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            execution=dict(returncode=proc.returncode,seconds=time.monotonic()-start,stdout=proc.stdout,stderr=proc.stderr)
            answer=json.loads(op.read_text(encoding='utf-8-sig')) if op.exists() else dict(Status='UNKNOWN_RUNTIME')
            if proc.returncode:answer['Status']='UNKNOWN_RUNTIME'
        except subprocess.TimeoutExpired:
            execution=dict(returncode=None,seconds=time.monotonic()-start,terminated_and_reaped=True);answer=dict(Status='UNKNOWN_PARENT_TIMEOUT')
        result=dict(name=name,execution=execution,answer=answer)
        if answer['Status']=='COMPLETE':
            assert len(answer['Restarts'])==8 and answer['Proposals']==4000000
            for restart in answer['Restarts']:
                assert sorted(restart['Key'])==list(range(83));assert abs(score(case['full'],restart['Key'])[0]-restart['Score'])<1e-6
            best=max(range(8),key=lambda i:answer['Restarts'][i]['Score']);key=answer['Restarts'][best]['Key']
            result.update(selected=best,key=key,train_score=score(case['full'],key),reserve_score=score(case['full'],key,True),
                          plaintext={n:''.join(data['inventory'][key[x]] for x in a) for n,a in case['full'].items()})
            if 'truth' in case:
                correct=sum(key[x]==y for n,a in case['full'].items() for x,y in zip(a[2*len(a)//3:],case['truth'][n][2*len(a)//3:]))
                result['reserve_token_accuracy']=[correct,348]
        (P/'jobs'/(name+'.result.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(name,answer['Status'],result.get('reserve_token_accuracy'),execution['seconds'],flush=True)
        return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(execute,data['cases']))
    summary=dict(freeze_sha256=sha(P/'freeze.json'),records=records)
    (P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('ALL FOUR JOBS TERMINAL',flush=True)
if __name__=='__main__':main()
