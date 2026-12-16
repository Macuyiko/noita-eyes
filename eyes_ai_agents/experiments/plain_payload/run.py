import concurrent.futures,hashlib,json,struct,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    d=json.loads((P/'inputs.json').read_text());table=struct.unpack('<'+'d'*(25**4),(P/'quadgrams.bin').read_bytes());assert d['table_sha256']==sha(P/'quadgrams.bin')
    pwsh=Path('C:/Program Files/PowerShell/7/pwsh.exe')
    f=dict(code={x.name:sha(x) for x in P.iterdir() if x.suffix in ['.py','.cs','.ps1','.md']},inputs_sha256=sha(P/'inputs.json'),
           jobs={x.name:sha(x) for x in (P/'jobs').glob('*.input.json')},runtime_sha256=sha(pwsh))
    assert not(P/'freeze.json').exists();(P/'freeze.json').write_text(json.dumps(f,indent=2)+'\n')
    def score(rows,key,reserve=False):
        total=0.;n=0
        for a in rows.values():
            cut=2*len(a)//3;part=a[cut:] if reserve else a[1:cut];plain=[key[x%25] for x in part]
            for w,x,y,z in zip(plain,plain[1:],plain[2:],plain[3:]):total+=table[((w*25+x)*25+y)*25+z];n+=1
        return [total,n]
    def execute(case):
        name=case['name'];ip=P/'jobs'/(name+'.input.json');op=P/'jobs'/(name+'.output.json');assert not op.exists();t=time.monotonic()
        try:
            process=subprocess.run([str(pwsh),'-NoProfile','-NonInteractive','-File',str(P/'worker.ps1'),'-InputPath',str(ip),'-OutputPath',str(op)],capture_output=True,text=True,timeout=75,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            execution=dict(returncode=process.returncode,seconds=time.monotonic()-t,stderr=process.stderr)
            answer=json.loads(op.read_text(encoding='utf-8-sig')) if op.exists() else dict(Status='UNKNOWN_RUNTIME')
            if process.returncode:answer['Status']='UNKNOWN_RUNTIME'
        except subprocess.TimeoutExpired:
            execution=dict(returncode=None,seconds=time.monotonic()-t,killed_reaped=True);answer=dict(Status='UNKNOWN_PARENT_TIMEOUT')
        result=dict(name=name,execution=execution,answer=answer)
        if answer['Status']=='COMPLETE':
            assert len(answer['Restarts'])==8 and answer['Proposals']==1600000
            for a in answer['Restarts']:assert sorted(a['Key'])==list(range(25)) and abs(score(case['full'],a['Key'])[0]-a['Score'])<1e-6
            selected=max(range(8),key=lambda i:answer['Restarts'][i]['Score']);key=answer['Restarts'][selected]['Key']
            result.update(selected=selected,key=key,training=score(case['full'],key),reserve=score(case['full'],key,True),
                          plaintext={n:''.join(d['alphabet'][key[x%25]] for x in a[1:]) for n,a in case['full'].items()})
            if 'truth' in case:
                result['reserve_correct']=sum(key[x%25]==y for n,a in case['full'].items() for x,y in zip(a[2*len(a)//3:],case['truth'][n][2*len(a)//3-1:]))
        (P/'jobs'/(name+'.result.json')).write_text(json.dumps(result,indent=2)+'\n');print(name,answer['Status'],result.get('reserve_correct'),flush=True);return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(execute,d['cases']))
    (P/'summary.json').write_text(json.dumps(dict(freeze_sha256=sha(P/'freeze.json'),records=records),indent=2)+'\n')
    print('ALL FOUR JOBS TERMINAL',flush=True)
if __name__=='__main__':main()
