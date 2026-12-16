from late_fixed import *
V=Path(__file__)
def main():
    jobs=[]
    for t in range(15,24):
        for who in [('E3',),('E5','E4','W4') if t<21 else ('E5',)]:
            e=[('E2',67),('W1',25),('W1',60),('W3',6),('W2',9)]+[(k,7) for k in ('E3','W4','E4','E5')]+[(k,t) for k in who]
            jobs.append((0,tuple(e),50000,25,2177))
    with ProcessPoolExecutor(8) as ex:
        rec=[]
        for job,r in zip(jobs,ex.map(trial,jobs)):
            print(job[1][-1],r['status'],r.get('round'),r.get('stats',{}).get('conflicts'),flush=True)
            r['job']=job;rec.append(r)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,V,V.with_name('late_full.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [start,end), others [start,stop). Job start events cap stop seed',results=rec))+'\n')
if __name__=='__main__':main()
