from concurrent.futures import ProcessPoolExecutor,as_completed
from grid_learn import HERE,ROOT,run
import json

def main():
    jobs=[]
    for row in (ROOT/'experiments/r3_local_schedule/fused2.out').read_text().splitlines():
        i,s,k,ok=map(int,row.split()[:4])
        if ok and (i,s) not in {(1,23),(3,13)}:jobs.append((i,s,k))
    assert len(jobs)==184
    jobs.sort(key=lambda x:(x[2],x))
    batch=dict(jobs=jobs,clip=28,iterations=3000,controls=[(i,37,37) for i in range(1,5)])
    (HERE/'grid.json').write_text(json.dumps(batch,indent=2))
    with ProcessPoolExecutor(max_workers=8) as pool:
        soon=[pool.submit(run,i,'eyes',28,3000,True,s,k) for i,s,k in jobs]
        soon.extend(pool.submit(run,i,'plant',28,3000,True,s,k) for i,s,k in batch['controls'])
        for job in as_completed(soon):job.result()

if __name__=='__main__':main()
