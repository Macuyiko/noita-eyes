from cycles import *
from schedule import replay
if __name__=='__main__':
    rows=list(load_corpus().values());out=json.loads((HERE/'retry.json').read_text())
    repaired=[]
    for tag,k in [('pair',2),('three',3)]:
        for i,r in enumerate(out[tag]):
            try: replay(rows,spec[:k],r)
            except AssertionError:
                z=solve(rows,spec[:k],i,50)
                print(tag,i,z['status'],flush=True)
                assert z['status'] in ['FEASIBLE','OPTIMAL']
                replay(rows,spec[:k],z);out[tag][i]=z;repaired.append((tag,i))
    (HERE/'timed.json').write_text(json.dumps(out))
    print(repaired)
