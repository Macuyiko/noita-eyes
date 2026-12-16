import packet_times as T
from packet_times_check import test as replay_fit
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
V=Path(__file__);J=V.with_name('packet_times.json')
def run(events):
    orig=T.F.build
    def build(*args):
        s,ask=orig(*args)
        return s,lambda ext,cap:ask(ext,cap=80000)
    T.F.build=build
    try:
        r=T.trial(tuple(map(tuple,events)))
        if 'key' in r:r['replay']=replay_fit(r,False)
        print(events,r['status'],flush=True)
        return r
    finally:T.F.build=orig
if __name__=='__main__':
    jobs=[x['events'] for x in json.loads(J.read_bytes())['results'] if x['status']=='None']
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(run,jobs))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,T.V,V.with_name('packet_times_check.py'),V.with_name('packet_time_model.py'))},coordinates='same W1 E2 raw0 full as packet_times.json',cap=80000,results=rec))+'\n')
