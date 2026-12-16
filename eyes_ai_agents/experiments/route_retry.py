from route_sync import *
Q=Path(__file__);S=P.with_suffix('.json')
def remaining():
    return [e['job'] for e in json.loads(S.read_bytes())['results'] if e['status']=='None']
if __name__=='__main__':
    todo=[(d,m+[a,b]) for d,m in remaining() for a,b in [(-80,-81),(-80,81),(80,-81)]]
    with ProcessPoolExecutor(16) as pool:out=list(pool.map(run,todo))
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [Q,P,C,S]},coordinates='raw 0 all nine, split H79 H80',cap=140000,results=out))+'\n')
