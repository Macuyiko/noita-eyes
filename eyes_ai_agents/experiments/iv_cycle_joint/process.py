import hashlib,json,os,subprocess,time
from pathlib import Path
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def supervise(folder,name,command,seconds):
    folder=Path(folder);out=folder/(name+'.stdout');err=folder/(name+'.stderr');result=folder/(name+'.result.json');assert not out.exists() and not err.exists() and not result.exists();start=time.monotonic()
    if seconds==0:return {'name':name,'status':'UNKNOWN_ZERO_BUDGET','requested_seconds':0,'launched':False,'reaped':False,'command':command,'elapsed':time.monotonic()-start}
    killed=False;wait_budget=None
    with out.open('w',encoding='utf8') as stdout,err.open('w',encoding='utf8') as stderr:
        proc=subprocess.Popen(command,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0);after_launch=time.monotonic();wait_budget=max(0,seconds-(after_launch-start))
        try:proc.communicate(timeout=wait_budget)
        except subprocess.TimeoutExpired:killed=True;proc.kill();proc.communicate()
    end=time.monotonic();receipt={'name':name,'status':'UNKNOWN_TIMEOUT' if killed else ('PROCESS_EXIT0' if proc.returncode==0 else 'UNKNOWN_NONZERO_EXIT'),'requested_seconds':seconds,'launched':True,'reaped':proc.poll() is not None,'command':command,'pid':proc.pid,'start_monotonic':start,'after_launch_monotonic':after_launch,'end_monotonic':end,'communicate_timeout':wait_budget,'elapsed':end-start,'overshoot':max(0,end-start-seconds),'killed':killed,'returncode':proc.returncode,'stdout':out.name,'stdout_sha256':sha(out),'stderr':err.name,'stderr_sha256':sha(err)}
    if result.exists():receipt['result_sha256']=sha(result)
    return receipt
