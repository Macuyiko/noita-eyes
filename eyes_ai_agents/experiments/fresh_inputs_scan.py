from fresh_inputs import *
from concurrent.futures import ThreadPoolExecutor
import ctypes as ct,tempfile
R=Path(__file__)
L=ct.CDLL(str(Path(tempfile.gettempdir())/'freshinputs.dll'))
def pack(gs,n):
    values=[]
    for p,s in gs:
        values.append(len(p))
        for forms in (p.values(),s):
            d=defaultdict(set)
            for x in forms:d[x[2:]].add(x[0]%n)
            values.append(len(d))
            for coef,v in d.items():
                z=sum(1<<j for j in v)
                values.extend([n*20,*coef,z%(1<<64),z>>64])
    return (ct.c_int64*len(values))(*values)
def census(n,gs,cap,first=None,stop=None):
    data=pack(gs,n)
    def run(j):
        a=(ct.c_int64*117)()
        L.census(n,cap,len(gs),j,min(j+n*n*n,stop or n**4),data,a)
        return list(a)
    with ThreadPoolExecutor(12) as pool:
        vs=list(pool.map(run,range(first or 0,stop or n**4,n**3)))
    v=list(map(sum,zip(*vs)))
    return dict(first_hist=v[:n+1],collision=v[85:85+len(gs)],empty=v[100:100+len(gs)],unknown=v[112],excluded_after_first=v[113],fits=v[114],examples=[x[115:] for x in vs if x[112] or x[114]])
def evaluate(forms,t,n):
    return { (x[0]+sum(c*(t//n**j%n) for j,c in enumerate(x[2:])))%n for x in forms}
def oracle(gs,t,n,k):
    fixed=[(evaluate(p.values(),t,n),evaluate(s,t,n)) for p,s in gs]
    if any(len(u)!=len(p) for (u,v),(p,s) in zip(fixed,gs)):return False
    def rec(i,d,h):
        if len(h)>k:return False
        if i==len(gs):return True
        u,v=fixed[i]
        for j in range(1 if i==0 else n):
            x={(a+j)%n for a in u}
            if not d&x and rec(i+1,d|x,h|{(a+j)%n for a in v}):return True
        return False
    return rec(0,set(),set())
def main():
    data=json.loads(C.read_bytes())['full'];results=[]
    for h in (1,0):
        edges=policies(data)[0];gs=groups(data,h,edges)[:6]
        v=census(83,gs,37)
        print(h,min(i for i,x in enumerate(v['first_hist']) if x),sum(v['first_hist'][:38]),{k:x for k,x in v.items() if k not in ('first_hist','examples')},flush=True)
        results.append(v)
    R.with_suffix('.json').write_text(json.dumps(results))
if __name__=='__main__':main()
