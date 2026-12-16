import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
records=[]
for branch,control in [('II',True),('I',True),('II',False),('I',False)]:
    name=branch+('_control' if control else '');cmd=[sys.executable,'-B',str(HERE/'worker.py'),branch]+(['--control'] if control else [])
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=90)
        (HERE/(name+'.log')).write_text(p.stdout+p.stderr)
        records.append(dict(name=name,exit_code=p.returncode,status='COMPLETE' if p.returncode==0 else 'ERROR'))
        print(name,records[-1]['status'],p.stdout[-300:],p.stderr[-300:],flush=True)
        if control and p.returncode!=0:break
    except subprocess.TimeoutExpired as e:
        def string(x):return x.decode(errors='replace') if isinstance(x,bytes) else (x or '')
        (HERE/(name+'.log')).write_text(string(e.stdout)+string(e.stderr))
        records.append(dict(name=name,status='UNKNOWN_TIMEOUT'))
        print(name,'UNKNOWN_TIMEOUT',flush=True)
        if control:break
(HERE/'jobs.json').write_text(json.dumps(dict(records=records,driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2)+'\n')
