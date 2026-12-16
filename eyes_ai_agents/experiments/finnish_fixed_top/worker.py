import hashlib,json,random,sys,time
from pathlib import Path
import numba,numpy as np
from engine import anneal
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    path=Path(sys.argv[1]);job=json.loads(path.read_text());out=P/job['output'];assert not out.exists()
    for name,h in job['bindings'].items():assert sha(P/name)==h
    assert sha(P/job['geometry'])==job['geometry_sha256'] and sha(P/job['model'])==job['model_sha256'];z=np.load(P/job['geometry']);m=np.load(P/job['model']);grams=z['grams_by_head'];counts=z['counts_by_head'];quad=m['quad'];mono=m['mono'];p1=m['p1'];A=len(p1);mi=job['mode_index'];started=time.monotonic();records=[];status='COMPLETE'
    for r in range(12):
        if time.monotonic()-started>=600:status='UNKNOWN';break
        rng=random.Random(182700+10000*mi+r);u=rng.randrange(83);F=np.array(rng.choices(range(A),weights=p1,k=83),np.int64);tick=time.monotonic();fit=anneal(F,u,grams,counts,quad,mono,500000,182900+10000*mi+r);rec={'restart':r,'seed':182900+10000*mi+r,'initial_head':u,'initial':F.tolist(),'best_score':float(fit[0]),'best_key':fit[1].tolist(),'best_head':int(fit[2]),'final_score':float(fit[3]),'final_key':fit[4].tolist(),'final_head':int(fit[5]),'attempts':fit[6].tolist(),'outcomes':fit[7].tolist(),'seconds':time.monotonic()-tick};records.append(rec);print(json.dumps({'case':job['name'],'restart':r,'best_score':rec['best_score'],'best_head':rec['best_head'],'outcomes':rec['outcomes'],'seconds':rec['seconds']}),flush=True)
    selected=max(range(len(records)),key=lambda r:(records[r]['best_score'],-r)) if records else None;result={'name':job['name'],'mode':job['mode'],'status':status,'records':records,'selected_restart':selected,'mapping':records[selected]['best_key'] if selected is not None else None,'head':records[selected]['best_head'] if selected is not None else None,'seconds':time.monotonic()-started,'job_sha256':sha(path),'worker_sha256':sha(Path(__file__)),'engine_sha256':sha(P/'engine.py'),'geometry_sha256':job['geometry_sha256'],'runtime':{'numpy':np.__version__,'numba':numba.__version__}};out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
