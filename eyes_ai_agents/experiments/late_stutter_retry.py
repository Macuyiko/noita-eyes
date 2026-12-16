from late_stutter import *
V=Path(__file__)
def main():
    old=json.loads(Q.with_suffix('.json').read_bytes())['results']
    jobs=[(s,tuple(map(tuple,e)),100000,n,2176) for x in old if x['status']=='None' for s,e,cap,n,_ in [x['job']]]
    jobs.extend((0,(('E1',0),('W1',25),('W1',60),('E2',u)),100000,50,2176) for u in (67,71))
    rec=[]
    with ProcessPoolExecutor(8) as ex:
        for j,r in zip(jobs,ex.map(trial,jobs)):
            print(j[0],j[1],r['status'],flush=True)
            r['job']=j;rec.append(r)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,V,C,Q.with_suffix('.json'))},coordinates='zero-based raw, header inclusive. W1 and E2 [start,end), E1 [start,50). Job start events cap stop seed',results=rec))+'\n')
if __name__=='__main__':main()
