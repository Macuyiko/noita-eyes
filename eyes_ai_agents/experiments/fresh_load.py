from fresh_cover import *
import fresh_cover
fresh_cover.lib=ct.CDLL(str(Path(tempfile.gettempdir())/'freshload.dll'))
native=fresh_cover.lib.scan
def cuts(data,h,q):
    times=[{(i+(0,*q)[i%5])%83 for row in data.values() if x in row[h:] for i in [row.index(x,h)]} for x in range(83)]
    raw=bytearray()
    for i,w,d in [(4,4,1),(3,6,1),(5,5,1),(2,9,2),(4,9,2),(6,7,2),(7,6,1),(2,13,3),(3,16,4),(1,20,5),(3,11,3),(8,9,2),(1,26,6)]:
        T={5*j%83 for j in range(i,i+w)}
        goal=sum(min(d,len(T&u)) for u in times)
        raw.extend([d,goal%256,goal//256,w,*sorted(T)])
    return bytes(raw),13
def solve(item):
    h,j,limit=item
    q=next(q for q,s in schedules().items() if s[j]==5 and len(set(s))==2 and 0 in s)
    g=profile(groups(data,h,edges),q)
    z=rules(g,data,h,edges,q)
    out=(ct.c_uint64*84)()
    v=native(pack(g,83),37,len(g),limit,out,z,len(z)//3,*cuts(data,h,q))
    ans=dict(h=h,j=j,q=q,status=v,nodes=out[0])
    if v==1:ans.update(shifts=list(out)[1:len(g)+1])
    print(ans,flush=True)
    return ans
data=json.loads(C.read_bytes())['full']
edges=policies(data)[1]
if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:
        z=list(pool.map(solve,[(h,j,10000000) for h in range(2) for j in range(3)]))
    Path(__file__).with_suffix('.json').write_text(json.dumps(z))
