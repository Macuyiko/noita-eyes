from four_binary_domains import *
from itertools import product
P=Path(__file__)
def partial(rows,taped,shared,ev,end=50):
    ed,fixed=system(rows,taped)
    lo=25;s=0
    for t in range(25,end):
        if t in ev or t in shared:fixed.append((s,rows['E1'][t],(t-lo+(0 if t in ev else taped['W1',t]))%83))
        if t in ev:
            ed.append((s,len(ed)+1,t-lo))
            s=len(ed);lo=t+1
    d=np.ones((len(ed)+2,83,83),dtype=np.bool_)
    for s,c,x in fixed:
        if not d[s,c,x]:return False
        d[s,c,:]=False;d[s,:,x]=False;d[s,c,x]=True
    used=set(taped.values())
    d[-1,list(used),0]=False
    allowed=set(h for h in range(1,83) if h in used or (h-1 not in used and (h+1)%83 not in used))
    lo=25;s=0
    for t in range(25,end):
        if t in ev:
            s+=1;lo=t+1
        else:
            c=rows['E1'][t]
            d[0 if not s else len(ed)-len(ev)+s,c] &= np.array([(i-t+lo)%83 in allowed for i in range(83)])
    return propagate_m(d,ed)
def census(shared):
    free=[t for t in range(27,50) if t not in shared and t<37]
    fixed={26}|{t for t in shared if heads['W1',t]==0}
    out=[]
    for b in product([0,1],repeat=len(free)):
        ev=fixed|{t for t,v in zip(free,b) if v}
        if partial(data,heads,shared,ev):out.append(sorted(ev))
    return out
if __name__=='__main__':
    for s in [set(range(29,33))|set(range(37,50)),set(range(37,50))]:
        a=census(s)
        print(len(a),a[:4],flush=True)
