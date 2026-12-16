from packet_retry import *
V=Path(__file__);J=V.with_name('packet_retry.json')
def diverse(job):
    events,seed=job
    x=T.F.src[0];old=x['key']
    try:
        x['key']=[a.copy() for a in old]
        random.Random(seed).shuffle(x['key'][1])
        return run(events)
    finally:x['key']=old
if __name__=='__main__':
    jobs=[(x['events'],seed) for x in json.loads(J.read_bytes())['results'] if x['status']=='None' for seed in [2183,2184]]
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(diverse,jobs))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,V.with_name('packet_retry.py'),T.V,V.with_name('packet_times_check.py'),V.with_name('packet_time_model.py'))},coordinates='same W1 E2 raw0 full as packet_times.json',cap=80000,jobs=jobs,results=rec))+'\n')
