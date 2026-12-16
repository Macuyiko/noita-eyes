import concurrent.futures,json,subprocess,time
from model import HERE,ROOT,sha
IMAGE=json.loads((HERE.parent/'naugam_painless_tracks/audit.json').read_text())['image']
PROOF=json.loads((HERE.parent/'naugam_checked_included/result.json').read_text())['image']
def run(tag):
    start=time.monotonic();log=HERE/(tag+'.log')
    with log.open('wb') as f:
        rc=subprocess.run(['docker','run','--rm','--cpus=4','--memory=12g','--name','eyes-n1020-'+tag.replace('_','-'),'--mount',f'type=bind,source={HERE},target=/out,readonly',IMAGE,'-c=4','-solver=k','-shr-strat=1','-gshr-strat=-1','-v=1','-t=240',f'/out/{tag}.cnf'],stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
    rec=dict(tag=tag,rc=rc,seconds=time.monotonic()-start,image=IMAGE,log_sha256=sha(log))
    print(tag,rc,flush=True)
    if rc==20 and tag.endswith('actual'):
        text=(HERE.parent/'naugam_irregular_joint/proof.sh').read_text().replace('actual.cnf',tag+'.cnf').replace('actual.lrat',tag+'.lrat')
        plog=HERE/(tag+'_proof.log')
        with plog.open('wb') as f:
            ret=subprocess.run(['docker','run','--rm','--cpus=1','--memory=7g','--name','eyes-n1020-proof-'+tag.replace('_','-'),'--mount',f'type=bind,source={HERE},target=/input','--mount',f'type=bind,source={HERE.parent/"three_slot_lrat"},target=/tools,readonly','--entrypoint','sh',PROOF,'-c',text],stdout=f,stderr=subprocess.STDOUT,timeout=880).returncode
        rec.update(proof_rc=ret,verified=ret==20 and plog.read_text().count('s VERIFIED')==2,proof_image=PROOF)
    (HERE/(tag+'_result.json')).write_text(json.dumps(rec,indent=2))
if __name__=='__main__':
    cases=json.loads((HERE/'inputs.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(run,cases))
