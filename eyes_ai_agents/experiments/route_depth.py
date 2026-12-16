from route_retry import *
import route_sync as rs
A=Path(__file__);B=Q.with_suffix('.json')
class Higher(Cadical195):
    def conf_budget(self,n):super().conf_budget(300000)
rs.Cadical195=Higher
def depth():
    todo=[e['job'] for e in json.loads(B.read_bytes())['results'] if e['status']=='None']
    return [(d,m+[a,b,c]) for d,m in todo for a,b,c in itertools.product([-55,55],[-56,56],[-57,57]) if b<0 or a<0 and c<0]
if __name__=='__main__':
    with ProcessPoolExecutor(16) as pool:out=list(pool.map(run,depth()))
    A.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [A,B,C,P,Q]},coordinates='raw 0 all nine, split H54 H55 H56',cap=300000,results=out))+'\n')
