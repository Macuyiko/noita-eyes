import risk_open_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_pair.json')
def run(row):
    x=F.src[0];old=deepcopy(x)
    try:
        ev=x['job'][1]=row['events']
        if 'key'in row:x['key']=row['key']
        deck=x['key'][0];locked=set()
        for k,t in ev:
            c=D[k][t];j=deck.index(c)
            deck[j],deck[t]=deck[t],deck[j];locked.add(c)
        s,ask=F.build(0,set(range(83))-locked)
        ctl=ask({},pinned='key'in row,opening_on=False,cap=100000)
        if 'key'in row:assert ctl['status']=='True'
        q=ask({},cap=50000)
        s.delete()
        print(ev,ctl['status'],q['status'],q.get('first'),flush=True)
        return dict(events=ev,control=ctl,result=q)
    finally:F.src[0]=old
if __name__=='__main__':
    jobs=[x for x in json.loads(J.read_bytes())['results'] if x['status']!='False']
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(run,jobs))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, raw0 start, remaining panels through first trigger or end only',cap=50000,results=rec))+'\n')
