from concurrent.futures import ThreadPoolExecutor
from cycles import *
if __name__=='__main__':
    out=json.loads((HERE/'cycles.json').read_text());rows=list(load_corpus().values())
    missing=[r['sigma'] for r in out['three'] if r['status']=='UNKNOWN']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for res in pool.map(lambda s:solve(rows,spec,s,40),missing):
            print(res['sigma'],res['status'],flush=True)
            out['three'][res['sigma']]=res
    (HERE/'retry.json').write_text(json.dumps(out))
