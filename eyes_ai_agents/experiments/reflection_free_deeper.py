import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from reflection_free_layout import ROOT,task
if __name__=='__main__':
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())[:8]
    prior=json.loads((ROOT/'experiments/reflection_free_layout.json').read_bytes())
    out={}
    for depth,cap,physical in [(140,3000,False),(24,3000,True)]:
        jobs=[(str(t),[r[t:] for r in rows],int(s),depth,cap,physical) for t in range(2) for s,v in prior['tests'][str(t)].items() if v['status'] is not False]
        data={}
        with ProcessPoolExecutor(max_workers=8) as ex:
            for n,s,v in ex.map(task,jobs):data.setdefault(n,{})[s]=v
        for n,results in data.items():print(depth,n,{str(k):sum(v['status'] is k for v in results.values()) for k in (True,False,None)},flush=True)
        out[depth]=data;prior={'tests':data}
        (ROOT/'experiments/reflection_free_deeper.json').write_text(json.dumps(out))
