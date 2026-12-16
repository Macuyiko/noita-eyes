import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from reflection_sync import ROOT,check
def job(args):
    s,rs,exact,cap=args
    return s,check(rs,s,[(0,1,23),(6,7,19)],32,cap,physical=exact)
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=[r[1:] for r in list(json.loads(raw)['full'].values())[:8]]
    out={'frame':'raw [1,33), first eight panels','corpusSHA256':hashlib.sha256(raw).hexdigest(),'encoderSHA256':hashlib.sha256((ROOT/'experiments/reflection_sync.py').read_bytes()).hexdigest(),'by_distance':[s for s in range(83) if min(s,83-s)>19]}
    active=sorted(set(range(83))-set(out['by_distance']))
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name,exact,cap in [('local',False,20000),('physical',True,50000)]:
            out[name]=dict(ex.map(job,[(s,rs,exact,cap) for s in active]))
            active=[s for s,v in out[name].items() if v['status'] is not False]
            print(name,active,flush=True)
    (ROOT/'experiments/reflection_sync_standalone.json').write_text(json.dumps(out))
