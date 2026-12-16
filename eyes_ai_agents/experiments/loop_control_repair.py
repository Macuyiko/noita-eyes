from pathlib import Path
import json,hashlib
from concurrent.futures import ProcessPoolExecutor
import fixed_spread,fixed_triple,joint_loop
if __name__=='__main__':
    for m in (joint_loop,fixed_triple,fixed_spread):
        p=m.P.with_suffix('.json')
        data=json.loads(p.read_bytes())
        with ProcessPoolExecutor(6) as pool:
            jobs=[r['job'] for r in data['results'] if r['job'][2]=='control']
            new=iter(pool.map(m.trial,jobs))
            for i,r in enumerate(data['results']):
                if r['job'][2]=='control':data['results'][i]=next(new)
        data['hashes'][m.P.name]=hashlib.sha256(m.P.read_bytes()).hexdigest()
        data['repair']='Controls rerun with inverse transport of edges. Target and plants unchanged.'
        print(m.P.name,[(r['job'][:2],r['status']) for r in data['results'] if r['job'][2]=='control' and r['status']!=('True' if m==joint_loop else 'False')],flush=True)
        p.write_text(json.dumps(data)+'\n')
