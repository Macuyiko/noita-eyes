import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from reflection_sync_backward import ROOT,run
def job(args):
    s,rs,ties=args
    return s,str(ties),run(rs,s,ties,40,12000)
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=list(json.loads(raw)['full'].values())[:8]
    out={}
    with ProcessPoolExecutor(max_workers=3) as ex:
        for s,ties,v in ex.map(job,[(s,rs,ts) for s in [3,80,81] for ts in [[],[(0,1,24)],[(6,7,20)]]]):
            out.setdefault(s,{})[ties]=v
    print({s:{t:v['status'] for t,v in a.items()} for s,a in out.items()})
    (ROOT/'experiments/reflection_sync_raw0_ablation.json').write_text(json.dumps(out))
