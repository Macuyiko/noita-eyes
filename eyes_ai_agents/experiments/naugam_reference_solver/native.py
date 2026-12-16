import json
import re
import shutil
import subprocess
import time
from encode import HERE,ROOT,build,values,write,sha,digest
from oracle import scan_cnf,physical_model,parse_model,encrypt

IMAGE='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
BINARY='a2dc2176ea91ab1c24558081de6a80154bed75bcb1509743c4f845c62442175f'
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def invoke(tag,seconds,outer):
    name='eyes-reference-n902-'+tag
    exists=subprocess.run(['docker','inspect',name],capture_output=True,text=True,timeout=15)
    assert exists.returncode!=0,'Existing container must be inspected/resumed, not replaced'
    args=['docker','run','--name',name,'--cpus=12','--memory=24g','--mount',f'type=bind,source={HERE/"inputs"},target=/input,readonly',
          IMAGE,'-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1',f'-t={seconds}',f'/input/{tag}.cnf']
    start=time.monotonic(); external=False; samples=[]
    with (HERE/(tag+'.log')).open('w',encoding='utf-8') as log:
        process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        save(tag+'_live.json',dict(container=name,client_pid=process.pid,args=args,started_unix=time.time()))
        while process.poll()is None:
            try:process.wait(timeout=min(20,max(.1,outer-(time.monotonic()-start))))
            except subprocess.TimeoutExpired:
                if time.monotonic()-start>=outer:
                    external=True; subprocess.run(['docker','stop','--time','5',name],capture_output=True,timeout=20); process.wait(timeout=20); break
                stats=subprocess.run(['docker','stats','--no-stream','--format','{{json .}}',name],capture_output=True,text=True,timeout=15)
                top=subprocess.run(['docker','top',name,'-eo','pid,comm,nlwp'],capture_output=True,text=True,timeout=15)
                samples.append(dict(elapsed=time.monotonic()-start,stats=stats.stdout.strip(),top=top.stdout.strip()))
                save(tag+'_resources.json',samples); print('LIVE',tag,round(time.monotonic()-start,1),'s',stats.stdout.strip()[:180],flush=True)
    inspected=subprocess.run(['docker','inspect',name,'--format','{{json .}}'],capture_output=True,text=True,timeout=15)
    assert inspected.returncode==0,inspected.stderr
    container=json.loads(inspected.stdout); assert not container['State']['Running']
    subprocess.run(['docker','rm',name],capture_output=True,timeout=15,check=True)
    log=(HERE/(tag+'.log')).read_text(); clean=re.sub(r'\x1b\[[0-9;]*m','',log)
    statuses=re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',clean,re.M)
    rec=dict(tag=tag,args=args,exitcode=process.returncode,seconds=time.monotonic()-start,external_stop=external,
             status=statuses[-1]if statuses else'NO_STATUS',container=container,resources=samples,log_sha256=sha(HERE/(tag+'.log')))
    save(tag+'_native.json',rec); return rec

def sat_check(tag,schema):
    assignment=parse_model(HERE/(tag+'.log'),schema['variables']); literal=scan_cnf(HERE/(tag+'.cnf'),assignment)
    physical=physical_model(schema,assignment); (HERE/(tag+'_returned.bin')).write_bytes(assignment)
    return dict(literal=literal,physical=physical)


