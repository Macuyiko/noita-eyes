from late_both import *
V=Path(__file__)
if __name__=='__main__':
    old=json.loads(Q.with_name('late_split.json').read_bytes())['results']
    jobs=[(0,tuple(map(tuple,x['events']))+(('E1',t),),50000,25,2177) for x in old if 'key' in x for t in (28,33,34,35)]
    with ProcessPoolExecutor(8) as ex:
        rec=[]
        for j,r in zip(jobs,ex.map(trial,jobs)):
            print(j[1][-2:],r['status'],r.get('round'),flush=True)
            r['job']=j;rec.append(r)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,V,Q.with_name('late_split.json'),Q.with_name('late_full.py'),Q.with_name('column_orbit.py'),Q.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [0,end), E1 [0,50), others [0,25). Job start events cap stop seed',results=rec))+'\n')
