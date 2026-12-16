import packet_min as M
from column_orbit import *
import subprocess
V=Path(__file__);J=V.with_name('packet_free.json')
K=V.with_name('late_verify.json');L=V.with_name('packet_weak.json')
orig=[x['key'][1] for x in json.loads(K.read_bytes())['results'][-3:]]
previous=json.loads(L.read_bytes())['survivors']
def check(p):
    M.data=data
    return M.solve(p,range(len(fixed)))
data=json.loads(J.read_bytes()) if J.exists() else {}
if __name__=='__main__':
    B=V.parents[1]/'tmp/packet_free_controls.exe'
    subprocess.run([B],input=''.join(' '.join(map(str,p))+'\n' for p in orig+previous),text=True,check=True)
    print('positive shifts',83*len(orig+previous))
    if not data:quit()
    from concurrent.futures import ProcessPoolExecutor
    ps=sorted(set(map(tuple,data['survivors'])))
    assert all(tuple(x) in ps for x in previous)
    print('distinct',len(ps),flush=True)
    with ProcessPoolExecutor(6) as ex:
        pos=list(ex.map(check,orig))
        assert all(r['key'] for r in pos)
        res=list(ex.map(check,ps,chunksize=8))
    print(sum(x['capped'] for x in res),sum(x['key']!=None for x in res),max(x['nodes'] for x in res))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (J,K,L,V,C,V.with_name('packet_min.py'),V.with_name('packet_free_controls.cpp'),V.with_name('packet_free.cpp'),V.with_name('packet_free.inc'))},coordinates='raw zero-based as packet_free.json',controls=pos,cap=100000,results=res))+'\n')
