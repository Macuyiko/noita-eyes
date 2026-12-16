import hashlib,json,platform,sys,time
from pathlib import Path
from search import solve,patterns
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def event(event_name,**kw):print(json.dumps(dict(event=event_name,time=time.monotonic(),**kw)),flush=True)
def cipher(j):
    assert set(j)=={'mode','m','lengths','cap','times','budget'}
    event('SEARCH_ENTER',m=j['m'],pattern_sha256=digest([[hex(b) for b in row] for row in patterns(j['lengths'],j['times'])]))
    def notify(event,**kw):globals()['event'](event,**kw)
    r=solve(j,notify);event('SEARCH_RETURN',status=r['status']);return r
def main():
    jp,op=map(Path,sys.argv[1:]);j=json.loads(jp.read_text());event('WORKER_ENTER',job_sha256=sha(jp),python=platform.python_version(),runtime={str(Path(sys.executable)):sha(sys.executable)})
    if j['mode']=='spin':
        while True:pass
    elif j['mode']=='batch':r=dict(status='BATCH_COMPLETE',tiny=[cipher(x) for x in j['tiny']],zero_limits=[cipher(x) for x in j['zero_limits']])
    else:r=cipher(j)
    op.write_text(json.dumps(r,indent=2)+'\n');event('END',result_sha256=sha(op))
if __name__=='__main__':main()
