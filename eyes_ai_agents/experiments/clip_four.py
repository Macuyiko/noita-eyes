from clip_commute import *
from concurrent.futures import ProcessPoolExecutor
if __name__=="__main__":
 with ProcessPoolExecutor(12) as pool:
  out=list(pool.map(batch,range(63)))
 print([sum(v[i] for v,r in out) for i in range(3)],sum(len(r) for v,r in out))
 Path(__file__).with_suffix('.json').write_text(json.dumps(out))
