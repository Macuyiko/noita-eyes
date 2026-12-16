import sys
sys.path.insert(0,'experiments')
import flip_guard as g
import flip_walk as f
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(g.run,[(2,b,0,120000) for b in (6,7,8,9)]))
