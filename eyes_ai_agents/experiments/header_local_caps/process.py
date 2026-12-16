"""One native child, external monotonic deadline, kill/reap; no retry."""
import hashlib,json,subprocess,time
from pathlib import Path
def supervise(P,name,command,seconds):
    out=P/(name+'.stdout');err=P/(name+'.stderr');assert not out.exists() and not err.exists();start=time.monotonic();entry=None;reason=None
    with out.open('w',encoding='utf8') as stdout,err.open('w',encoding='utf8') as stderr:
        proc=subprocess.Popen(command,stdout=stdout,stderr=stderr)
        while proc.poll() is None:
            if entry is None:
                raw=out.read_text(encoding='utf8')
                if '\n' in raw:
                    first=json.loads(raw.splitlines()[0]);assert first['event']=='SOLVE_ENTER';entry=first
            now=time.monotonic()
            if entry is not None and now>=entry['time']+seconds:reason='SOLVE_BUDGET';proc.kill();break
            if now>=start+seconds+15:reason='SPAWN_SAFETY';proc.kill();break
            time.sleep(.05)
        proc.wait(timeout=10)
    end=time.monotonic();lines=out.read_text(encoding='utf8').splitlines()
    if entry is None and lines:
        first=json.loads(lines[0]);assert first['event']=='SOLVE_ENTER';entry=first
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    return {'name':name,'returncode':proc.returncode,'reaped':proc.poll() is not None,'kill_reason':reason,'requested_seconds':seconds,'start_monotonic':start,'end_monotonic':end,'seconds_total':end-start,'entry':entry,'stdout':out.name,'stdout_sha256':sha(out),'stderr':err.name,'stderr_sha256':sha(err),'status':'UNKNOWN_TIMEOUT' if reason else ('UNKNOWN_NONZERO_EXIT' if proc.returncode else 'PROCESS_EXIT0')}
