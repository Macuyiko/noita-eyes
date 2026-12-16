import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from reflection_sync import ROOT,check
def job(args):
    trim,s,rows,ties,exact=args
    return trim,s,check(rows,s,ties,25-trim,12000,physical=exact)
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=list(json.loads(raw)['full'].values())[:8]
    prior=json.loads((ROOT/'experiments/reflection_sync.json').read_bytes())['runs']
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(open(__file__,'rb').read()).hexdigest(),'encoderSHA256':hashlib.sha256((ROOT/'experiments/reflection_sync.py').read_bytes()).hexdigest(),'physical':{},'earliest':{}}
    with ProcessPoolExecutor(max_workers=8) as ex:
        jobs=[]
        for trim in range(2):
            for s,v in prior[f'{trim}_both']['tested'].items():
                if v['status']:jobs.append((trim,int(s),[r[trim:] for r in rs],[(0,1,24-trim),(6,7,20-trim)],True))
        for tr,s,res in ex.map(job,jobs):out['physical'].setdefault(tr,{})[s]=res
        for tr in range(2):
            print('physical',tr,[(k,sum(v['status'] is k for v in out['physical'][tr].values())) for k in (True,False,None)],flush=True)
            out['earliest'][tr]={}
            allowed=[int(s) for s,v in prior[f'{tr}_triple']['tested'].items() if v['status'] is not False]
            for t in range(1,14):
                depth=t-tr
                jobs=[(tr,s,[r[tr:] for r in rs],[(0,1,depth),(1,2,depth)],False) for s in allowed if
                      all(min((s*k)%83,(-s*k)%83)<=depth for k in (1,2))]
                result={s:v for _,s,v in ex.map(job,jobs)}
                out['earliest'][tr][t]=result
                candidates=[s for s,v in result.items() if v['status'] is not False]
                if candidates:
                    pjobs=[(tr,s,[r[tr:] for r in rs],[(0,1,depth),(1,2,depth)],True) for s in candidates]
                    out['earliest'][tr][f'physical{t}']={s:v for _,s,v in ex.map(job,pjobs)}
                    print('first possible',tr,t,candidates,[(s,v['status']) for s,v in out['earliest'][tr][f'physical{t}'].items()],flush=True)
                    break
    (ROOT/'experiments/reflection_sync_physical.json').write_text(json.dumps(out))
