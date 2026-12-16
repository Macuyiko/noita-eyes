import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from reflection_sync import ROOT,check
def job(args):
    tr,s,rs,ties,d,limit=args
    return tr,s,check(rs,s,ties,d,limit,physical=True)
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rows=list(json.loads(raw)['full'].values())[:8]
    pri=json.loads((ROOT/'experiments/reflection_sync.json').read_bytes())['runs']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'deeper':{},'earliest':{}}
    with ProcessPoolExecutor(max_workers=8) as ex:
        for d in [32,48]:
            eligible=[3,80,81] if d==32 else [s for s,v in out['deeper'][32].items() if v['status'] is not False]
            jobs=[(1,s,[r[1:] for r in rows],[(0,1,23),(6,7,19)],d,40000) for s in eligible]
            out['deeper'][d]={s:v for _,s,v in ex.map(job,jobs)}
            print(d,[(s,v['status']) for s,v in out['deeper'][d].items()],flush=True)
        for tr in range(2):
            out['earliest'][tr]={}
            candidates=[int(s) for s,v in pri[f'{tr}_triple']['tested'].items() if v['status'] is not False]
            for t in range(6,13):
                k=t-tr
                jobs=[(tr,s,[r[tr:] for r in rows],[(0,1,k),(1,2,k)],25-tr,20000) for s in candidates if all(min((s*i)%83,(-s*i)%83)<=k for i in [1,2])]
                vals={s:v for _,s,v in ex.map(job,jobs)}
                out['earliest'][tr][t]=vals
                print('triple',tr,t,[(s,v['status']) for s,v in vals.items()],flush=True)
                if any(v['status'] is True for v in vals.values()):break
    (ROOT/'experiments/reflection_sync_extension.json').write_text(json.dumps(out))
