import concurrent.futures,subprocess,time
from build import HERE,ROOT,sha,json
IMAGE=json.loads((HERE.parent/'naugam_painless_tracks/audit.json').read_text())['image']
def run(tag):
    f=HERE/(tag+'.log');t=time.monotonic()
    cmd=['docker','run','--rm','--cpus=4','--memory=16g','--name','eyes-n1019-'+tag,'--mount',f'type=bind,source={HERE},target=/input,readonly',IMAGE,'-c=4','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1','-t=180',f'/input/{tag}.cnf']
    with f.open('wb') as out:rc=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,timeout=240).returncode
    res=dict(tag=tag,rc=rc,seconds=time.monotonic()-t,image=IMAGE,log_sha256=sha(f))
    (HERE/(tag+'_status.json')).write_text(json.dumps(res,indent=2));print(res,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(run,['actual','control']))
