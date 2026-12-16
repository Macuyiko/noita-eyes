from joint_loop import *
Q=Path(__file__)
def compact(job):
    r=trial(job)
    r.pop('key',None)
    return r
if __name__=='__main__':
    out=dict(hashes={x.name:sha(x.read_bytes()) for x in [P,Q,C,L,P.with_name('fresh_clock.py'),P.with_name('seeded_row_pair_classes.py')]},coordinates='raw zero-based header inclusive [start,end), all nine. Job=start,index into four_card_loop.json,kind,cap. Independent loop rejections omitted.',results=[])
    jobs=[(s,i,'target',5000) for i in range(len(pool['gs'])) for s in (0,1) if pool['counts'][s][i]]
    with ProcessPoolExecutor(10) as ex:
        for i,r in enumerate(ex.map(compact,jobs,chunksize=8)):
            out['results'].append(r)
            if i%1000==999:print(i+1,Counter(x['status'] for x in out['results']),flush=True)
    print(Counter((x['job'][0],x['status']) for x in out['results']))
    Q.with_suffix('.json').write_text(json.dumps(out)+'\n')
