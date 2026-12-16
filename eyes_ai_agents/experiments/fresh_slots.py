from fresh_inputs_scan import *
S=ct.CDLL(str(Path(tempfile.gettempdir())/'freshslots.dll'))
def check(gs,k,cap=200000):
    stats=ct.c_uint64()
    ok=S.one(pack(gs,83),k,len(gs),cap,ct.byref(stats))
    return ok,stats.value
if __name__=='__main__':
    data=json.loads(C.read_bytes())['full']
    for h in (0,1):
        edges=policies(data)[1]
        gs=groups(data,h,edges)
        for k in range(37,44):
            v=check(gs,k)
            print(h,k,v,flush=True)
            if v[0]:break
        used=[e for e in edges if all(data[a].index(data[a][i],h)==i for a,i in e[:2])]
        for e in used[:]:
            v=check(groups(data,h,[x for x in used if x!=e]),37,50000)
            print(e,v,flush=True)
            if v[0]==0:used.remove(e)
        print(h,used,flush=True)
