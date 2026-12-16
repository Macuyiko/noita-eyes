import hashlib,json
from stutter_setup_power import solve,independent,ROOT
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();r=json.loads(raw)['full']
    obs=[(e,(a,i),r[a][i],r[b][i]) for e,a,b,t in [(1,'E1','W1',50),(2,'E4','E5',43)] for i in range(1,t)]
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'independent':[independent(83,set(),[o for o in obs if o[0]==e]) for e in [1,2]],'runs':{}}
    for k in [1,2,4,10,82]:
        res=solve(83,set(),obs,k,12)
        out['runs'][k]=res;print(k,res['status'],res.get('upper'),res['lower'],flush=True)
        (ROOT/'experiments/stutter_setup_soft.json').write_text(json.dumps(out))
